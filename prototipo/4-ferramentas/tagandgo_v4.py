"""Tag&Go protótipo v4: carcaça 100% PLA, 6 peças impressas, projetada para manufatura aditiva.

Mesmo princípio da versão A (garra com dentes + gancho travado por lingueta movida por servo),
com estas mudanças em relação à v3:
- power bank embaixo, numa bandeja (BASE); prateleira, paredes e todos os suportes numa peça só (CORPO);
- servo DEITADO (eixo em y): o braço gira num plano vertical e empurra a lingueta direto, sem garfo nem haste;
- a lingueta corre num trilho em C embaixo da TAMPA, a mesma peça que guia o gancho;
- uniões por encaixe: presilhas (expansor, chave, semáforo, tampa), ranhuras com chanfro (servo),
  nervuras com chanfro (power bank). Parafusos: 4x M3x10 (base -> corpo) e 1x M3x40 (eixo da garra).

Regras de DfAM aplicadas (conferidas por verificar_v4.py):
- nenhuma peça precisa de suporte: faces voltadas para baixo só na mesa, a 45° ou em pontes curtas;
- furos horizontais em gota (ponta para cima na orientação de impressão);
- parede mínima 1,2 mm (3 perímetros de 0,4); folga 0,3 mm em peça móvel e 0,2 a 0,3 em encaixe;
- chanfro de entrada de 45° em todo encaixe; chanfro de 0,5 mm na borda que encosta na mesa (pé de elefante);
- cada peça cabe inteira na mesa da Ender-3 Pro (220 x 220).

Coordenadas: origem no canto interno do fundo da base (face de cima do fundo). x = comprimento,
y = largura, z = altura, em mm. Medidas das peças compradas: 0-gestao/medidas-reais.md.
Rodar: python tagandgo_v4.py  (grava os STL em 1-produto, já na orientação de impressão)
"""
import os
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, FillRule, JoinType

SEG = 48

# ======================= peças compradas =======================
# Medidas e fontes: 0-gestao/medidas-reais.md e 2-fabricacao/REVISAO_MEDIDAS_v4.md (rodada de 02/12/2026).
PB = (149.0, 69.0, 15.0)              # power bank ELG PB102BK: manual oficial ELG [F]
PB_PORTAS = (15.0, 34.5, 54.0)        # centros USB-A, USB-C, USB-A na face curta, a partir de uma borda longa [E render ELG]
PB_BOTAO = (15.0, 42.0)               # faixa do botão a partir da face das portas (fontes: 20 a 37) [E]
QI = (76.0, 46.0, 1.5)                # bolso do receptor Qi: cobre 62 a 75 x 45 x ~1,1 de receptores parecidos [L/C outra marca]
EXP = (65.1, 50.5)                    # expansor ESP32 30P: 3 fotos medidas pelo passo dos pinos [E] (faixa 64,5-66 x 50-51)
EXP_PRINC = 62.3                      # comprimento da borda principal; o resto é a aba do lado oposto aos conectores
EXP_ABA = (32.0, 4.9)                 # largura da aba e deslocamento do centro dela para o lado do P4 [E]
EXP_CONECT = dict(usbc=13.5, micro=32.75, p4=43.8)   # centros a partir da borda longa do lado do USB-C [E]
# semáforo em T: faixa dos LEDs, pescoço e cabeça (com os 4 pinos em 90°) [E foto ProtoSupplies, total 56 x 21 x 11 F]
SEMAF = dict(faixa=(35.7, 13.3), pescoco=(11.7, 5.7), cabeca=(8.6, 21.2), passo=11.5, led1=6.2, led_alt=(9.4, 12.4), pcb=1.6)
# chave YL-99: placa 18 x 14 + microchave atravessada na ponta (13 x 6,5 x 5,8); a alavanca anda NO PLANO DA PLACA,
# no sentido do comprimento, em direção aos pinos; ativa em LOW (pull-up de 10 k) [L ProtoSupplies, E foto]
CHAVE = dict(pcb=(18.0, 14.0), chave=(13.0, 7.0, 5.8), desce=1.0, alav=12.9, livre=3.0, curso=(2.0, 3.0), pinos=6.9, housing=8.0)
# Servo MG90S [C]: da base da orelha ao fundo 18,3 a 21; do fundo ao topo do eixo 32,5; braço plástico ~2,5.
# Base da orelha -> topo do braço plástico: 14,0 a 16,7. O berço posiciona a orelha; o pino do braço é longo o
# bastante para cobrir essa variação, então não há calço.
SV = dict(c=22.7, l=12.4, eixo_ponta=5.2, orelhas=32.5, orelha_e=2.5, braco_max=16.7, braco_min=14.0,
          fundo_max=21.0, fundo_min=18.3, topo_corpo=28.4)

# ======================= regras =======================
W = 2.0            # parede
FUNDO = 2.5        # fundo da base (1,0 de PLA embaixo do bolso de 1,5 do receptor Qi)
PRAT = 2.4         # prateleira (fundo do corpo)
F_MOV = 0.3        # folga de peça móvel
F_ENC = 0.25       # folga de encaixe
CHF = 0.5          # chanfro da borda na mesa (corpo)
R_EXT = 4.0        # raio das 4 arestas verticais da caixa (por dentro fica R_EXT - W = 2 mm: parede constante)
CHF_BASE = 1.0     # chanfro da borda de baixo da base
CHF_TAMPA = 1.5    # chanfro da borda de cima da tampa (é a borda que o cliente toca; imprime na mesa, por isso chanfro e não raio)

# ======================= leiaute =======================
# Plugues RETOS de cabo comum (sem norma achada; envelope folgado de cabo de celular): capa + alívio a partir da porta,
# largura e altura da capa, e raio da curva do fio logo depois da capa.
PLUG_A = (30.0, 17.0, 9.0)            # USB-A reto (power bank)
PLUG_M = (27.0, 12.0, 8.0)            # micro-USB reto (expansor e receptor Qi)
ADAPT_C = (15.0, 12.0, 6.5)           # adaptador reto micro-USB fêmea -> USB-C macho (Qi na USB-C do power bank)
R_CABO, D_CABO = 9.0, 3.6
ZONA_PLUGUE = 46.0                    # plugue reto do power bank + curva do fio (era 14 para plugue em L)
XI = ZONA_PLUGUE + PB[0] + 1.5 + 6.0  # 202,5: interno em x (o fim tem as presilhas da base)
YI = 72.0                             # interno em y
PB_X0, PB_Y0 = ZONA_PLUGUE, (YI - PB[1]) / 2
Z_BASE = PB[2] + 0.5                  # topo da base = fundo da prateleira (15,5)
ZS = Z_BASE + PRAT                    # topo da prateleira (17,9)
H_UP = 35.0                           # da prateleira à face de baixo da tampa
RIM = ZS + H_UP                       # topo do corpo (52,9)
T_PLACA = 3.0
TT = RIM + T_PLACA                    # topo da tampa (55,9)
T_BLOCO = 11.0                        # espessura da tampa na região dos dentes: os dentes descem como na v3 e
                                      # terminam 0,5 acima da face de baixo, então a lingueta passa por baixo deles
HB = TT - T_BLOCO                     # face de baixo do bloco dos dentes (46,9)

# garra: eixo na parede do fundo (x = XI), garra deitada para -x
GY = 18.0                             # linha central da garra em y (perto da frente: atrás fica a chave, que tem 46 mm com os fios)
XA = XI                               # eixo da garra em x
VAO = 1.5                             # pano entre a garra fechada e a tampa
GZ0 = TT + VAO                        # fundo da garra fechada
EIXO_DZ = 4.0
ZA = GZ0 + EIXO_DZ                    # altura do eixo
DENTES_U = [18.0, 32.0, 46.0, 60.0]   # distância de cada dente ao eixo
DENTE_V, DENTE_U = 25.0, 4.0          # largura (y) e espessura (x) do dente
DENTE_FUNDO = -10.0                   # o dente desce 10 mm abaixo do fundo da garra (fica 0,5 acima da face de baixo do bloco)
FOLGA_PANO = 1.75
GANCHO_U = 72.0
GANCHO_HU, GANCHO_HV = 4.0, 4.5       # meia largura do gancho em x e em y
Z_GANCHO_BAIXO = HB - 8.8
Z_ENTALHE = (HB - 5.2, HB + 2.3)
ENT_FUNDO, ENT_HV = 2.5, 3.4          # entalhe: 2,5 de fundo, 6,8 de largura (paredes laterais de 1,1)
X_GANCHO = XA - GANCHO_U              # centro do gancho em x (98,5)
X_FACE_GANCHO = X_GANCHO + GANCHO_HU  # face do gancho voltada para a lingueta (102,5)

# lingueta (posição travada)
Z_LING = (HB - 6.6, HB - 0.4)         # corpo
Z_PONTA = (HB - 3.2, HB - 0.4)        # ponta que entra no entalhe (mesma faixa da v3)
LING_HV = 3.1
X_PONTA = X_FACE_GANCHO - ENT_FUNDO + 0.5      # entra 2,0 mm e fica 0,5 antes do fundo do entalhe
X_CORPO_LING = X_FACE_GANCHO + 0.5             # o corpo para 0,5 antes da face do gancho
X_PINO_T = X_PONTA + 20.0                      # pino do braço, travada
LING_X1 = X_PONTA + 27.0
Z_PINO = HB - 4.0

# servo deitado: biela no plano xz
R_BIELA, ANG = 5.5, 25.0                       # -25° trava, +25° solta
XS = X_PINO_T + R_BIELA * np.sin(np.radians(ANG))
ZSV = Z_PINO - R_BIELA * np.cos(np.radians(ANG))
CURSO = 2 * R_BIELA * np.sin(np.radians(ANG))
Z_GARFO = Z_PINO + R_BIELA * (1 - np.cos(np.radians(ANG))) + 1.5 + 0.3   # topo do rasgo: o pino sobe 0,5 no meio do curso
Y_LING1 = GY + LING_HV                         # face +y da lingueta
Y_BRACO0 = Y_LING1 + 0.5                       # face -y do braço impresso (caso mais alto do braço plástico)
BRACO_E, CANAL_E = 4.0, 1.6
Y_CHIFRE = Y_BRACO0 + BRACO_E - CANAL_E        # topo do braço plástico do servo (face -y)
Y_ORELHA = Y_CHIFRE + SV['braco_max']          # base da orelha (face voltada para o fundo do servo)
PINO_L = 0.5 + (SV['braco_max'] - SV['braco_min']) + 2 * LING_HV   # o pino atravessa a lingueta no pior caso

# lâmina da chave: o gancho desce, bate na rampa e empurra a lâmina para +y; depois desliza na face reta (patamar),
# então a lâmina fica sempre no mesmo lugar com pano fino, grosso ou sem pano. A lâmina empurra a alavanca da chave.
LAM_X = (X_GANCHO - 3.5, X_GANCHO + 0.5)      # 4 de largura, do lado da face -x do gancho (a lingueta fica do lado +x)
LAM_Y0, LAM_T = GY + GANCHO_HV + 0.4, 0.8      # face -y do núcleo da lâmina (livre) e espessura
LAM_S = 5.5                                    # quanto o gancho empurra a lâmina no patamar
LAM_PATAMAR = (Z_GANCHO_BAIXO - 2.0, Z_GANCHO_BAIXO + 2.5)   # cobre a garra 1,5 abaixo (sem pano) a 2 acima (pano grosso)
LAM_RAIZ = Z_BASE + 0.6                        # a lâmina nasce num rebaixo da prateleira (fica mais comprida e flexível)
# chave deitada atrás da lâmina, comprimento em +y, microchave virada para a lâmina, alavanca empurrada para +y
CH_FOLGA = 1.2                                 # entre a lâmina (livre) e a alavanca (livre): empurrada, a lâmina deita a alavanca
                                               # na microchave (curso todo, 3,0); alavanca com mais ou menos folga a lâmina absorve flexionando
CH_ZM = LAM_RAIZ + 17.0                        # altura do meio da alavanca na lâmina (onde a lâmina já andou ~80%)
CH_ZP = CH_ZM - (CHAVE['chave'][2] / 2 - CHAVE['desce'])     # face de baixo da placa
CH_YF = LAM_Y0 + LAM_T + CH_FOLGA + CHAVE['livre']           # face da microchave do lado da alavanca
CH_YP = CH_YF + CHAVE['chave'][1]                            # começo da placa
CH_XC = X_GANCHO - 7.5                         # centro da placa em x: a ponta da alavanca (lado do VCC, +x) fica na lâmina
# semáforo: em pé contra a parede da frente, cabeça para -x (pinos para a zona dos plugues), LEDs pelos furos da parede
SEM_X0 = 60.0                                  # ponta da cabeça
SEM_Z = ZS + 15.0                              # altura do centro dos LEDs (a cabeça de 21,2 cabe centrada ou não)
SEM_YF = 9.4                                   # face da placa voltada para a parede (LED de 9,4 encosta na parede; de 12,4 passa 1 mm)
# expansor: bolso com ganchos fixos na frente e presilhas flexíveis atrás
EXP_X0 = ZONA_PLUGUE + 0.5                     # borda dos conectores
EXP_Y0 = 16.0                                  # borda do lado do USB-C (frente)
EXP_ASSENTO = 8.0                              # alto: as presilhas ficam compridas (curso de 1,6 mm com ~2% de deformação)
EXP_ALT = EXP_ASSENTO + 1.6 + 2.5 + 14.5 + 3.0 # até o topo dos housings Dupont e a curva dos fios
# presilhas da base no corpo (no lugar dos 4 parafusos): x da face do braço, y0, y1, sentido do lábio
PRES_BASE = [(1.0, 33.0, 41.0, +1), (1.0, 65.0, 71.0, +1), (XI - 2.2, 10.0, 18.0, -1), (XI - 2.2, 54.0, 62.0, -1)]
# furo do cabo USB na prateleira (o plugue micro-USB passa por ele na montagem)
FURO_USB = (2.5, 42.0, 22.0, 64.0)
# dobradiça (orelhas no corpo)
ORELHA1_Y = (GY - 14.5 - 3.0, GY - 14.5)       # lado da cabeça do parafuso (passa livre)
ORELHA2_Y = (GY + 14.5, GY + 14.5 + 8.0)       # lado da rosca (furo piloto)


# ======================= utilitários =======================
def cubo(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cil(x, y, z0, z1, d, seg=SEG):
    return Manifold.cylinder(z1 - z0, d / 2, d / 2, seg).translate([x, y, z0])


def cone(x, y, z0, z1, d0, d1, seg=SEG):
    return Manifold.cylinder(z1 - z0, d0 / 2, d1 / 2, seg).translate([x, y, z0])


def cil_y(x, z, y0, y1, d, seg=SEG):
    return Manifold.cylinder(y1 - y0, d / 2, d / 2, seg).rotate([-90, 0, 0]).translate([x, y0, z])


def gota_y(x, z, y0, y1, d, cima=1):
    """Furo horizontal em y com ponta de 45° (gota): imprime sem suporte. cima=+1 ponta em +z, -1 em -z."""
    r = d / 2
    q = Manifold.cube([r * np.sqrt(2)] * 2 + [y1 - y0]).translate([-r * np.sqrt(2) / 2] * 2 + [0]).rotate([0, 0, 45])
    q = q.rotate([-90, 0, 0]).translate([x, y0, z])
    corte = cubo(x - r, y0 - 1, z, x + r, y1 + 1, z + 2 * r) if cima > 0 else cubo(x - r, y0 - 1, z - 2 * r, x + r, y1 + 1, z)
    return cil_y(x, z, y0, y1, d) + (q ^ corte)


def uniao(ms):
    ms = [m for m in ms if not m.is_empty()]
    return Manifold.batch_boolean(ms, __import__('manifold3d').OpType.Add) if len(ms) > 1 else ms[0]


def prisma_xz(pts, y0, y1):
    """Extrusão em y de um polígono no plano (x, z)."""
    cs = CrossSection([[(p[0], p[1]) for p in pts]], FillRule.NonZero)
    return Manifold.extrude(cs, y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def prisma_yz(pts, x0, x1):
    """Extrusão em x de um polígono no plano (y, z)."""
    cs = CrossSection([[(-p[1], p[0]) for p in pts]], FillRule.NonZero)
    return Manifold.extrude(cs, x1 - x0).rotate([0, 90, 0]).translate([x0, 0, 0])


def ret_arred(x0, y0, x1, y1, z0, z1, r):
    """Prisma de seção retangular com as 4 arestas verticais arredondadas (raio r)."""
    if r <= 0.01:
        return cubo(x0, y0, z0, x1, y1, z1)
    cs = CrossSection.square([x1 - x0 - 2 * r, y1 - y0 - 2 * r]).translate([x0 + r, y0 + r]).offset(r, JoinType.Round, circular_segments=SEG)
    return Manifold.extrude(cs, z1 - z0).translate([0, 0, z0])


def caixa_ext(z0, z1, folga=0.0):
    """Contorno externo da caixa (com os cantos arredondados), encolhido de 'folga'."""
    return ret_arred(-W + folga, -W + folga, XI + W - folga, YI + W - folga, z0, z1, max(R_EXT - folga, 0.05))


def caixa_int(z0, z1, folga=0.0):
    """Contorno interno (face de dentro das paredes), encolhido de 'folga'."""
    return ret_arred(folga, folga, XI - folga, YI - folga, z0, z1, max(R_EXT - W - folga, 0.05))


def chanfro_contorno(m, z_mesa, c, para_cima=True):
    """Chanfro de c mm a 45° em todo o contorno externo (cantos arredondados incluídos), na face z_mesa.
    para_cima=True: a face fica embaixo (base, corpo); False: a face fica em cima (tampa)."""
    s = 1 if para_cima else -1
    fino = 0.01
    a = caixa_ext(min(z_mesa, z_mesa - s * fino), max(z_mesa, z_mesa - s * fino), c)
    b = caixa_ext(min(z_mesa + s * c, z_mesa + s * (c + fino)), max(z_mesa + s * c, z_mesa + s * (c + fino)))
    corte = Manifold.batch_hull([a, b])
    bb = m.bounding_box()
    resto = cubo(bb[0] - 1, bb[1] - 1, z_mesa + c, bb[3] + 1, bb[4] + 1, bb[5] + 1) if para_cima else \
        cubo(bb[0] - 1, bb[1] - 1, bb[2] - 1, bb[3] + 1, bb[4] + 1, z_mesa - c)
    return m ^ (corte + resto)


def presilha(x0, x1, y_face, sentido, z0, z_trava, lip=0.6, t=1.2, acima=1.6):
    """Presilha em balanço (plano xz): braço de espessura t que sobe de z0 até z_trava + acima, com dente de
    'lip' mm para o lado 'sentido' (+1 = +y). y_face = face onde o dente encosta (borda da placa presa).
    Dente com entrada a 45° por cima e face de retenção plana embaixo (balanço de lip <= 0,6 mm)."""
    ya = y_face - sentido * (F_ENC + t) if sentido > 0 else y_face - sentido * F_ENC
    yb = ya + t
    braco = cubo(x0, min(ya, yb), z0, x1, max(ya, yb), z_trava + acima)
    if sentido > 0:
        dente = prisma_yz([(yb, z_trava), (yb + lip, z_trava), (yb + lip, z_trava + 0.2), (yb, z_trava + acima)], x0, x1)
    else:
        dente = prisma_yz([(ya, z_trava), (ya - lip, z_trava), (ya - lip, z_trava + 0.2), (ya, z_trava + acima)], x0, x1)
    return braco + dente


# ======================= BASE =======================
def presilha_x(y0, y1, x_face, sentido, z0, z_trava, lip=0.6, t=1.2, acima=1.6):
    """Igual a presilha(), mas o braço corre em y e o lábio aponta em x (sentido +1 = +x)."""
    xa = x_face - sentido * (F_ENC + t) if sentido > 0 else x_face - sentido * F_ENC
    xb = xa + t
    braco = cubo(xa, y0, z0, xb, y1, z_trava + acima)
    if sentido > 0:
        dente = prisma_xz([(xb - 0.05, z_trava), (xb + lip, z_trava), (xb + lip, z_trava + 0.2), (xb - 0.05, z_trava + acima)], y0, y1)
    else:
        dente = prisma_xz([(xa - lip, z_trava), (xa + 0.05, z_trava), (xa + 0.05, z_trava + acima), (xa - lip, z_trava + 0.2)], y0, y1)
    return braco + dente


def presilha_base(xf, y0, y1, s):
    """Braço que sobe do fundo da base, atravessa a prateleira do corpo por um rasgo e engancha o lábio por cima dela.
    Braço de 1,2 em x com ~20 de altura (0,4% de deformação ao estalar), lábio de 1,0 para o lado s.
    Para soltar o corpo: tire a tampa e empurre o topo do braço para o lado da parede."""
    t, lip = 1.2, 1.0
    xa, xb = (xf, xf + t) if s > 0 else (xf - t, xf)
    braco = cubo(xa, y0, -0.5, xb, y1, ZS + 2.6)
    e = 0.05                                   # sobrepõe o lábio no braço para virar uma peça só
    if s > 0:
        dente = prisma_xz([(xb - e, ZS + 0.1), (xb + lip, ZS + 0.1), (xb + lip, ZS + 0.5), (xb - e, ZS + 1.5 + lip)], y0, y1)
    else:
        dente = prisma_xz([(xa + e, ZS + 0.1), (xa + e, ZS + 1.5 + lip), (xa - lip, ZS + 0.5), (xa - lip, ZS + 0.1)], y0, y1)
    return braco + dente


def base():
    """Bandeja do power bank. Imprime como está (fundo na mesa). Presa ao corpo por 4 presilhas (sem parafuso)."""
    m = caixa_ext(-FUNDO, Z_BASE) - caixa_int(0, Z_BASE + 1)
    # receptor Qi num rebaixo de 1,5 perto da ponta dos plugues (rabicho de 40 mm alcança o adaptador); 1,0 de PLA embaixo
    qx0, qy = PB_X0 + 2.0, YI / 2
    m = m - cubo(qx0, qy - QI[1] / 2, -QI[2], qx0 + QI[0], qy + QI[1] / 2, 0.1)
    m = m - cubo(15.0, PB_Y0 + PB_PORTAS[1] - 3.0, -0.8, qx0 + 0.01, PB_Y0 + PB_PORTAS[1] + 3.0, 0.1)   # canaleta do rabicho
    # nervuras-guia do power bank nas paredes longas: 0,5 de folga, topo em rampa de 45° (entrada); longe do botão
    for x in (PB_X0 + 55, PB_X0 + 95, PB_X0 + 135):
        for y_par, s in ((0.0, 1), (YI, -1)):
            e = PB_Y0 - 0.5
            pts = [(y_par, 0), (y_par + s * e, 0), (y_par + s * e, Z_BASE - 3 - e), (y_par, Z_BASE - 3)]
            m = m + prisma_yz(pts, x - 2, x + 2)
    # batentes nas pontas (0,5 de folga), fora da frente das portas
    for y0, y1 in ((PB_Y0, PB_Y0 + 6), (YI - PB_Y0 - 6, YI - PB_Y0)):
        m = m + prisma_xz([(PB_X0 - 1.7, 0), (PB_X0 - 0.5, 0), (PB_X0 - 0.5, 8), (PB_X0 - 1.7, 9.2)], y0, y1)
    xf = PB_X0 + PB[0] + 0.5
    m = m + prisma_xz([(xf, 0), (xf + 1.5, 0), (xf + 1.5, 9.2), (xf, 8)], 12, YI - 12)
    for xf_, y0, y1, s in PRES_BASE:
        m = m + presilha_base(xf_, y0, y1, s)
    # botão do power bank: abertura nas DUAS paredes longas (o lado depende de o visor ficar para cima ou para baixo)
    bx0, bx1 = PB_X0 + PB_BOTAO[0], PB_X0 + PB_BOTAO[1]
    for ya, yb in ((-W - 1, 1), (YI - 1, YI + W + 1)):
        m = m - prisma_xz([(bx0, 3.5), (bx1, 3.5), (bx1, 10.5), ((bx0 + bx1) / 2, 10.5 + (bx1 - bx0) / 2), (bx0, 10.5)], ya, yb)
    return chanfro_contorno(m, -FUNDO, CHF_BASE)


# ======================= CORPO =======================
def corpo(lamina=0.0):
    """Prateleira + paredes + todos os suportes. Imprime como está (prateleira na mesa).
    lamina = quanto a lâmina da chave está empurrada pelo gancho (0 = livre, como imprime; LAM_S = garra fechada)."""
    m = caixa_ext(Z_BASE, RIM) - caixa_int(ZS, RIM + 1)
    # furo do cabo USB (zona dos plugues): o plugue micro-USB passa por ele na montagem; chanfro na boca de cima
    x0, y0, x1, y1 = FURO_USB
    m = m - cubo(x0, y0, Z_BASE - 1, x1, y1, ZS + 1) - Manifold.batch_hull(
        [cubo(x0, y0, ZS - 0.01, x1, y1, ZS), cubo(x0 - 0.8, y0 - 0.8, ZS + 0.8, x1 + 0.8, y1 + 0.8, ZS + 0.81)])
    # rasgos das 4 presilhas da base (braço de 1,2 e espaço para o lábio passar)
    for xf_, ya, yb, s in PRES_BASE:
        xa, xb = (xf_ - 1.0, xf_ + 1.4) if s > 0 else (xf_ - 1.4, xf_ + 1.0)
        m = m - cubo(xa, ya - 0.3, Z_BASE - 1, xb, yb + 0.3, ZS + 1)
    m = m + expansor_suporte() + berco_servo() + chave_suporte() + semaforo_suporte() + orelhas_dobradica()
    m = m - furos_leds() - janelas_tampa() - lamina_rebaixo()
    if lamina is not None:
        m = m + lamina_chave(lamina)
    m = m - gota_y(XA, ZA, ORELHA1_Y[0] - 1, ORELHA1_Y[1] + 0.01, 3.4) - gota_y(XA, ZA, ORELHA2_Y[0] - 0.01, ORELHA2_Y[1] + 1, 2.9)
    return chanfro_contorno(m, Z_BASE, CHF)


def expansor_suporte():
    """Expansor: assentos nas bordas (as pontas de solda por baixo têm ~3), 2 ganchos fixos na frente, 2 presilhas
    flexíveis atrás e batentes nas pontas. Entra inclinado por baixo dos ganchos e estala atrás.
    Aceita placa de 50,0 a 51,0 de largura (sobra no mínimo 0,4 de lábio de cada lado) e de 64,5 a 66 de comprimento."""
    x0, y0 = EXP_X0, EXP_Y0
    zt = ZS + EXP_ASSENTO + 1.6 + 0.15
    y_gancho = y0 - F_ENC                       # face dos ganchos (frente)
    y_pres = y_gancho + 51.1                    # face das presilhas (atrás): cabe a placa mais larga (51,0)
    ps = []
    for xc in (x0 + 20.0, x0 + 50.0):
        ps.append(cubo(xc - 3, y_gancho - 1.6, ZS, xc + 3, y_gancho, zt + 1.6))                           # gancho fixo
        ps.append(prisma_yz([(y_gancho, zt), (y_gancho + 1.5, zt), (y_gancho + 1.5, zt + 0.3), (y_gancho, zt + 1.6)], xc - 3, xc + 3))
        ps.append(presilha(xc - 3, xc + 3, y_pres - F_ENC, -1, ZS, zt, lip=1.6, t=0.9))                    # presilha flexível
    for xa, xb in ((x0 + 16, x0 + 22), (x0 + 33, x0 + 39), (x0 + 55, x0 + 61)):                         # assentos nas bordas
        ps.append(cubo(xa, y_gancho + 0.4, ZS, xb, y_gancho + 2.6, ZS + EXP_ASSENTO))
        ps.append(cubo(xa, y_pres - 2.6, ZS, xb, y_pres - 0.4, ZS + EXP_ASSENTO))
    # batentes: na ponta dos conectores só nos cantos (o P4 passa 2,6 da borda); na outra ponta, na borda principal
    xb0 = x0 - 0.4
    for ya, yb in ((y_gancho, y_gancho + 5.0), (y_pres - 1.5, y_pres)):
        ps.append(cubo(xb0 - 2.0, ya, ZS, xb0, yb, ZS + EXP_ASSENTO + 3.0))
    xb1 = x0 + EXP_PRINC + 0.8
    for ya, yb in ((y_gancho, y_gancho + 8.0), (y_pres - 4.0, y_pres)):
        ps.append(cubo(xb1, ya, ZS, xb1 + 2.0, yb, ZS + EXP_ASSENTO + 3.0))
    return uniao(ps)


def berco_servo():
    """Berço do servo deitado: as orelhas descem por 2 ranhuras chanfradas com nervuras de pressão; o corpo apoia
    num calço inteiriço. Sem parafuso."""
    bx0, bx1 = XS - SV['eixo_ponta'], XS - SV['eixo_ponta'] + SV['c']
    cx = (bx0 + bx1) / 2
    ox0, ox1 = cx - SV['orelhas'] / 2, cx + SV['orelhas'] / 2
    yo0, yo1 = Y_ORELHA - SV['orelha_e'] - 0.2, Y_ORELHA + 0.2
    z_corpo0 = ZSV - SV['l'] / 2
    y_fundo = Y_ORELHA + SV['fundo_max']
    apoio = cubo(bx0 + 1, Y_ORELHA + 1.0, ZS, bx1 - 1, min(y_fundo, YI), z_corpo0 - 0.25)
    postes = []
    for a, b in ((ox0 - 2.0, bx0 - 0.3), (bx1 + 0.3, ox1 + 2.0)):
        p = cubo(a, yo0 - 1.8, ZS, b, yo1 + 1.8, ZSV + SV['l'] / 2 + 1.0)
        rasgo = cubo(a - 1, yo0, z_corpo0 - 0.3, b + 1, yo1, ZSV + 20)
        entrada = Manifold.batch_hull([cubo(a - 1, yo0, ZSV + SV['l'] / 2 + 0.0, b + 1, yo1, ZSV + SV['l'] / 2 + 0.01),
                                       cubo(a - 1, yo0 - 1.0, ZSV + SV['l'] / 2 + 1.0, b + 1, yo1 + 1.0, ZSV + SV['l'] / 2 + 1.01)])
        p = p - rasgo - entrada
        xm = (a + b) / 2
        for yr, s in ((yo0, 1), (yo1, -1)):                              # nervuras de pressão: 0,1 mm de interferência por lado
            p = p + cubo(xm - 0.4, min(yr, yr + s * 0.3), z_corpo0, xm + 0.4, max(yr, yr + s * 0.3), ZSV + SV['l'] / 2 - 1)
        postes.append(p)
    return apoio + uniao(postes)


def lamina_perfil(y0):
    """Perfil (y, z) da lâmina com o came: núcleo fino + chanfro de 45° por baixo + patamar reto + rampa de 45° em cima."""
    zp0, zp1 = LAM_PATAMAR
    yd = GY + GANCHO_HV - LAM_S                # face do patamar (livre), dentro do caminho do gancho
    c = y0 - yd
    zc0 = zp0 - c                              # começo do chanfro de baixo
    return [(y0, LAM_RAIZ - 0.3), (y0 + LAM_T, LAM_RAIZ - 0.3), (y0 + LAM_T, zp1 + c), (y0, zp1 + c), (yd, zp1), (yd, zp0), (y0, zc0)]


def lamina_deslocamento(z, desloc):
    """Deslocamento em y da lâmina na altura z quando o patamar está empurrado 'desloc' (viga em balanço, carga no patamar)."""
    a = (LAM_PATAMAR[0] + LAM_PATAMAR[1]) / 2 - LAM_RAIZ
    h = max(0.0, z - LAM_RAIZ)
    return desloc * (h * h * (3 * a - h) / (2 * a ** 3) if h <= a else 1 + 1.5 * (h - a) / a)


def lamina_chave(desloc=0.0):
    """Lâmina flexível (PLA) que transforma a descida do gancho em empurrão lateral na alavanca da chave."""
    m = prisma_yz(lamina_perfil(LAM_Y0), LAM_X[0], LAM_X[1])
    if desloc:
        m = m.refine(6).warp(lambda v: (v[0], v[1] + lamina_deslocamento(v[2], desloc), v[2]))
    return m


def lamina_rebaixo():
    """Rebaixo na prateleira em volta da raiz da lâmina (ela nasce 0,6 acima da face de baixo: fica 1,8 mais comprida)."""
    return cubo(LAM_X[0] - 0.6, LAM_Y0 - 0.6, LAM_RAIZ, LAM_X[1] + 0.6, LAM_Y0 + LAM_T + 0.6 + 1.5, ZS + 0.01)


def chave_suporte():
    """Pedestal da chave YL-99 deitada (comprimento em +y): apoio no meio da placa (longe das soldas das pontas),
    pino no furo M3 da placa e 2 presilhas nas bordas longas."""
    xp0, xp1 = CH_XC - CHAVE['pcb'][1] / 2, CH_XC + CHAVE['pcb'][1] / 2
    yp0, yp1 = CH_YP, CH_YP + CHAVE['pcb'][0]
    ped = cubo(xp0 + 1.0, yp0 + 3.0, ZS, xp1 - 1.0, yp1 - 4.0, CH_ZP)
    # pino no furo M3 (~3 da borda do VCC, que fica em +x, e ~10,5 da ponta da microchave): Ø2,6 com ponta cônica
    px, py = xp1 - 3.0, CH_YF + 10.5
    pino = cil(px, py, CH_ZP - 0.01, CH_ZP + 1.6, 2.6) + cone(px, py, CH_ZP + 1.6, CH_ZP + 2.6, 2.6, 1.6)
    zt = CH_ZP + 1.6 + 0.15
    pres = presilha_x(yp0 + 9.0, yp0 + 13.0, xp0, +1, ZS, zt, lip=0.6) + presilha_x(yp0 + 9.0, yp0 + 13.0, xp1, -1, ZS, zt, lip=0.6)
    return ped + pino + pres


def semaforo_x():
    """Ponta livre da faixa e centros dos LEDs (em x)."""
    xf = SEM_X0 + SEMAF['cabeca'][0] + SEMAF['pescoco'][0] + SEMAF['faixa'][0]
    return xf, [xf - SEMAF['led1'] - k * SEMAF['passo'] for k in range(3)]


def semaforo_suporte():
    """Semáforo em pé contra a parede da frente: calhas na borda de baixo da faixa dos LEDs, presilhas na borda de cima
    e batente na ponta livre. Os LEDs ficam nos furos da parede; LED mais alto (12,4) passa 1 mm para fora."""
    xf, leds = semaforo_x()
    z0 = SEM_Z - SEMAF['faixa'][1] / 2
    z1 = SEM_Z + SEMAF['faixa'][1] / 2
    ya, yb = SEM_YF, SEM_YF + SEMAF['pcb']
    x_faixa0 = xf - SEMAF['faixa'][0]
    livres = [(leds[0] + 4.5, xf - 0.5), (leds[1] + 4.5, leds[0] - 4.5), (leds[2] + 4.5, leds[1] - 4.5), (x_faixa0 + 0.3, leds[2] - 4.5)]
    ps = []
    for xa, xb in livres:
        ps.append(cubo(xa, ya - 1.0, ZS, xb, yb + 1.0, z0))                       # apoio da borda de baixo
        ps.append(cubo(xa, ya - 1.0, z0 - 0.01, xb, ya - 0.2, z0 + 1.8))          # lábio da frente da calha
        ps.append(cubo(xa, yb + 0.2, z0 - 0.01, xb, yb + 1.0, z0 + 1.8))          # lábio de trás da calha
    for xa, xb in livres[1:3]:
        # braço 0,7 atrás da placa (livra resistores SMD na face de trás) e lábio de 1,5 sobre a borda de cima
        ps.append(presilha(xa, xb, yb + 0.7, -1, ZS, z1 + 0.15, lip=1.5, t=1.6))
    ps.append(cubo(xf + 0.4, ya - 1.0, ZS, xf + 2.0, yb + 1.0, z1 - 2.0))           # batente da ponta livre
    return uniao(ps)


def furos_leds():
    xf, leds = semaforo_x()
    return uniao([gota_y(x, SEM_Z, -W - 1, 1, 10.0) for x in leds])


def orelhas_dobradica():
    """Orelhas da dobradiça saindo da parede do fundo (x = XI). Perfil em gota (lados a 65°): sem suporte."""
    os_ = []
    for y0, y1 in (ORELHA1_Y, ORELHA2_Y):
        disco = cil_y(XA, ZA, y0, y1, 12.0)
        alma = cubo(XA - 2.0, y0, RIM - 0.01, XA + W, y1, RIM)
        apoio = cubo(XA - 2.0, y0, RIM - 6, XA + W, y1, RIM)
        os_.append(Manifold.batch_hull([disco, alma]) + apoio)
    return uniao(os_)


JANELAS_X = (40.0, 110.0)


def janelas_tampa():
    js = []
    for xc in JANELAS_X:
        for y0, y1 in ((-W - 1, 0.01), (YI - 0.01, YI + W + 1)):
            js.append(cubo(xc - 5.2, y0, RIM - 9.3, xc + 5.2, y1, RIM - 5.6))
    return uniao(js)


# ======================= TAMPA =======================
def garra_local():
    """Garra em coordenadas locais: u ao longo da garra (a partir do eixo), v em y (0 = GY), w para cima (0 = fundo)."""
    c = GANCHO_U + 6
    m = cubo(7, -13, 0, c, 13, 9)
    # junta: cilindro do eixo com flancos a 45° até o topo (na impressão a garra fica de cabeça para baixo)
    junta = Manifold.batch_hull([Manifold.cylinder(28.4, 4.5, 4.5, SEG).rotate([-90, 0, 0]).translate([0, -14.2, EIXO_DZ]),
                                 cubo(-1.3, -14.2, 8.99, 1.3, 14.2, 9)])
    m = m + cubo(0, -14.2, 0, 7, 14.2, 9) + junta
    m = m - cubo(-20, -20, -30, c + 5, 20, 0)
    for u in DENTES_U:
        d = cubo(u - DENTE_U / 2, -DENTE_V / 2, DENTE_FUNDO, u + DENTE_U / 2, DENTE_V / 2, 0.01)
        d = d + Manifold.cylinder(DENTE_V, DENTE_U / 2, DENTE_U / 2, SEG).rotate([-90, 0, 0]).translate([u, -DENTE_V / 2, DENTE_FUNDO])
        m = m + d
    gz = Z_GANCHO_BAIXO - GZ0
    m = m + cubo(GANCHO_U - GANCHO_HU, -GANCHO_HV, gz, GANCHO_U + GANCHO_HU, GANCHO_HV, 0.5)
    return m


def garra_furos_local():
    """Entalhe (paredes laterais com chanfro de entrada) e furo do eixo, em coordenadas locais."""
    e0, e1 = Z_ENTALHE[0] - GZ0, Z_ENTALHE[1] - GZ0
    u0 = GANCHO_U - GANCHO_HU                       # face voltada para o eixo (= +x global)
    ent = cubo(u0 - 1, -ENT_HV, e0, u0 + ENT_FUNDO, ENT_HV, e1)
    boca = Manifold.batch_hull([cubo(u0 - 0.01, -ENT_HV - 0.7, e0, u0, ENT_HV + 0.7, e1),
                                cubo(u0 + 0.7, -ENT_HV, e0, u0 + 0.71, ENT_HV, e1)])
    eixo = Manifold.cylinder(40, 1.75, 1.75, SEG).rotate([-90, 0, 0]).translate([0, -20, EIXO_DZ])
    gota = Manifold.cube([1.75 * np.sqrt(2)] * 2 + [40]).translate([-1.75 * np.sqrt(2) / 2] * 2 + [0]).rotate([0, 0, 45]).rotate([-90, 0, 0]).translate([0, -20, EIXO_DZ])
    gota = gota ^ cubo(-2, -21, EIXO_DZ - 3, 2, 21, EIXO_DZ)      # garra imprime de cabeça para baixo: ponta para -w
    return ent + boca + eixo + gota


def para_global(m):
    return m.mirror([1, 0, 0]).translate([XA, GY, GZ0])


def garra_global_sem_giro():
    return garra(0.0)


def garra(ang=0.0):
    g = para_global(garra_local() - garra_furos_local())
    if ang:
        g = g.translate([-XA, 0, -ZA]).rotate([0, ang, 0]).translate([XA, 0, ZA])
    return g


def varredura_furos(ang_max=60.0, passo=3.0):
    """Volume varrido pelos dentes e pelo gancho (com a folga do pano) de 0 a ang_max graus."""
    corpos = []
    for u in DENTES_U:
        corpos.append(cubo(u - DENTE_U / 2 - FOLGA_PANO, -DENTE_V / 2 - 1.5, HB - 1.0 - GZ0, u + DENTE_U / 2 + FOLGA_PANO, DENTE_V / 2 + 1.5, 0.5))   # furo passante
    gz = Z_GANCHO_BAIXO - GZ0
    corpos.append(cubo(GANCHO_U - GANCHO_HU - 0.6, -GANCHO_HV - 0.6, gz - 0.3, GANCHO_U + GANCHO_HU + 0.6, GANCHO_HV + 0.6, 0.5))
    res = []
    angs = np.arange(0.0, ang_max + passo / 2, passo)
    for c in corpos:
        g = para_global(c)
        poses = [g.translate([-XA, 0, -ZA]).rotate([0, a, 0]).translate([XA, 0, ZA]) for a in angs]
        res += [Manifold.batch_hull([poses[i], poses[i + 1]]) for i in range(len(poses) - 1)]
    return uniao(res)


def tampa():
    """Tampa. Imprime de cabeça para baixo (topo na mesa): o bloco, o trilho e as presilhas ficam para cima."""
    m = caixa_ext(RIM, TT)
    # aba de posicionamento por dentro das paredes, com chanfro de entrada
    ab = caixa_int(RIM - 3, RIM, F_ENC) - caixa_int(RIM - 4, RIM + 1, F_ENC + 1.2)
    # chanfro de entrada de 0,8 mm na borda de fora da aba
    ab = ab ^ (Manifold.batch_hull([caixa_int(RIM - 3.01, RIM - 3, F_ENC + 0.8), caixa_int(RIM - 2.2, RIM - 2.19, F_ENC)])
               + cubo(-1, -1, RIM - 2.2, XI + 1, YI + 1, RIM + 0.01))
    ab = ab.translate([0, 0, 0.01])
    for xc in JANELAS_X:
        ab = ab - cubo(xc - 6.5, -1, RIM - 5, xc + 6.5, YI + 1, RIM + 1)
    ab = ab - cubo(XA - 8, -1, RIM - 5, XI + 1, YI + 1, RIM + 1)                 # livra as orelhas da dobradiça
    m = m + ab
    # bloco dos dentes (9 mm, como as 3 chapas da v3) e trilho da lingueta
    vf = varredura_furos()
    bb = vf.bounding_box()
    blo = cubo(bb[0] - 2.5, GY - 16.5, HB, min(bb[3] + 2.5, XA - 7.0), GY + 16.5, RIM)
    m = m + blo + trilho_lingueta()
    for xc in JANELAS_X:
        m = m + presilha_tampa(xc, 0.0, -1) + presilha_tampa(xc, YI, +1)
    m = m - vf
    # entalhes para as orelhas da dobradiça
    for y0, y1 in (ORELHA1_Y, ORELHA2_Y):
        m = m - cubo(XA - 6.5, y0 - 0.4, RIM - 1, XI + W + 1, y1 + 0.4, TT + 1)
    m = m - marcas_tampa()
    # LEDs não passam pela tampa (ficam na parede da frente). Chanfro na borda do topo (lado da mesa).
    return chanfro_contorno(m, TT, CHF_TAMPA, para_cima=False)


X_LIMITE_PANO = X_FACE_GANCHO + 2.5   # entre o furo do gancho (até a face + 0,6) e o furo do último dente (face + 4,25)
QR = (14.0, 22.5, 31.0)    # canto x, canto y e lado do rebaixo do adesivo do QR


def marcas_tampa():
    """Rebaixos de 0,4 mm no topo da tampa (lado da mesa na impressão, não pedem suporte):
    - linha-limite do tecido fora da faixa da garra, com seta para o lado da dobradiça: o tecido não pode cobrir o
      furo do gancho, senão o gancho não desce, a chave não aperta e a etiqueta não trava;
    - 4 cantos em L marcando onde colar o adesivo de 31 x 31 do QR de pagamento (um rebaixo inteiro viraria uma
      ponte de 31 mm na 3ª camada, porque o topo da tampa fica na mesa)."""
    z0, z1 = TT - 0.4, TT + 1
    ms = []
    for y0, y1 in ((GY + 15.5, YI + 1.5),):
        ms.append(cubo(X_LIMITE_PANO - 0.4, y0, z0, X_LIMITE_PANO + 0.4, y1, z1))
        yc = (y0 + y1) / 2 if y1 - y0 < 10 else y0 + 4
        ms.append(Manifold.extrude(CrossSection([[(X_LIMITE_PANO + 1.5, yc - 2.5), (X_LIMITE_PANO + 5.0, yc), (X_LIMITE_PANO + 1.5, yc + 2.5)]]), z1 - z0).translate([0, 0, z0]))
    qx, qy, ql = QR
    for cx, sx in ((qx, 1), (qx + ql, -1)):
        for cy, sy in ((qy, 1), (qy + ql, -1)):
            ms.append(cubo(min(cx, cx + sx * 5), min(cy, cy + sy * 0.8), z0, max(cx, cx + sx * 5), max(cy, cy + sy * 0.8), z1))
            ms.append(cubo(min(cx, cx + sx * 0.8), min(cy, cy + sy * 5), z0, max(cx, cx + sx * 0.8), max(cy, cy + sy * 5), z1))
    return uniao(ms)


def presilha_tampa(xc, y_parede, sentido):
    """Presilha que desce da tampa por dentro da parede; o dente entra na janela da parede do corpo."""
    t, lip, L = 1.0, 0.5, 9.0      # era 1,2 e 0,8: ~4% de deformação ao estalar, acima do que o PLA impresso aguenta; agora ~2%
    if sentido < 0:          # parede da frente (y = 0): o dente aponta para -y
        ya, yb = y_parede + F_ENC, y_parede + F_ENC + t
        braco = cubo(xc - 4.5, ya, RIM - L, xc + 4.5, yb, RIM + 0.01)
        dente = prisma_yz([(ya, RIM - 7.2), (ya, RIM - 9.0 + 0.01), (ya - 0.01, RIM - 9.0), (ya - lip - F_ENC, RIM - 7.2), (ya - lip - F_ENC, RIM - 5.8), (ya, RIM - 5.8)], xc - 4.5, xc + 4.5)
    else:
        yb, ya = y_parede - F_ENC, y_parede - F_ENC - t
        braco = cubo(xc - 4.5, ya, RIM - L, xc + 4.5, yb, RIM + 0.01)
        dente = prisma_yz([(yb, RIM - 7.2), (yb, RIM - 9.0 + 0.01), (yb + 0.01, RIM - 9.0), (yb + lip + F_ENC, RIM - 7.2), (yb + lip + F_ENC, RIM - 5.8), (yb, RIM - 5.8)], xc - 4.5, xc + 4.5)
    return braco + dente


TRILHO_X = (X_FACE_GANCHO + 1.5, LING_X1 + CURSO + 0.5 + 1.6)
JANELA_X = (XS - R_BIELA - 2.5, XS + R_BIELA + 2.5)


def trilho_lingueta():
    """Trilho em C embaixo do bloco: 2 trilhos com abas para dentro (seguram a lingueta com a tampa virada),
    batente no fim e janela para o braço e o pino do servo."""
    x0, x1 = TRILHO_X
    zb = Z_LING[0] - 0.2 - 0.6
    t = 1.6
    ya0, ya1 = GY - LING_HV - 0.2 - t, GY - LING_HV - 0.2
    yb0, yb1 = GY + LING_HV + 0.2, GY + LING_HV + 0.2 + t
    m = cubo(x0, ya0, zb, x1, ya1, HB + 0.01) + cubo(x0, yb0, zb, x1, yb1, HB + 0.01)
    # abas de 1,0 mm para dentro (na impressão, de cabeça para baixo, são um balanço curto de 1,0 mm)
    m = m + cubo(x0, ya1 - 0.3, zb, x1, ya1 + 1.0, zb + 0.6) + cubo(x0, yb0 - 1.0, zb, x1, yb0 + 0.3, zb + 0.6)
    m = m + cubo(x1 - 1.6, ya0, Z_LING[0] + 1.0, x1, yb1, HB + 0.01)                # batente
    m = m - cubo(JANELA_X[0], ya0 - 1, zb - 1, JANELA_X[1], yb1 + 1, HB - 0.01)
    return m


# ======================= LINGUETA, BRAÇO, GARRA =======================
def lingueta(off=0.0):
    """Lingueta inteiriça (perfil no plano xz). Imprime deitada de lado. off = recuo em +x."""
    z0, z1 = Z_LING
    zp0, zp1 = Z_PONTA
    pts = [(X_PONTA + 0.6, zp0), (X_CORPO_LING, zp0), (X_CORPO_LING, z0 + 0.8), (X_CORPO_LING + 0.8, z0),
           (X_PINO_T - 1.7 - 0.8, z0), (X_PINO_T - 1.7, z0 + 0.8),
           (X_PINO_T - 1.7, Z_GARFO), (X_PINO_T + 1.7, Z_GARFO), (X_PINO_T + 1.7, z0 + 0.8),
           (X_PINO_T + 1.7 + 0.8, z0), (LING_X1, z0), (LING_X1, z1), (X_PONTA, z1), (X_PONTA, zp0 + 0.6)]
    return prisma_xz(pts, GY - LING_HV, GY + LING_HV).translate([off, 0, 0])


def braco(ang=-ANG):
    """Braço da biela com o pino, uma peça só. Encaixa no braço plástico do servo (cortado a 7 mm) e prende com o
    parafuso pequeno do servo. Imprime deitado, com o pino para cima."""
    y0, y1 = Y_BRACO0, Y_BRACO0 + BRACO_E
    b = Manifold.batch_hull([cil_y(0, 0, y0, y1, 10.0), cil_y(0, R_BIELA, y0, y1, 7.0)])   # 7,0 (era 6,0): as paredes do canal do braco plastico tinham 0,35 a 0,5 mm (menos que 1 linha do bico 0,4); agora ~1,0 mm, e o braco ainda passa 0,5 mm da tampa
    canal = Manifold.batch_hull([cil_y(0, 0, y1 - CANAL_E, y1 + 1, 7.4), cil_y(0, 7.0, y1 - CANAL_E, y1 + 1, 4.4)])
    b = b - canal - cil_y(0, 0, y0 - 1, y1 + 1, 2.2) - cil_y(0, 0, y0 - 1, y0 + 1.2, 4.6)
    pino = cil_y(0, R_BIELA, y0 - PINO_L, y0 + 0.01, 3.0)
    raiz = Manifold.batch_hull([cil_y(0, R_BIELA, y0 - 0.35, y0 + 0.01, 3.0), cil_y(0, R_BIELA, y0 - 0.01, y0, 3.7)])
    return (b + pino + raiz).rotate([0, ang, 0]).translate([XS, 0, ZSV])


# ======================= modelos das peças compradas (para conferir colisões) =======================
def servo_modelo(caso='alto'):
    """caso 'alto': braço plástico 16,7 acima da orelha (fundo a 18,3); 'baixo': 14,0 (fundo a 21)."""
    h = SV['braco_max'] if caso == 'alto' else SV['braco_min']
    fundo = SV['fundo_min'] if caso == 'alto' else SV['fundo_max']
    bx0 = XS - SV['eixo_ponta']
    cx = bx0 + SV['c'] / 2
    yo = Y_ORELHA
    corpo_ = cubo(bx0, yo - (SV['topo_corpo'] - fundo), ZSV - SV['l'] / 2, bx0 + SV['c'], yo + fundo, ZSV + SV['l'] / 2)
    orelhas = cubo(cx - SV['orelhas'] / 2, yo - SV['orelha_e'], ZSV - SV['l'] / 2, cx + SV['orelhas'] / 2, yo, ZSV + SV['l'] / 2)
    y_topo = yo - (SV['topo_corpo'] - fundo)
    y_chifre = yo - h
    torre = cil_y(XS, ZSV, y_chifre + CANAL_E + 0.8, y_topo + 0.01, 11.8)
    return corpo_ + orelhas + torre


def chifre(ang=-ANG, caso='alto'):
    h = SV['braco_max'] if caso == 'alto' else SV['braco_min']
    yc = Y_ORELHA - h
    c = Manifold.batch_hull([cil_y(0, 0, yc, yc + CANAL_E, 7.0), cil_y(0, 7.0, yc, yc + CANAL_E, 4.2)])
    return c.rotate([0, ang, 0]).translate([XS, 0, ZSV])


def eixo_garra():
    """V4-7: eixo da garra em PLA, na posição montada. Cabeça do lado da orelha 1; gira folgado na garra (furo 3,5) e entra
    apertado na orelha 2 (furo 2,9). Lado chato de 0,25 para assentar na mesa (imprime deitado: fibras ao longo do eixo)."""
    y0, y1 = ORELHA1_Y[0], ORELHA2_Y[1] + 0.5
    haste = cil_y(XA, ZA, y0 - 0.01, y1 - 0.6, EIXO_D) + Manifold.cylinder(0.6, EIXO_D / 2, EIXO_D / 2 - 0.4, SEG).rotate([-90, 0, 0]).translate([XA, y1 - 0.6, ZA])
    cabeca = cil_y(XA, ZA, y0 - 2.0, y0, 6.0)
    chato = cubo(XA - 4, y0 - 3, ZA - 5, XA + 4, y1 + 1, ZA - EIXO_D / 2 + 0.25)
    return (haste + cabeca) - chato


EIXO_D = 3.1


def comprados():
    """Envelopes dos comprados na posição montada, para conferir colisão com as peças impressas."""
    zpe = ZS + EXP_ASSENTO + 1.6                                   # face de cima da placa expansora
    x0, y0 = EXP_X0, EXP_Y0
    yc = y0 + EXP[1] / 2
    aba = cubo(x0 + EXP_PRINC, yc + EXP_ABA[1] - EXP_ABA[0] / 2, zpe - 1.6, x0 + EXP[0], yc + EXP_ABA[1] + EXP_ABA[0] / 2, zpe)
    expansor = (cubo(x0, y0, zpe - 1.6, x0 + EXP_PRINC, y0 + EXP[1], zpe) + aba
                + cubo(x0 + 3, y0 + 3.2, zpe - 1.6 - 2.8, x0 + EXP_PRINC - 3, y0 + EXP[1] - 3.2, zpe - 1.6)     # pontas de solda
                + cubo(x0 + 1, y0 + 2.6, zpe, x0 + EXP_PRINC - 1, y0 + EXP[1] - 2.6, ZS + EXP_ALT)          # componentes e housings
                + cubo(x0 + 15.5, yc - 14.2, zpe + 11.0, x0 + 67.0, yc + 14.2, zpe + 16.0)                  # ESP32 (antena passa da aba)
                + cubo(x0 - 2.6, y0 + EXP_CONECT['p4'] - 4.5, zpe, x0 + 11.7, y0 + EXP_CONECT['p4'] + 4.5, zpe + 11.0)
                + cubo(x0 - 1.0, y0 + EXP_CONECT['micro'] - 3.8, zpe, x0 + 5.0, y0 + EXP_CONECT['micro'] + 3.8, zpe + 3.0)
                + cubo(x0 - 1.0, y0 + EXP_CONECT['usbc'] - 4.5, zpe, x0 + 7.0, y0 + EXP_CONECT['usbc'] + 4.5, zpe + 3.2))
    xf, leds = semaforo_x()
    xc0 = xf - SEMAF['faixa'][0]
    xn = xc0 - SEMAF['pescoco'][0]
    yf = SEM_YF
    semaf = (cubo(xc0, yf, SEM_Z - SEMAF['faixa'][1] / 2, xf, yf + 1.6, SEM_Z + SEMAF['faixa'][1] / 2)
             + cubo(xn, yf, SEM_Z - SEMAF['pescoco'][1] / 2, xc0, yf + 1.6, SEM_Z + SEMAF['pescoco'][1] / 2)
             + cubo(SEM_X0, yf, SEM_Z - 14.55, xn, yf + 1.6, SEM_Z + 14.55)                     # cabeça: centrada ou não
             + uniao([cil_y(x, SEM_Z, yf - SEMAF['led_alt'][1], yf, 8.0) for x in leds])
             + cubo(SEM_X0 - 6.9 - 8.0, yf - 0.5, SEM_Z - 6.0, SEM_X0, yf + 2.1, SEM_Z + 6.0))      # pinos 90° + housings
    xp0, xp1 = CH_XC - CHAVE['pcb'][1] / 2, CH_XC + CHAVE['pcb'][1] / 2
    yp1 = CH_YP + CHAVE['pcb'][0]
    w = CHAVE['chave'][0] / 2
    chave = (cubo(xp0, CH_YP, CH_ZP, xp1, yp1, CH_ZP + 1.6)
             + cubo(CH_XC - w, CH_YF, CH_ZP - CHAVE['desce'], CH_XC + w, CH_YP, CH_ZP + CHAVE['chave'][2] - CHAVE['desce'])
             + Manifold.batch_hull([cubo(CH_XC - w, CH_YF - 0.3, CH_ZM - 2, CH_XC - w + 0.3, CH_YF, CH_ZM + 2),       # alavanca solta
                                    cubo(CH_XC + w + 1.3 - 0.3, CH_YF - CHAVE['livre'], CH_ZM - 2, CH_XC + w + 1.3, CH_YF - CHAVE['livre'] + 0.3, CH_ZM + 2)])
             + cubo(CH_XC - 3.8, yp1, CH_ZP + 0.3, CH_XC + 3.8, yp1 + CHAVE['pinos'] + CHAVE['housing'], CH_ZP + 2.9))
    ya_pb = PB_Y0 + PB_PORTAS[2]
    yc_pb = PB_Y0 + PB_PORTAS[1]
    zm = zpe + 1.5
    d = {
        'power bank': cubo(PB_X0, PB_Y0, 0, PB_X0 + PB[0], PB_Y0 + PB[1], PB[2]),
        'receptor Qi': cubo(PB_X0 + 2.5, YI / 2 - 22.5, -1.5, PB_X0 + 77.5, YI / 2 + 22.5, -0.4),
        'expansor + ESP32 + jumpers': expansor,
        'semáforo': semaf,
        'chave': chave,
        'plugue USB-A reto (power bank)': ret_arred(PB_X0 - PLUG_A[0], ya_pb - PLUG_A[1] / 2, PB_X0 - 0.2, ya_pb + PLUG_A[1] / 2,
                                                    7.5 - PLUG_A[2] / 2, 7.5 + PLUG_A[2] / 2, 2.0),
        'adaptador + plugue do Qi (USB-C do power bank)': ret_arred(PB_X0 - ADAPT_C[0] - 12.0, yc_pb - ADAPT_C[1] / 2, PB_X0 - 0.2,
                                                                    yc_pb + ADAPT_C[1] / 2, 7.5 - ADAPT_C[2] / 2, 7.5 + ADAPT_C[2] / 2, 1.5),
        'plugue micro-USB reto (expansor)': ret_arred(x0 - 1.0 - PLUG_M[0], y0 + EXP_CONECT['micro'] - PLUG_M[1] / 2, x0 - 1.2,
                                                      y0 + EXP_CONECT['micro'] + PLUG_M[1] / 2, zm - PLUG_M[2] / 2, zm + PLUG_M[2] / 2, 1.5),
        'servo': servo_modelo('alto') + servo_modelo('baixo'),
    }
    return d


# ======================= saída =======================
AQUI = os.path.dirname(os.path.abspath(__file__))


def malha(m):
    k = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts), process=True)
    partes = t.split(only_watertight=False)
    if len(partes) > 1:      # tira lascas de volume zero que o booleano deixa (o corpo tinha 11): o STL fica uma peca so e fechada
        boas = [p for p in partes if abs(p.volume) > 1e-3]
        if len(boas) < len(partes):
            limpa = trimesh.util.concatenate(boas)
            if limpa.is_watertight:
                return limpa
    # a malha do manifold3d já sai fechada e sem vértices repetidos; o processamento do trimesh funde vértices
    # muito próximos e pode abrir a malha, por isso fica desligado
    return trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts), process=False)


# orientação de impressão de cada peça (rotação em graus aplicada antes de pôr na mesa)
PECAS = {
    'V4-1_base': (lambda: base(), [0, 0, 0]),
    'V4-2_corpo': (lambda: corpo(), [0, 0, 0]),
    'V4-3_tampa': (lambda: tampa(), [180, 0, 0]),
    'V4-4_garra': (lambda: garra(), [180, 0, 0]),
    'V4-5_lingueta': (lambda: lingueta(), [90, 0, 0]),
    'V4-6_braco': (lambda: braco(0.0), [-90, 0, 0]),
    'V4-7_eixo': (lambda: eixo_garra(), [0, 0, 90]),
}


def para_mesa(m, rot):
    m = m.rotate(rot)
    b = m.bounding_box()
    return m.translate([-b[0], -b[1], -b[2]])


def gerar(destino=None):
    import caminhos
    res = {}
    for nome, (f, rot) in PECAS.items():
        m = para_mesa(f(), rot)
        t = malha(m)
        caminho = caminhos.stl_v4(nome) if destino is None else os.path.join(destino, nome + '.stl')
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        t.export(caminho)
        res[nome] = t
        print(f'  {nome:16s} {t.extents[0]:6.1f} x {t.extents[1]:5.1f} x {t.extents[2]:5.1f} mm  '
              f'{t.volume / 1000:6.1f} cm³  {"ok" if t.is_watertight else "MALHA ABERTA"}')
    return res


MESAS = [
    ('MESA_1_base', [('V4-1_base', 0, 0)], 'Base. Altura de camada 0,2; 3 paredes; preenchimento 15%; SEM suporte; sem brim (a borda já tem chanfro).'),
    ('MESA_2_corpo', [('V4-2_corpo', 0, 0)], 'Corpo. Altura de camada 0,2; 3 paredes; preenchimento 15%; SEM suporte. As orelhas da dobradiça ficam para cima.'),
    ('MESA_3_tampa', [('V4-3_tampa', 0, 0), ('V4-7_eixo', 0, 84)],
     'Tampa, de cabeça para baixo (topo liso na mesa), e o eixo da garra deitado ao lado. Altura de camada 0,2; 3 paredes; '
     'preenchimento 20% (o eixo sai maciço: 3 paredes já enchem o Ø3,1); SEM suporte.'),
    ('MESA_4_garra_lingueta_braco', [('V4-4_garra', 0, 0), ('V4-5_lingueta', 90, 0), ('V4-5_lingueta', 90, 10), ('V4-6_braco', 125, 0), ('V4-6_braco', 125, 18)],
     'Garra (dentes para cima), 2 linguetas deitadas e 2 braços com o pino para cima (1 de reserva de cada). Altura de camada 0,16; '
     '4 paredes; preenchimento 40%; SEM suporte. Imprimir devagar (40 mm/s) por causa do pino do braço. '
     'Expansão horizontal da camada inicial -0,15 mm: sem isso o pé de elefante estreita a boca do canal do braço (o braço '
     'plástico do servo não entra) e engrossa a lingueta, que corre no trilho com 0,2 mm de folga.'),
]


def gerar_mesas():
    import caminhos
    os.makedirs(caminhos.MESAS_V4, exist_ok=True)
    texto = ['Configuração do Cura para as mesas da v4 (Ender-3 Pro, PLA, bico 0,4)', '',
             'Comum a todas: bico 205 °C, mesa 60 °C, ventoinha 100% a partir da camada 3, suporte DESLIGADO,',
             'aderência "Nenhuma" ou "Saia" (as bordas na mesa têm chanfro de 0,5 mm contra o pé de elefante).', '']
    for nome, itens, cfg in MESAS:
        ms = []
        for peca, dx, dy in itens:
            f, rot = PECAS[peca]
            ms.append(para_mesa(f(), rot).translate([dx, dy, 0]))
        m = uniao(ms) if len(ms) > 1 else ms[0]
        b = m.bounding_box()
        m = m.translate([(220 - (b[3] - b[0])) / 2 - b[0], (220 - (b[4] - b[1])) / 2 - b[1], 0])
        assert len(m.decompose()) == len(itens), nome + ': peças encostando na mesa'
        t = malha(m)
        assert t.extents[0] <= 215 and t.extents[1] <= 215, nome + ' não cabe na mesa'
        t.export(os.path.join(caminhos.MESAS_V4, nome + '.stl'))
        texto.append(f'{nome}.stl  ({t.extents[0]:.0f} x {t.extents[1]:.0f} x {t.extents[2]:.0f} mm, {t.volume / 1000:.0f} cm³ de peça)')
        texto.append('  ' + cfg)
        texto.append('')
        print(f'  {nome:30s} {t.extents[0]:6.1f} x {t.extents[1]:5.1f} x {t.extents[2]:5.1f} mm')
    with open(os.path.join(caminhos.MESAS_V4, 'CONFIG_CURA.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(texto))


if __name__ == '__main__':
    print(f'Caixa: {XI + 2 * W:.1f} x {YI + 2 * W:.1f} x {TT + FUNDO:.1f} mm (até o topo da tampa); '
          f'com a garra: {GZ0 + 9 + FUNDO:.1f} mm')
    print(f'Curso da lingueta: {CURSO:.2f} mm; pino do braço: {PINO_L:.1f} mm')
    gerar()
    gerar_mesas()
