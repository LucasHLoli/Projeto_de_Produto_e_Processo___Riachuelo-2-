"""Auditoria de manufatura aditiva (DfAM) de todas as peças em PLA do protótipo.

Para cada peça (STL avulso de 1-produto/ + carcaça P revisão 2) confere, na orientação do arquivo:
  - se apoia na mesa (z = 0) e com quanta área (adesão / risco de tombar);
  - área pendurada (> 45°) e tetos planos sem apoio (precisam de suporte ou ponte);
  - espessura mínima de parede (raios para dentro da peça): bico 0,4 mm -> mínimo 0,8 mm (2 linhas);
  - se cabe na Ender-3 Pro (220 x 220 x 250) e na Bambu H2 (325 x 320 x 320);
  - qual das 6 orientações "deitadas" precisaria de menos suporte, para comparar com a escolhida.

Saída: 2-fabricacao/AUDITORIA_PLA.md
Rodar (de dentro de prototipo/4-ferramentas): python auditoria_manufatura_aditiva.py
"""
import glob, os
import numpy as np
import trimesh

import caminhos

R = trimesh.transformations.rotation_matrix
ROTS = {
    'como está': np.eye(4), 'virada': R(np.pi, [1, 0, 0]),
    'deitada -Y': R(-np.pi / 2, [1, 0, 0]), 'deitada +Y': R(np.pi / 2, [1, 0, 0]),
    'deitada -X': R(np.pi / 2, [0, 1, 0]), 'deitada +X': R(-np.pi / 2, [0, 1, 0]),
}
ENDER = (220, 220, 250)
BAMBU = (325, 320, 320)
PAREDE_MIN, PAREDE_BOA = 0.8, 1.2
DENS = 1.24  # g/cm3

USO = {   # o que a peça faz, para o relatório
    'A1': 'base do servo e trilho', 'A2a': 'lingueta (corpo)', 'A2b': 'lingueta (garfo)', 'A2c': 'lingueta (haste)',
    'A3': 'braço-biela', 'A3b': 'pino do braço', 'A4': 'garra com dentes', 'A5': 'dobradiça', 'A7': 'eixo da garra',
    'C1': 'calço do servo', 'C2': 'batente do power bank', 'C7': 'suporte do expansor', 'C8': 'cunha',
    'C9': 'pino cônico', 'C10': 'trilho do semáforo', 'C11': 'trava do eixo', 'C13a': 'suporte da chave (baixo)',
    'C13b': 'suporte da chave (médio)', 'C13c': 'suporte da chave (alto)', 'C14': 'pino de aba larga',
    '01': 'caixa (carcaça rev. 2)', '02': 'tampa (carcaça rev. 2)', '03': 'prateleira (carcaça rev. 2)',
}


def medidas(t):
    zmin = t.bounds[0][2]
    n, c, a = t.face_normals, t.triangles_center, t.area_faces
    no_chao = c[:, 2] < zmin + 0.05
    base = float(a[(n[:, 2] < -0.99) & no_chao].sum())
    pend = (n[:, 2] < -0.72) & ~no_chao                  # mais de ~46°: 45° exato imprime sem suporte
    teto = float(a[pend & (n[:, 2] < -0.99)].sum())        # teto plano: ponte
    incl = float(a[pend & (n[:, 2] >= -0.99)].sum())       # rampa > 45°
    return float(t.extents[2]), base, teto, incl


def _primeiro_toque(orig, dirs, tri):
    """Möller–Trumbore em numpy: distância até o primeiro triângulo de cada raio (inf se nenhum)."""
    v0, e1, e2 = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    out = np.full(len(orig), np.inf)
    for k in range(0, len(orig), 64):
        o, d = orig[k:k + 64, None, :], dirs[k:k + 64, None, :]
        p = np.cross(d, e2[None])
        det = np.einsum('ijk,jk->ij', p, e1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        s = o - v0[None]
        u = np.einsum('ijk,ijk->ij', s, p) * inv
        q = np.cross(s, e1[None])
        w = np.einsum('ijk,ijk->ij', np.broadcast_to(d, q.shape), q) * inv
        tt = np.einsum('ijk,jk->ij', q, e2) * inv
        hit = ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (tt > 0.02)
        out[k:k + 64] = np.where(hit, tt, np.inf).min(axis=1)
    return out


def espessura(t, n_amostras=1500, seed=1):
    """Espessura local: raio do ponto da superfície para dentro (−normal) até sair da peça."""
    pts, idx = trimesh.sample.sample_surface_even(t, n_amostras, seed=seed)
    if len(pts) == 0:
        return float('nan'), float('nan')
    dirs = -t.face_normals[idx]
    d = _primeiro_toque(pts + dirs * 1e-3, dirs, t.triangles)
    d = d[np.isfinite(d)]
    if len(d) == 0:
        return float('nan'), float('nan')
    return float(np.percentile(d, 1)), float(np.min(d))


def codigo(arq):
    b = os.path.basename(arq)
    return b.split('_')[0]


def montagem():
    """Confere se cada submontagem entra por cima na ordem proposta (desce de 90 mm até o lugar)."""
    import tagandgo_v2 as M, tagandgo_v3 as C
    from manifold3d import Manifold, Mesh
    D = os.path.join(caminhos.MONTAGEM_FUSION, 'stl')
    if not os.path.isdir(D):
        return ['', '## Montagem', '', 'Rode antes `exportar_fusion360.py`.']
    F = sorted(os.listdir(D))

    def peca(num):
        t = trimesh.load(os.path.join(D, [f for f in F if f.startswith(num + '_')][0]))
        return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))

    def desce(moveis, fixas):
        m = Manifold.batch_hull([]) if False else None
        pior = 0.0
        for dz in np.arange(0.5, 90.1, 1.0):
            for a in moveis:
                for b in fixas:
                    pior = max(pior, (a.translate([0, 0, dz]) ^ b).volume())
        return pior

    P = C.P
    ling_solta, biela_solta = P(M.a_lingueta(M.ling_off(M.ANG_SOLTA))), P(M.a_braco(M.ANG_SOLTA))
    ling_trava = P(M.a_lingueta(0))
    caixa = peca('01')
    passos = [
        ('Receptor Qi e power bank, deitados no fundo', [peca('32'), peca('31')], [caixa]),
        ('Batentes C2 nos rasgos do fundo, encostando no power bank', [peca('06')], [caixa, peca('31')]),
        ('Prateleira já montada fora da caixa (A1 + servo + braço + lingueta, C7 + ESP32, C13 + chave, pinos)',
         [peca(n) for n in ('02', '05', '17', '18', '20', '16', '24', '23', '27', '25', '26', '07', '08', '10')],
         [caixa, peca('31'), peca('06')]),
        ('Tampa já montada (dobradiça + cunhas + garra + eixo + travas, trilho + semáforo), com o servo SOLTO (90°)',
         [peca(n) for n in ('03', '13', '11', '12', '14', '15', '22', '21', '09')],
         [caixa, peca('02'), peca('05'), peca('17'), peca('27'), peca('25'), peca('24'), peca('23'), ling_solta, biela_solta]),
    ]
    md = ['', '## Montagem passo a passo: cada etapa entra por cima?', '',
          'Cada submontagem desce de 90 mm até o lugar, contra o que já está montado. Tolerância 0,05 mm³.', '',
          '| Passo | O que entra | Resultado |', '|---|---|---|']
    for i, (txt, mov, fix) in enumerate(passos, 1):
        x = desce(mov, fix)
        md.append(f'| {i} | {txt} | {"entra livre" if x <= 0.05 else f"BATE ({x:.0f} mm³)"} |')
    x = desce([peca('12')], [ling_trava])
    md.append(f'| (teste) | A mesma tampa com o servo TRAVADO (40°) | {"entra livre" if x <= 0.05 else "a garra bate na lingueta: fechar a tampa só com o servo em 90°"} |')
    x = desce([peca('31')], [peca('06')])
    md.append(f'| (teste) | Power bank depois dos batentes | {"entra livre" if x <= 0.05 else "não entra: os batentes vão depois do power bank"} |')
    md += ['| 5 | 4 parafusos M3 × 16 pela tampa, cabeça no rebaixo | rosca aberta no furo piloto de 2,7 mm |']
    return md


arquivos = sorted(caminhos.stls_do_produto())
arquivos += sorted(glob.glob(os.path.join(caminhos.CARCACA_PLA_V2, '0[123]_*.stl')))

linhas, alertas = [], []
print(f'{"peça":34s} {"corpos":>6} {"altura":>7} {"base mm2":>9} {"teto":>6} {"rampa":>6} {"parede":>7}')
for arq in arquivos:
    malha = trimesh.load(arq)
    corpos = malha.split(only_watertight=False)
    t = max(corpos, key=lambda c: c.volume)          # peças repetidas (x5, x11...): confere a maior
    cod = codigo(arq)
    nome = os.path.basename(arq)[:-4]
    z0 = float(t.bounds[0][2] - malha.bounds[0][2])
    h, base, teto, incl = medidas(t)
    e1, emin = espessura(t)
    melhor = min(ROTS, key=lambda k: (lambda m: (m[2] + m[3], m[0]))(medidas(t.copy().apply_transform(ROTS[k]))))
    hm, bm, tm, im = medidas(t.copy().apply_transform(ROTS[melhor]))
    ex = sorted(malha.extents[:2]) + [malha.extents[2]]
    cabe_e = all(a <= b for a, b in zip(sorted(malha.extents[:2]) + [malha.extents[2]], sorted(ENDER[:2]) + [ENDER[2]]))
    cabe_b = all(a <= b for a, b in zip(ex, sorted(BAMBU[:2]) + [BAMBU[2]]))
    menor_lado = float(min(t.extents[:2]))
    massa = malha.volume / 1000 * DENS

    obs = []
    if abs(t.bounds[0][2] - malha.bounds[0][2]) > 0.05 or abs(malha.bounds[0][2]) > 0.05:
        obs.append('não está apoiada em z = 0 no arquivo')
    if base < 15:
        obs.append(f'apoio pequeno ({base:.0f} mm²): usar brim')
    if h / max(menor_lado, 1) > 4 and base < 80:
        obs.append(f'alta e fina ({h:.0f} mm de altura sobre {menor_lado:.0f} mm): risco de tombar, deitar ou usar brim')
    sup = teto + incl
    if incl > 30:
        if tm + im < 0.6 * sup and melhor != 'como está':
            obs.append(f'{incl:.0f} mm² em rampa > 45°; "{melhor}" cairia para {tm + im:.0f} mm²')
        else:
            obs.append(f'{incl:.0f} mm² em rampa > 45°, e já é a melhor orientação: suporte "tocando a mesa"')
    if teto > 30:
        obs.append(f'{teto:.0f} mm² de teto plano: o fatiador faz ponte (sem suporte) se o vão for curto')
    if e1 < PAREDE_MIN:
        obs.append(f'parede fina: {e1:.2f} mm (mínimo {PAREDE_MIN} com bico 0,4)')
    elif e1 < PAREDE_BOA:
        obs.append(f'parede de {e1:.2f} mm: imprime, mas é frágil')
    if not malha.is_watertight:
        obs.append('malha aberta')
    if not cabe_e:
        obs.append('não cabe na Ender-3 Pro (só Bambu H2)')
    if not cabe_b:
        obs.append('não cabe nem na Bambu H2')
    status = 'OK' if not obs else ('ATENÇÃO' if any(k in ' '.join(obs) for k in ('parede fina', 'tombar', 'não cabe nem', 'aberta', 'cairia', 'não está apoiada')) else 'ok*')
    if status == 'ATENÇÃO':
        alertas.append(nome)
    linhas.append((cod, nome, len(corpos), malha.extents, h, base, incl, teto, e1, massa, cabe_e, cabe_b, status, obs))
    print(f'{nome:34s} {len(corpos):6d} {h:7.1f} {base:9.0f} {teto:6.0f} {incl:6.0f} {e1:7.2f}  {status}  {"; ".join(obs)}')

md = ['# Auditoria de manufatura aditiva das peças em PLA', '',
      'Gerado por `4-ferramentas/auditoria_manufatura_aditiva.py`. Confere cada peça na orientação do arquivo.',
      f'Bico 0,4 mm e camada 0,20 mm: parede mínima de {PAREDE_MIN} mm (2 linhas), boa a partir de {PAREDE_BOA} mm.',
      'Pendurado é a área com mais de 45° sem nada embaixo; abaixo de ~30 mm² o fatiador resolve com ponte, sem suporte.',
      'Peças repetidas (x5, x11...) são conferidas pela maior delas.', '',
      '| Código | Peça | Arquivo | Corpos | Tamanho (mm) | Apoio (mm²) | Rampa > 45° (mm²) | Teto/ponte (mm²) | Parede mín. (mm) | Massa (g) | Ender | Bambu | Situação |',
      '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
for cod, nome, nc, ext, h, base, incl, teto, e1, massa, ce, cb, st, obs in linhas:
    md.append(f'| {cod} | {USO.get(cod, "")} | `{nome}` | {nc} | {ext[0]:.1f} × {ext[1]:.1f} × {ext[2]:.1f} | {base:.0f} | {incl:.0f} | {teto:.0f} | '
              f'{e1:.2f} | {massa:.1f} | {"sim" if ce else "não"} | {"sim" if cb else "não"} | {st} |')
md += ['', '## Observações por peça', '']
for cod, nome, *_, st, obs in linhas:
    if obs:
        md.append(f'- **{nome}** ({st}): ' + '; '.join(obs) + '.')
md += montagem()
md += ['', f'**Peças que pedem atenção:** {", ".join(alertas) if alertas else "nenhuma"}.']
out = os.path.join(caminhos.FABRICACAO, 'AUDITORIA_PLA.md')
open(out, 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\nRelatório:', out)
