"""Carcaça 100% PLA em PEÇA ÚNICA (sem corte/encaixe) para Bambu Lab da linha H2
(H2D: 325 x 320 x 320 mm com 1 bico; H2S: 340 x 320 x 340 mm).

Reaproveita EXATAMENTE a geometria de gerar_carcaca_pla_e_zip.py (caixa, tampa e prateleira),
só que sem o split_xy_vertical. Não mexe no ZIP nem nos arquivos da Ender-3.

Rodar (de dentro de prototipo/4-ferramentas): python gerar_carcaca_pla_bambu.py
"""
import os
import numpy as np
import trimesh

AQUI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(AQUI, 'gerar_carcaca_pla_e_zip.py')

# Executa só a parte de geometria do gerador original (antes do corte em 2 metades)
codigo = open(SRC, encoding='utf-8').read()
corte = codigo.index('caixa_esq, caixa_dir = split_xy_vertical')
ns = {'__file__': SRC, '__name__': 'carcaca_geom'}
exec(compile(codigo[:corte], SRC, 'exec'), ns)
to_tm = ns['to_tm']

import caminhos
OUT = caminhos.PLA_PECA_UNICA_V1   # substituida pela v2 arredondada (2-fabricacao/carcaca_PLA_v2_bambu)
os.makedirs(OUT, exist_ok=True)

# Mesa segura para qualquer H2 com 1 bico (menor caso: H2D 1 bico = 325 x 320) -> uso 300 x 300 c/ margem
MESA_X, MESA_Y, MARGEM = 325.0, 320.0, 10.0


def overhang(t):
    n, c, a = t.face_normals, t.triangles_center, t.area_faces
    zmin = t.bounds[0][2]
    return float(a[(n[:, 2] < -0.70) & (c[:, 2] > zmin + 0.3)].sum())


def preparar(m, nome):
    t = to_tm(m)
    t.apply_translation(-t.bounds[0])
    assert t.is_watertight, f'malha aberta: {nome}'
    assert len(t.split(only_watertight=False)) == 1, f'{nome} nao e peca unica'
    return t


pecas = [
    ('01_caixa_inteira.stl', preparar(ns['caixa_pla'], 'caixa'), '3 paredes, 20% giroide, SEM suporte'),
    ('02_tampa_inteira.stl', preparar(ns['tampa_pla'], 'tampa'), '4 paredes, 25% giroide, SEM suporte'),
    ('03_prateleira_inteira.stl', preparar(ns['prat_pla'], 'prateleira'), '3 paredes, 20% giroide, SEM suporte'),
]

linhas = []
for nome, t, cura in pecas:
    t2 = t.copy()
    t2.apply_translation([MESA_X / 2 - t2.extents[0] / 2, MESA_Y / 2 - t2.extents[1] / 2, 0])
    assert t2.extents[0] <= MESA_X - 2 * MARGEM and t2.extents[1] <= MESA_Y - 2 * MARGEM
    t2.export(os.path.join(OUT, nome))
    e = t2.extents
    linhas.append(f'{nome:28s} {e[0]:6.1f} x {e[1]:6.1f} x {e[2]:5.1f} mm  {t2.volume/1000:6.1f} cm3  '
                  f'pendurado>45: {overhang(t2):5.0f} mm2  -> {cura}')
    print(linhas[-1])

# Mesa unica com as 3 pecas (empilhadas em Y, 8 mm entre elas)
y = 0.0
junto = []
for _, t, _ in pecas:
    t2 = t.copy()
    t2.apply_translation([0, y, 0])
    junto.append(t2)
    y += t2.extents[1] + 8.0
tot = trimesh.util.concatenate(junto)
tot.apply_translation([MESA_X / 2 - tot.bounds.mean(axis=0)[0], MESA_Y / 2 - tot.bounds.mean(axis=0)[1], 0])
assert tot.bounds[0][0] >= MARGEM and tot.bounds[1][0] <= MESA_X - MARGEM, tot.bounds
assert tot.bounds[0][1] >= MARGEM and tot.bounds[1][1] <= MESA_Y - MARGEM, tot.bounds
assert tot.is_watertight and abs(tot.bounds[0][2]) < 1e-6
tot.export(os.path.join(OUT, 'MESA_UNICA_BAMBU_3_PECAS.stl'))
linha_tot = (f'MESA_UNICA_BAMBU_3_PECAS.stl {tot.extents[0]:6.1f} x {tot.extents[1]:6.1f} x {tot.extents[2]:5.1f} mm  '
             f'{tot.volume/1000:6.1f} cm3')
print(linha_tot)

open(os.path.join(OUT, 'LEIA_CONFIG_BAMBU.txt'), 'w', encoding='utf-8').write(
    '=== CARCACA 100% PLA - PECA UNICA (SEM CORTE) - BAMBU LAB H2D / H2S ===\n'
    'Mesma geometria da carcaca encaixavel (Ender-3), so que sem o corte em x=148 mm:\n'
    'caixa, tampa e prateleira saem cada uma em 1 peca so. Nao precisa colar nada.\n'
    'Todas ja deitadas na orientacao de impressao, base em z=0.\n\n'
    + '\n'.join(linhas) + '\n' + linha_tot + '\n\n'
    'Bambu Studio: impressora H2D ou H2S, PLA, camada 0,20 mm, placa texturizada ou Cool Plate SuperTack.\n'
    'Nenhuma peca precisa de suporte. Brim opcional so na caixa (paredes de 71,5 mm de altura).\n'
    'A MESA_UNICA cabe em 1 bico (H2D 325x320 / H2S 340x320) - nao precisa usar os 2 bicos.\n\n'
    'Montagem: prateleira apoia no degrau interno (z=14..17 mm); tampa fecha com 4x M3 x 16 mm\n'
    'nas 4 colunas com furo piloto 2,7 mm ja integradas na caixa.\n')
print('OK ->', os.path.abspath(OUT))
