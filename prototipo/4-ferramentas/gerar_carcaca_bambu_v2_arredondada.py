"""Carcaça PLA v2 — peça única, arredondada e pensada para manufatura aditiva (Bambu Lab H2D/H2S).

Mantém TODAS as medidas internas e furos da carcaça PLA original (gerar_carcaca_pla_e_zip.py):
interior 224 x 86 x 68,5 mm, furo USB, furo do botão, rasgos dos 5 batentes, degrau da prateleira
em z = 14..17 mm, 4 colunas M3 e tampa com os mesmos recortes.

O que muda (só por fora e em detalhes de impressão):
  1. Cantos verticais arredondados R6 por fora (parede continua com 3 mm, cantos internos R3).
  2. Tampa com borda de cima arredondada R2,5.
  3. Chanfro 0,6 mm na base da caixa (evita "pé de elefante") e na junta caixa/tampa (linha de
     partição em V: o fechamento fica bonito mesmo se as peças não ficarem 100% alinhadas).
  4. Degrau da prateleira com chanfro de 45° por baixo -> acaba a única parte pendurada da caixa.
  5. Parafusos M3 da tampa embutidos (rebaixo Ø6,4 x 2,5 mm) e furo piloto das colunas de 9 -> 12 mm,
     para o M3 x 16 continuar com rosca suficiente.
  6. 4 rebaixos Ø10 x 1 mm embaixo da caixa para pezinhos de silicone adesivos.
  7. Furos ajustados para PLA: pinos C9/C14 Ø5,1 (era 4,8 do MDF), rasgos dos batentes C2 com 0,3 mm
     de folga por lado, e o ponto frente-centro virou bloco de 12 mm no topo (a coluna inteira
     bloqueava o cabo do servo em z = 44 mm).

Rodar (de dentro de prototipo/4-ferramentas): python gerar_carcaca_bambu_v2_arredondada.py
"""
import os, sys
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, JoinType

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import caminhos
import tagandgo_v3 as C, caixa_encaixe as E, carcacas_lisas as CL
from tagandgo_v2 import MDF as T, cubo, cil, uniao

OUT = caminhos.CARCACA_PLA_V2
os.makedirs(OUT, exist_ok=True)

LX, LY, H, ZP = C.LX, C.LY, C.H, C.Z_PRAT
R_EXT = 6.0          # raio dos cantos verticais por fora
R_INT = R_EXT - T    # raio por dentro (parede uniforme de 3 mm)
R_TOPO = 2.5         # arredondado da borda de cima da tampa
CH = 0.6             # chanfro base / linha de partição
H_TAMPA = 9.0
PILOTO = 12.0        # profundidade do furo piloto M3 nas colunas
CB_D, CB_H = 6.4, 2.5  # rebaixo da cabeça do M3 na tampa
SEG = 96
# Furos ajustados para PLA (os valores originais eram para MDF cortado a laser, que amassa e abre um pouco):
D_PINO_PLA = 5.1     # pinos C9/C14 (ponta cônica 5,3 -> 4,7): no MDF era 4,8 (o MDF amassa; o PLA racharia)
FOLGA_BATENTE = 0.15  # folga extra por lado nos rasgos dos batentes C2 (MDF: 0,15/lado -> PLA: 0,30/lado)
FRENTE_CENTRO_ALT = 12.0  # ponto frente-centro: bloco só no topo (o cabo do servo passa embaixo dele)


def ret_redondo(x0, y0, x1, y1, r):
    """Retângulo com cantos arredondados (CrossSection)."""
    if r <= 0:
        return CrossSection.square([x1 - x0, y1 - y0]).translate([x0, y0])
    base = CrossSection.square([x1 - x0 - 2 * r, y1 - y0 - 2 * r]).translate([x0 + r, y0 + r])
    return base.offset(r, JoinType.Round, circular_segments=SEG)


def prisma(cs, z0, z1):
    return Manifold.extrude(cs, z1 - z0).translate([0, 0, z0])


def bloco_chanfrado(x0, y0, x1, y1, r, z0, z1, ch_baixo=0.0, ch_cima=0.0):
    """Bloco arredondado com chanfro de 45° embaixo e/ou em cima (via hull)."""
    partes = [prisma(ret_redondo(x0, y0, x1, y1, r), z0 + ch_baixo, z1 - ch_cima)]
    if ch_baixo:
        partes.append(prisma(ret_redondo(x0 + ch_baixo, y0 + ch_baixo, x1 - ch_baixo, y1 - ch_baixo,
                                         max(r - ch_baixo, 0.01)), z0, z0 + 0.01))
    if ch_cima:
        partes.append(prisma(ret_redondo(x0 + ch_cima, y0 + ch_cima, x1 - ch_cima, y1 - ch_cima,
                                         max(r - ch_cima, 0.01)), z1 - 0.01, z1))
    return Manifold.batch_hull(partes)


def to_tm(m):
    k = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts))
    t.merge_vertices()
    return t


# ---------------------------------------------------------------- CAIXA
XO0, YO0, XO1, YO1 = -T, -T, LX + T, LY + T
externo = bloco_chanfrado(XO0, YO0, XO1, YO1, R_EXT, -T, H, ch_baixo=CH, ch_cima=CH)
cavidade = prisma(ret_redondo(0, 0, LX, LY, R_INT), 0, H + 5)
caixa = externo - cavidade

u = C.FURO_USB
caixa = caixa - cubo(-T - 2, u[0], u[2], 2, u[1], u[3])
b = C.FURO_BOTAO
caixa = caixa - cubo(b[0], LY - 2, b[2], b[1], LY + T + 2, b[3])
for bx, by, be in C.BATENTES_PB:
    r = C.batente_rasgo(bx, by, be)
    f = FOLGA_BATENTE
    caixa = caixa - cubo(r[0] - f, r[1] - f, -T - 1, r[2] + f, r[3] + f, 1)


def degrau(x0, y0, x1, y1, lado):
    """Degrau 2,5 mm de z = ZP-3..ZP com chanfro 45° por baixo (desce mais 2,5 mm encostado na parede)."""
    topo = cubo(x0, y0, ZP - 3.0, x1, y1, ZP)
    e = 0.01
    pe = {'frente': cubo(x0, y0, ZP - 5.5, x1, y0 + e, ZP - 5.5 + e),
          'tras': cubo(x0, y1 - e, ZP - 5.5, x1, y1, ZP - 5.5 + e),
          'esq': cubo(x0, y0, ZP - 5.5, x0 + e, y1, ZP - 5.5 + e),
          'dir': cubo(x1 - e, y0, ZP - 5.5, x1, y1, ZP - 5.5 + e)}[lado]
    return Manifold.batch_hull([topo, pe])


caixa = uniao([caixa,
               degrau(0, 0, LX, 2.5, 'frente'),
               degrau(0, LY - 2.5, 38.0, LY, 'tras'),
               degrau(192.0, LY - 2.5, LX, LY, 'tras'),
               degrau(0, 0, 2.5, LY, 'esq'),
               degrau(LX - 2.5, 0, LX, LY, 'dir')])
# o USB passa rente ao degrau esquerdo: reabre a passagem (mesmo recorte do original)
caixa = caixa - cubo(-T - 2, u[0], u[2], 2, u[1], u[3])

for nome_pt, x0, y0, x1, y1, px, py in CL.PONTOS_TAMPA:
    xa = 0.0 if x0 < 1.0 else x0
    xb = LX if x1 > LX - 1.0 else x1
    ya = 0.0 if y0 < 1.0 else y0
    yb = LY if y1 > LY - 1.0 else y1
    if nome_pt == 'frente-centro':
        # bloco de 12 mm no topo, preso na parede da frente, com chanfro 45° por baixo (imprime sem suporte)
        zb = H - FRENTE_CENTRO_ALT
        topo = cubo(xa - 0.5, ya - 0.5, zb, xb + 0.5, yb + 0.5, H)
        pe = cubo(xa - 0.5, -0.5, zb - (yb + 0.5), xb + 0.5, 0.0, zb - (yb + 0.5) + 0.01)
        coluna = Manifold.batch_hull([topo, pe])
    else:
        coluna = cubo(xa - 0.5, ya - 0.5, 0.0, xb + 0.5, yb + 0.5, H)
    caixa = caixa + (coluna - cil(px, py, H - PILOTO, H + 1.0, CL.D_M3_PILOTO))
caixa = caixa ^ externo   # nada sai para fora da casca arredondada

# pezinhos adesivos (rebaixo por baixo, abre para a mesa -> sem suporte)
for fx, fy in [(9, 9), (LX - 9, 9), (9, LY - 9), (LX - 9, LY - 9)]:
    caixa = caixa - cil(fx, fy, -T - 1, -T + 1.0, 10.0)

# ---------------------------------------------------------------- TAMPA
tampas = CL.tampas_lisas(CL.D_M3_MDF)
for ch in tampas:
    ch.furos = ([(x, y, D_PINO_PLA) for x, y in E.PINO_SEM]
                + [(px, py, CL.D_M3_MDF) for _, _, _, _, _, px, py in CL.PONTOS_TAMPA])
tampa_orig = uniao([c.solido() for c in tampas])
z0t, z1t = H, H + H_TAMPA

# casca da tampa: chanfro 0,6 embaixo (linha de partição) + borda de cima arredondada R2,5
rt = R_TOPO
pecas_casca = [prisma(ret_redondo(XO0 + CH, YO0 + CH, XO1 - CH, YO1 - CH, R_EXT - CH), z0t, z0t + 0.01),
               prisma(ret_redondo(XO0, YO0, XO1, YO1, R_EXT), z0t + CH, z1t - rt)]
cx0, cy0, cx1, cy1 = XO0 + R_EXT, YO0 + R_EXT, XO1 - R_EXT, YO1 - R_EXT
toro = CrossSection.circle(rt, SEG // 2).translate([R_EXT - rt, 0]).revolve(SEG).translate([0, 0, z1t - rt])
for x, y in [(cx0, cy0), (cx1, cy0), (cx0, cy1), (cx1, cy1)]:
    pecas_casca.append(toro.translate([x, y, 0]))
casca_tampa = Manifold.batch_hull(pecas_casca)
tampa = tampa_orig ^ casca_tampa
for *_, px, py in CL.PONTOS_TAMPA:
    tampa = tampa - cil(px, py, z1t - CB_H, z1t + 1, CB_D)

# ---------------------------------------------------------------- PRATELEIRA (cantos acompanham o R3 interno)
rs = [C.FURO_CABO, C.furo_servo_A()]
prat_f = E.ret(0.3, 0.3, LX - 0.3, LY - 0.3)
for r in rs:
    prat_f = prat_f - E.ret(*r)
for _, x0, y0, x1, y1, _, _ in CL.PONTOS_TAMPA:
    xa = 0.0 if x0 < 1.0 else x0
    xb = LX if x1 > LX - 1.0 else x1
    ya = 0.0 if y0 < 1.0 else y0
    yb = LY if y1 > LY - 1.0 else y1
    prat_f = prat_f - E.ret(xa - 0.9, ya - 0.9, xb + 0.9, yb + 0.9)
prat = E.Chapa('Prateleira PLA', prat_f, [(x, y, D_PINO_PLA) for x, y in E.PINO_A1 + E.PINO_C7 + E.PINO_CH],
               lambda m: m.translate([0, 0, ZP])).solido()
prat = prat ^ prisma(ret_redondo(0.3, 0.3, LX - 0.3, LY - 0.3, R_INT), ZP - 1, ZP + 10)

# ---------------------------------------------------------------- CONFERÊNCIAS
tm_caixa, tm_tampa, tm_prat = to_tm(caixa), to_tm(tampa), to_tm(prat)
for nome, t in [('caixa', tm_caixa), ('tampa', tm_tampa), ('prateleira', tm_prat)]:
    assert t.is_watertight, nome
    assert len(t.split(only_watertight=False)) == 1, nome

interf_cp = (caixa ^ prat).volume()
interf_ct = (caixa ^ tampa).volume()
print(f'Interferencia caixa x prateleira: {interf_cp:.3f} mm3 | caixa x tampa: {interf_ct:.3f} mm3')
assert interf_cp < 1.0 and interf_ct < 1.0

# material NOVO dentro do espaço útil interno (comparado com a cavidade retangular original)
espaco_util = cubo(0, 0, 0, LX, LY, H)
orig_interno = (cubo(0, 0, ZP - 3, LX, 2.5, ZP) + cubo(0, LY - 2.5, ZP - 3, 38, LY, ZP)
                + cubo(192, LY - 2.5, ZP - 3, LX, LY, ZP) + cubo(0, 0, ZP - 3, 2.5, LY, ZP)
                + cubo(LX - 2.5, 0, ZP - 3, LX, LY, ZP))
for _, x0, y0, x1, y1, *_ in CL.PONTOS_TAMPA:
    orig_interno = orig_interno + cubo(x0 - 0.5, y0 - 0.5, 0, x1 + 0.5, y1 + 0.5, H)
novo = ((caixa ^ espaco_util) - orig_interno)
bb = novo.bounding_box()
print(f'Material novo dentro da caixa: {novo.volume()/1000:.2f} cm3 (cantos R3 + chanfros do degrau), '
      f'z entre {bb[2]:.1f} e {bb[5]:.1f} mm, max {max(2.5, R_INT*(2**0.5-1)):.1f} mm da parede')


def overhang(t):
    n, c, a = t.face_normals, t.triangles_center, t.area_faces
    zmin = t.bounds[0][2]
    return float(a[(n[:, 2] < -0.70) & (c[:, 2] > zmin + 0.3)].sum())


MESA_X, MESA_Y = 325.0, 320.0
linhas = []
arquivos = [('01_caixa_v2.stl', tm_caixa, '3 paredes, 20% giroide'),
            ('02_tampa_v2.stl', tm_tampa, '4 paredes, 25% giroide'),
            ('03_prateleira_v2.stl', tm_prat, '3 paredes, 20% giroide')]
y = 0.0
junto = []
for nome, t, cura in arquivos:
    t = t.copy()
    t.apply_translation(-t.bounds[0])
    t.export(os.path.join(OUT, nome))
    e = t.extents
    linhas.append(f'{nome:24s} {e[0]:6.1f} x {e[1]:6.1f} x {e[2]:5.1f} mm  {t.volume/1000:6.1f} cm3  '
                  f'pendurado>45: {overhang(t):4.0f} mm2  -> {cura}, SEM suporte')
    print(linhas[-1])
    j = t.copy(); j.apply_translation([0, y, 0]); junto.append(j)
    y += e[1] + 8.0
tot = trimesh.util.concatenate(junto)
tot.apply_translation([MESA_X / 2 - tot.bounds.mean(axis=0)[0], MESA_Y / 2 - tot.bounds.mean(axis=0)[1], 0])
assert tot.bounds[0][0] >= 10 and tot.bounds[1][0] <= MESA_X - 10 and tot.bounds[0][1] >= 10 and tot.bounds[1][1] <= MESA_Y - 10
tot.export(os.path.join(OUT, 'MESA_UNICA_V2_3_PECAS.stl'))
print(f'MESA_UNICA_V2_3_PECAS.stl  {tot.extents[0]:.1f} x {tot.extents[1]:.1f} x {tot.extents[2]:.1f} mm')

# montado (só para visualizar)
montado = trimesh.util.concatenate([tm_caixa, tm_prat, tm_tampa])
montado.export(os.path.join(OUT, 'VISUALIZAR_montado_v2.stl'))

open(os.path.join(OUT, 'LEIA_CONFIG_BAMBU.txt'), 'w', encoding='utf-8').write(
    '=== CARCACA PLA V2 - ARREDONDADA, PECA UNICA - BAMBU LAB H2D / H2S ===\n'
    'Mesmas medidas internas e furos da carcaca PLA original. Muda so o acabamento e detalhes de impressao.\n\n'
    + '\n'.join(linhas) + '\n\n'
    'Bambu Studio: PLA (ou PETG para o produto final), camada 0,20 mm, sem suporte.\n'
    'Caixa e prateleira: face de baixo na placa. Tampa: face de baixo na placa (arredondado para cima).\n'
    'MESA_UNICA_V2_3_PECAS.stl = as 3 pecas numa placa so (1 bico).\n'
    'VISUALIZAR_montado_v2.stl = so para ver montado, NAO imprimir.\n\n'
    'Parafusos: 4x M3 x 16 mm, cabeca embutida no rebaixo da tampa (O6,4 x 2,5 mm). Cabeca ate 6 mm de diametro.\n'
    'Pezinhos: 4x pe de silicone adesivo O10 mm nos rebaixos de baixo (opcional).\n')
print('OK ->', os.path.abspath(OUT))

