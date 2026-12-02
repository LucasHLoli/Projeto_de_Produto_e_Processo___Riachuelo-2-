"""A3c: braço do servo impresso em PLA, encaixado DIRETO no eixo do MG90S (sem o braço branco).

Substitui o conjunto "braço branco cortado + A3 colado por cima". O pino A3b continua separado e colado
(impresso deitado, porque em pé ele quebra).

O eixo do MG90S tem dentes de aço (20 ou 25 conforme o lote, ~Ø4,8 mm) e o fabricante não publica a medida.
Por isso o furo é LISO e um pouco menor que o eixo: ao apertar o braço no eixo, os dentes de aço abrem
as próprias ranhuras no PLA e o braço não patina. Quanto menor o furo, mais apertado.
A peça de teste T2 tem 5 furos (Ø4,5 a Ø4,9). O que entra com pressão firme de dedo e não gira na mão
é o certo: ponha esse valor em D_FURO_EIXO e rode este arquivo de novo.

Rodar (de dentro de prototipo/4-ferramentas): python braco_impresso.py
"""
import os
import numpy as np
import trimesh
from manifold3d import Manifold

import caminhos
import tagandgo_v2 as M
import tagandgo_v3 as C
from tagandgo_v2 import cubo, cil

D_FURO_EIXO = 4.6        # mm, escolhido pela peça de teste T2 (Ø4,5 / 4,6 / 4,7 / 4,8 / 4,9)
PROF_FURO = 3.0          # mm de eixo dentro do braço (o eixo sobe 3,2 mm acima da torre do servo)
FOLGA_TORRE = 0.3        # mm entre o fundo do braço e o topo da torre do servo
D_CUBO = 9.0             # cubo do braço em volta do furo (parede de ~2,2 mm)
D_PARAF, D_CABECA = 2.2, 4.6   # parafuso do servo (M2) e rebaixo da cabeça
FUROS_TESTE = (4.5, 4.6, 4.7, 4.8, 4.9)

# Referencial local do braço (igual ao do A3): origem no eixo do servo, z = 0 na altura Z_BRACO.
Z_TOPO_EIXO = -3.30                       # topo do eixo estriado (mesmo valor de comprados_detalhados.servo_sg90)
Z_TORRE = Z_TOPO_EIXO - 3.2               # topo da torre do servo
Z_FUNDO = Z_TORRE + FOLGA_TORRE           # fundo do braço impresso


def a3c_local(d_furo=D_FURO_EIXO):
    r = M.R_BIELA
    corpo = (cubo(-5, -5, -1.6, r + 3.5, 5, 3)
             + cil(0, 0, Z_FUNDO, 3, D_CUBO)               # cubo desce até o eixo
             + cil(r, 0, -1.6, 3, 7))
    corpo = corpo - cil(0, 0, Z_FUNDO - 1, Z_FUNDO + PROF_FURO, d_furo, 64)   # furo do eixo (aperto)
    corpo = corpo - cil(0, 0, Z_FUNDO - 1, 4, D_PARAF)                         # parafuso do servo
    corpo = corpo - cil(0, 0, 0.8, 4, D_CABECA)                                # cabeça embutida
    corpo = corpo - cil(r, 0, -2, 4, 3.4)                                      # furo do pino A3b (colado)
    # chanfro de entrada no furo do eixo (ajuda a centrar ao apertar)
    corpo = corpo - Manifold.cylinder(0.6, d_furo / 2 + 0.4, d_furo / 2, 48).translate([0, 0, Z_FUNDO - 0.01])
    return corpo


def a3c_posto(ang):
    """Na posição montada (mesmo referencial da montagem / Fusion)."""
    return C.P(a3c_local().rotate([0, 0, ang]).translate([M.SX, M.SY, M.Z_BRACO]))


def peca_teste():
    """T2: régua com 5 cubos iguais ao do braço, cada um com um furo. Os dentinhos na borda contam o furo (1 = Ø4,5)."""
    pecas = []
    for i, d in enumerate(FUROS_TESTE):
        x = i * 12.0
        cubo_t = cil(x, 0, 0, PROF_FURO + 1.5, D_CUBO, 64) - cil(x, 0, -1, PROF_FURO, d, 64) - cil(x, 0, -1, 10, D_PARAF)
        cubo_t = cubo_t - Manifold.cylinder(0.6, d / 2 + 0.4, d / 2, 48).translate([x, 0, -0.01])
        marcas = [cubo(x - 0.4 + (k - i / 2) * 1.6, D_CUBO / 2 - 0.2, 0, x + 0.4 + (k - i / 2) * 1.6, D_CUBO / 2 + 1.5, 1.2)
                  for k in range(i + 1)]
        for m in marcas:
            cubo_t = cubo_t + m
        pecas.append(cubo_t)
    base = cubo(-2, -1.5, 0, (len(FUROS_TESTE) - 1) * 12 + 2, 1.5, 1.2)
    t = base
    for p in pecas:
        t = t + p
    return t


def to_tm(m):
    k = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts))
    t.merge_vertices()
    return t


if __name__ == '__main__':
    import comprados_detalhados as K
    P = C.P
    servo = P(K.servo_sg90()[0][1] + K.servo_sg90()[1][1])          # corpo e torre (o eixo é conferido à parte)
    base = P(M.a_base_mecanismo())
    lpb = C.P_pt(M.SX, M.SY, M.Z_BRACO)
    erros = []
    for a in range(int(M.ANG_TRAVA), int(M.ANG_SOLTA) + 1, 5):
        b = a3c_posto(a)
        ling = P(M.a_lingueta(M.ling_off(a)))
        for nome, o in (('servo (corpo e torre)', servo), ('base A1', base), ('lingueta', ling)):
            x = (b ^ o).volume()
            if x > 0.05:
                erros.append(f'{a} graus: braço x {nome} = {x:.2f} mm3')
    # o eixo tem que entrar no furo (e só no furo)
    eixo = P(K.servo_sg90()[2][1])
    dentro = (a3c_posto(M.ANG_TRAVA) ^ eixo).volume()
    print('Braço impresso A3c x peças em volta (40 a 90 graus):', 'sem colisão' if not erros else '')
    for e in erros:
        print('  -', e)
    print(f'Eixo (desenhado Ø4,8) dentro do furo Ø{D_FURO_EIXO}: {dentro:.1f} mm3 de aperto (é o que os dentes cortam)')

    # impressão: face de cima (z = 3) na mesa, cubo para cima -> furo do eixo vertical, redondo, sem suporte
    t = to_tm(a3c_local().rotate([180, 0, 0]))
    t.apply_translation(-t.bounds[0])
    assert t.is_watertight
    pasta = os.path.dirname(caminhos.stl('A3_braco_biela'))
    out = os.path.join(pasta, 'A3c_braco_direto_no_eixo.stl')
    t.export(out)
    print(f'{out}  {t.extents[0]:.1f} x {t.extents[1]:.1f} x {t.extents[2]:.1f} mm')
    tt = to_tm(peca_teste())
    tt.apply_translation(-tt.bounds[0])
    out2 = caminhos.stl('T2_teste_furo_eixo_servo')
    tt.export(out2)
    print(f'{out2}  {tt.extents[0]:.1f} x {tt.extents[1]:.1f} x {tt.extents[2]:.1f} mm')
