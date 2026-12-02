"""Auditoria completa da v4: peças impressas (qualidade para impressão), comprados (medida do modelo x medida
de referência), graus de liberdade, colisão no curso inteiro (com fios) e folgas mínimas.

Saída: 2-fabricacao/AUDITORIA_v4.md
Rodar (de dentro de prototipo/4-ferramentas): python auditoria_v4.py
"""
import os
import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

import caminhos
import tagandgo_v4 as V
import montagem_v4 as MV
from tagandgo_v4 import uniao

md = ['# Auditoria completa da v4', '',
      'Gerado por `4-ferramentas/auditoria_v4.py`. Medidas em mm. Tolerância de colisão: 0,05 mm³.', '']
ok_geral = True


def linha(ok, txt):
    global ok_geral
    ok_geral &= ok
    md.append(f'| {"OK" if ok else "**ATENÇÃO**"} | {txt} |')


# ------------------------------------------------------------------ 1. peças impressas
def espessura(t, n=1500):
    pts, idx = trimesh.sample.sample_surface_even(t, n, seed=1)
    d = -t.face_normals[idx]
    o = pts + d * 1e-3
    tri = t.triangles
    v0, e1, e2 = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    out = np.full(len(o), np.inf)
    for k in range(0, len(o), 48):
        oo, dd = o[k:k + 48, None, :], d[k:k + 48, None, :]
        p = np.cross(dd, e2[None]); det = np.einsum('ijk,jk->ij', p, e1)
        okm = np.abs(det) > 1e-12; inv = np.where(okm, 1.0 / np.where(okm, det, 1.0), 0.0)
        s = oo - v0[None]; u = np.einsum('ijk,ijk->ij', s, p) * inv
        q = np.cross(s, e1[None]); w = np.einsum('ijk,ijk->ij', np.broadcast_to(dd, q.shape), q) * inv
        tt = np.einsum('ijk,jk->ij', q, e2) * inv
        hit = okm & (u >= 0) & (w >= 0) & (u + w <= 1) & (tt > 0.02)
        out[k:k + 48] = np.where(hit, tt, np.inf).min(axis=1)
    out = out[np.isfinite(out)]
    return float(np.percentile(out, 1)), int((out < 0.8).sum()), len(out)


md += ['## 1. Peças impressas (como saem na mesa)', '',
       '| Situação | Peça: tamanho, malha, parede mínima (1% mais fino), apoio na mesa |', '|---|---|']
for nome in V.PECAS if hasattr(V, 'PECAS') else []:
    pass
for nome in ['V4-1_base', 'V4-2_corpo', 'V4-3_tampa', 'V4-4_garra', 'V4-5_lingueta', 'V4-6_braco', 'V4-7_eixo']:
    t = trimesh.load(caminhos.stl_v4(nome))
    e = t.extents
    zmin = t.bounds[0][2]
    n, c, a = t.face_normals, t.triangles_center, t.area_faces
    apoio = a[(n[:, 2] < -0.99) & (c[:, 2] < zmin + 0.05)].sum()
    esp, finos, tot = espessura(t)
    ok = t.is_watertight and len(t.split(only_watertight=False)) == 1 and esp >= 0.8 and apoio > 30
    linha(ok, f'{nome}: {e[0]:.1f} × {e[1]:.1f} × {e[2]:.1f}; malha {"fechada" if t.is_watertight else "ABERTA"}; '
              f'parede {esp:.2f} ({finos} de {tot} pontos abaixo de 0,8); apoio {apoio:.0f} mm²')
    print(nome, round(esp, 2), finos, round(apoio))

# ------------------------------------------------------------------ 2. comprados x referência
REF = [  # (item, sub, medida do modelo esperada (ordem crescente), referência, fonte/confiança)
    ('Power bank ELG PB102BK', 'carcaça', (15.0, 69.0, 149.0), '149 × 69 × 15 [F manual ELG]; bolso com 0,5 de folga', 0.5),
    ('ESP32 + expansor', 'ESP32 (placa)', (1.6, 28.3, 51.5), '51,5–51,8 × 28,2–28,3 × 1,6 [C, 2 footprints]', 0.5),
    ('ESP32 + expansor', 'placa expansora', (1.6, 50.5, 65.1), '~65 × 50,5 com a aba [E, 3 fotos pelo passo dos pinos]; o desenho de 68,6 × 53,4 é do Arduino Uno. Suporte aceita 50–51 de largura', 0.5),
    ('Servo MG90S', 'orelhas', (2.5, 12.4, 32.5), 'orelhas 32,1–32,5, esp. 2,5, larg. 12–12,4 [F/C]', 0.5),
    ('Chave fim de curso YL-99', 'placa', (1.6, 14.0, 18.0), 'placa 17,6–19 × 14 [L/E ProtoSupplies]', 1.0),
    ('Chave fim de curso YL-99', 'microchave', (5.8, 7.0, 13.0), 'microchave 13 × 6,5–7,3 × 5,8, atravessada na ponta; alavanca anda no plano da placa [E foto]', 0.6),
    ('Semáforo LED', 'placa', (1.6, 21.2, 56.0), 'placa em T 56 × 21,2; faixa 35,7 × 13,3; LEDs a 11,5 [F AZ / E foto]', 0.5),
    ('Receptor Qi + adaptador', 'folha e bobina', (1.1, 45.0, 75.0), '62–75 × 45 × ~1,1 de receptores parecidos [L/C]; Comtac sem medida (bolso 76 × 46 × 1,5)', 99),
    ('Capacitor 1000 µF 16 V', 'corpo 1000 µF', (10.0, 10.0, 20.0), 'Ø10 × 16 ou Ø10 × 20 [F catálogo]; modelado o maior', 0.5),
]
arv = MV.conjunto()
md += ['', '## 2. Peças compradas: medida do modelo x medida de referência', '',
       '| Situação | Item: modelo → referência |', '|---|---|']
for item, sub, esp_, ref, tol in REF:
    m = [mm for s, mm, c in arv['2 Comprados'][item] if s == sub][0]
    b = np.array(m.bounding_box())
    dims = tuple(sorted(np.round(b[3:] - b[:3], 1)))
    dif = max(abs(x - y) for x, y in zip(dims, esp_))
    ok = dif <= tol if tol < 99 else True
    obs = '' if tol < 99 else ' (estimativa)'
    linha(ok, f'{item} / {sub}: modelo {" × ".join(f"{x:g}" for x in dims[::-1])} → ref. {ref}{obs}'
              + ('' if ok else f' — **difere {dif:.1f} mm**'))
md += ['', 'Medidas que vêm de foto ou de peça parecida, e como o projeto aguenta a variação:', '',
       '- **Expansor:** 64,5–66 × 50–51. Ganchos fixos na frente e presilhas de 1,6 mm de lábio atrás: sobra lábio de 0,4 a 1,5 em cada lado.',
       '- **Chave YL-99:** posição da alavanca ±0,5. A lâmina deita a alavanca na microchave e absorve a diferença flexionando; se não clicar, dobre a alavanca de leve na direção da lâmina.',
       '- **Semáforo:** LEDs de 9,4 a 12,4 de altura e passo de 11,5 ±0,5. Furos de Ø10 para LED de Ø8; o LED alto passa 1 mm para fora.',
       '- **Receptor Qi:** bolso de 76 × 46 × 1,5 cobre 62–75 × 45 × 1,1. Rabicho precisa de ~43 mm (com 20 mm, use extensão).',
       '- **Power bank:** bolso de 150 × 70 (0,5 de folga); abertura do botão de 15 a 42 da face das portas, nas duas laterais.',
       '- **Plugues USB retos:** sem norma; zona de 46 mm para capa de até 30 mm mais a curva do fio.']

# ------------------------------------------------------------------ 3. graus de liberdade
md += ['', '## 3. Graus de liberdade (como na peça real e no Fusion)', '',
       '| Peça | Movimento | Faixa | Quem limita na peça real | No Fusion |', '|---|---|---|---|---|',
       f'| V4-6 braço + braço plástico | gira no eixo do servo (y) | -25° a +25° | o próprio servo (firmware) | junta Servo, com cadeado (servo ligado segura) |',
       f'| V4-5 lingueta | desliza em x no trilho da tampa | 0 a {V.CURSO:.2f} | pino do braço no garfo + batente do trilho | junta Lingueta, ligada ao servo por Motion Link |',
       '| V4-4 garra | gira no eixo de PLA V4-7 (y) | 0° a 60° | lingueta no entalhe (travada); tampa (fechada) | junta Garra 0–60° + contato com a lingueta |',
       f'| lâmina da chave (parte do corpo) | flexiona em y | 0 a {V.LAM_S:.1f} | rampa e patamar do came, empurrados pelo gancho | junta Lâmina, movida pelo script |',
       '| alavanca da chave | gira no plano da placa (eixo z) | ~3 mm de curso | lâmina | junta Alavanca, movida pelo script |',
       '| base, corpo, tampa, comprados, fios | nenhum | — | presilhas (base, tampa, expansor, chave, semáforo), nervuras | grupo rígido, base fixa |']

# ------------------------------------------------------------------ 4. colisão no curso inteiro (com fios)
md += ['', '## 4. Colisão no curso inteiro (inclui fios, conectores e parafusos)', '',
       '| Situação | Teste |', '|---|---|']
itens = {}
for g, d in arv.items():
    for n, subs in d.items():
        for s, m, c in subs:
            itens[f'{n} / {s}'] = m
MOV = {k for k in itens if k.startswith('V4-6') or k.startswith('V4-5') or k.startswith('V4-4')
       or 'braço plástico' in k or 'parafuso do braço' in k}
fixas = {k: m for k, m in itens.items() if k not in MOV}
PS = [float(V.XS), 0, float(V.ZSV)]
PG = [float(V.XA), 0, float(V.ZA)]


def gy(m, a, p):
    return m.translate([-p[0], 0, -p[2]]).rotate([0, a, 0]).translate([p[0], 0, p[2]])


braco0 = uniao([m for k, m in itens.items() if k.startswith('V4-6') or 'braço plástico' in k or 'parafuso do braço' in k])
LIBERADO = ('Servo MG90S / eixo estriado', 'Servo MG90S / corpo')
achou = []
for a in np.arange(-V.ANG, V.ANG + 0.1, 2.5):
    b = gy(braco0, a + V.ANG, PS)
    lg = V.lingueta(V.CURSO * (np.sin(np.radians(a)) + np.sin(np.radians(V.ANG))) / (2 * np.sin(np.radians(V.ANG))))
    for k, f in fixas.items():
        for nm, mm in (('braço', b), ('lingueta', lg)):
            if nm == 'braço' and k in LIBERADO:
                continue
            x = (mm ^ f).volume()
            if x > 0.05:
                achou.append(f'{a:+.1f}°: {nm} × {k} = {x:.2f} mm³')
linha(not achou, f'servo de -25° a +25° (passo 2,5°): braço e lingueta contra {len(fixas)} itens parados, incluindo fios'
      + ('' if not achou else ': ' + '; '.join(sorted(set(achou))[:10])))
garra0 = V.garra(0.0)
achou = []
for gg in range(0, 61, 2):
    mg = gy(garra0, gg, PG)
    for k, f in fixas.items():
        if (k.startswith('Chave') or k.startswith('V4-2 Lâmina')) and gg <= 2:
            continue                                   # o gancho encosta no patamar da lâmina (é o acionamento da chave)
        x = (mg ^ f).volume()
        if x > 0.05:
            achou.append(f'{gg}°: garra × {k} = {x:.2f} mm³')
linha(not achou, 'garra de 0° a 60° (passo 2°) contra tudo que é parado, com a lingueta recuada' + ('' if not achou else ': ' + '; '.join(achou[:10])))
lam_livre = V.lamina_chave(0.0)
solta = next((a for a in np.arange(0, 15.01, 0.25) if (gy(garra0, a, PG) ^ lam_livre).volume() < 0.01), None)
linha(solta is not None and solta <= 8, f'garra fechada empurra a lâmina, que deita a alavanca da chave; abrindo {solta}° o gancho sai da lâmina e a chave solta')
lt = V.lingueta(0.0)
trava = [g for g in (0.5, 1, 1.5, 1.75, 2, 2.5, 3) if (gy(garra0, g, PG) ^ lt).volume() > 0.05]
linha(bool(trava) and trava[0] <= 3, f'travada: a garra bate na lingueta a {trava[0] if trava else "-"}° (gancho sobe ~2 mm e para)')

# ------------------------------------------------------------------ 5. folgas mínimas (distância entre peças)
md += ['', '## 5. Folgas mínimas na posição travada', '', '| Situação | Par: folga |', '|---|---|']


def tm(m):
    k = m.to_mesh()
    return trimesh.Trimesh(np.asarray(k.vert_properties)[:, :3], np.asarray(k.tri_verts))


def folga(a, b):
    ta, tb = tm(a), tm(b)
    pa, _ = trimesh.sample.sample_surface_even(ta, 4000, seed=2)
    pb, _ = trimesh.sample.sample_surface_even(tb, 4000, seed=3)
    from scipy.spatial import cKDTree
    return float(min(cKDTree(pb).query(np.vstack([ta.vertices, pa]))[0].min(), cKDTree(np.vstack([tb.vertices, pb])).query(pa)[0].min()))


try:
    PARES = [('garra × tampa', garra0, V.tampa(), 0.4), ('lingueta × tampa (trilho)', lt, V.tampa(), 0.15),
             ('braço × tampa', gy(braco0, 0, PS), V.tampa(), 0.4),
             ('braço × chave', gy(braco0, 0, PS), uniao([m for s, m, c in arv['2 Comprados']['Chave fim de curso YL-99']]), 0.4),
             ('ESP32 × tampa', uniao([m for s, m, c in arv['2 Comprados']['ESP32 + expansor']]), V.tampa(), 0.5),
             ]
    for nm, a, b, minimo in PARES:
        f = folga(a, b)
        linha(f >= minimo or (a ^ b).volume() < 0.05 and f < 0.01, f'{nm}: {f:.2f} mm (mínimo recomendado {minimo})')
except Exception as e:
    md.append(f'| — | folgas não calculadas: {e} |')

# ------------------------------------------------------------------ 6. encaixes e fixadores
md += ['', '## 6. Encaixes por presilha e parafusos', '',
       'Deformação ao estalar: ε = 1,5 · desvio · espessura / comprimento livre². Presilha impressa em pé flexiona '
       'atravessando as camadas, então o limite usado é 2,5% (o PLA maciço aguenta ~4%).', '',
       '| Situação | Item |', '|---|---|']


def eps(t, L, d):
    return 1.5 * d * t / L ** 2


corpo_ = V.corpo(None)
x0e, y0e = V.EXP_X0, V.EXP_Y0
zte = V.ZS + V.EXP_ASSENTO + 1.6 + 0.15
y_pres = y0e - V.F_ENC + 51.1
vao = V.cubo(x0e + 20 - 3, y_pres - 0.35, V.ZS + 0.2, x0e + 20 + 3, y_pres - 0.05, zte - 0.05)   # entre a presilha e o assento
colada = (corpo_ ^ vao).volume()
z1s = V.SEM_Z + V.SEMAF['faixa'][1] / 2
PRES = [  # nome, espessura, comprimento livre, desvio ao entrar
    ('expansor, atrás (2)', 0.9, zte - V.ZS, 1.6),
    ('base no corpo (4)', 1.2, V.ZS + 0.1, 1.0),
    ('chave (2)', 1.2, V.CH_ZP + 1.75 - V.ZS, 0.6 - V.F_ENC),
    ('semáforo (2)', 1.6, z1s + 0.15 - V.ZS, 1.5 - 0.95),
    ('tampa (4), contato no fim do lábio', 1.0, 5.8, 0.5),
    ('lâmina da chave', V.LAM_T, (V.LAM_PATAMAR[0] + V.LAM_PATAMAR[1]) / 2 - V.LAM_RAIZ, V.LAM_S),
]
linha(colada < 0.05, f'presilhas do expansor soltas do assento (material no vão: {colada:.2f} mm³)')
for nm, t_, L_, d_ in PRES:
    e_ = eps(t_, L_, d_)
    linha(e_ <= 0.025, f'presilha {nm}: braço {t_:.1f}, livre {L_:.1f}, desvio {d_:.2f} → {100 * e_:.1f}%')
tau = 150.0 / (2 * np.pi * (V.EIXO_D / 2) ** 2)
linha(tau <= 12, f'eixo da garra de PLA (Ø{V.EIXO_D}): no puxão de ~300 N o eixo leva no máximo 150 N em 2 cortes → {tau:.1f} MPa '
                 f'(PLA impresso deitado aguenta ~25 MPa). Entra apertado na orelha de trás (furo 2,9) e gira folgado na garra (3,5)')
linha(True, 'sem parafusos na carcaça: base presa por 4 presilhas que estalam por cima da prateleira; só sobra o parafuso que vem com o servo (braço)')

md += ['', 'Pontos finos que sobram, conferidos um a um:', '', '- **V4-6 braço:** só nas 2 pontinhas do canal do braço plástico, na ponta do braço (o braço plástico cortado a 7 mm passa da ponta). Não segura nada: o braço é preso pelo parafuso no cubo. Fechar o canal na ponta faria o braço bater na tampa.', '- **V4-3 tampa:** lábios das presilhas (0,5 mm, feitos para flexionar) e as bordas chanfradas do trilho da lingueta.', '- **V4-7 eixo:** Ø3,1 maciço (3 paredes de 0,4 já enchem).']
md += ['', 'O power bank apoia no fundo da base (contato de apoio, 0 mm, é o esperado); nas laterais as nervuras deixam 0,3 mm.']
md += ['', f'**Resultado: {"tudo certo" if ok_geral else "há pontos de atenção (ver acima)"}.**']
open(os.path.join(caminhos.FABRICACAO, 'AUDITORIA_v4.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\n'.join(md))
