"""Montagem de conjunto da v4 com os comprados modelados de forma realista, a fiação e os fixadores.

Gera:
- 2-fabricacao/montagem/TagAndGo_v4_montagem.step  (montagem de conjunto para o Fusion: árvore, nomes e cores)
- 2-fabricacao/montagem/INTERFERENCIAS_v4.md        (conferência dos comprados e da fiação contra as peças impressas)

As medidas dos comprados vêm de 0-gestao/medidas-reais.md. O que é estimativa ([E]) está marcado no código:
posição dos conectores do expansor, passo dos LEDs, alavanca da chave e saída do cabo do servo.

Rodar: python montagem_v4.py   (precisa de manifold3d, numpy e cadquery-ocp para o STEP)
"""
import os
import numpy as np
from manifold3d import Manifold
import tagandgo_v4 as V
from tagandgo_v4 import cubo, cil, cil_y, uniao, ret_arred

SEG_P = 20                         # segmentos dos cilindros pequenos

# ======================= cores =======================
C = dict(pla_base='#94a3b8', pla_corpo='#e5e7eb', pla_tampa='#cbd5e1', pla_garra='#f97316', pla_ling='#16a34a', pla_braco='#2563eb',
         pcb_azul='#1e3a8a', pcb_verde='#166534', pcb_preto='#111827', plastico_preto='#1f2937', metal='#c0c4cc', ouro='#d4a017',
         modulo='#9ca3af', servo='#1d4ed8', pb='#0f172a', qi='#7c2d12', cobre='#b45309', cap='#1e40af',
         led_r='#ef4444', led_y='#facc15', led_g='#22c55e', branco='#f8fafc',
         fio_marrom='#78350f', fio_vermelho='#dc2626', fio_laranja='#f97316', fio_amarelo='#eab308', fio_preto='#0a0a0a',
         fio_verde='#16a34a', fio_azul='#2563eb', cabo='#18181b')


def cil_x(y, z, x0, x1, d, seg=SEG_P):
    return Manifold.cylinder(x1 - x0, d / 2, d / 2, seg).rotate([0, 90, 0]).translate([x0, y, z])


def esfera(p, d, seg=10):
    return Manifold.sphere(d / 2, seg).translate(list(p))


def fio(pts, d=1.5):
    """Fio flexível: cápsulas ligando os pontos (cantos arredondados naturalmente)."""
    segs = [Manifold.batch_hull([esfera(a, d), esfera(b, d)]) for a, b in zip(pts[:-1], pts[1:])]
    return uniao(segs)


# ======================= peças compradas realistas =======================
# Cada item: lista de (sub-nome, sólido, cor). Tudo já na posição montada, com a garra fechada e travada.
# Medidas: 0-gestao/medidas-reais.md e 2-fabricacao/REVISAO_MEDIDAS_v4.md. [E] = estimativa por foto.

ORDEM_GPIO = ['VIN', 'GND', 13, 12, 14, 27, 26, 25, 33, 32, 35, 34, 'VN', 'VP', 'EN']   # fileira de trás, a partir da ponta dos conectores


def expansor_e_esp32():
    x0, y0 = V.EXP_X0, V.EXP_Y0
    y1 = y0 + V.EXP[1]
    z0 = V.ZS + V.EXP_ASSENTO
    z1 = z0 + 1.6
    yc = y0 + V.EXP[1] / 2
    ya = yc + V.EXP_ABA[1]
    placa = cubo(x0, y0, z0, x0 + V.EXP_PRINC, y1, z1) + cubo(x0 + V.EXP_PRINC - 0.01, ya - V.EXP_ABA[0] / 2, z0, x0 + V.EXP[0], ya + V.EXP_ABA[0] / 2, z1)
    for fx, fy in ((14.3, 2.3), (13.5, V.EXP[1] - 2.1), (62.8, 16.8), (63.0, V.EXP[1] - 7.7)):          # furos [E]
        placa = placa - cil(x0 + fx, y0 + fy, z0 - 1, z1 + 1, 3.1, SEG_P)
    itens = [('placa expansora', placa, C['pcb_preto'])]
    # soquetes fêmea do ESP32 (2 x 15, fileiras a 25,4, centradas na largura)
    xs0 = x0 + 24.65
    soq = uniao([cubo(xs0 - 1.6, yc + s * 12.7 - 1.27, z1, xs0 + 14 * 2.54 + 1.6, yc + s * 12.7 + 1.27, z1 + 8.5) for s in (-1, 1)])
    itens.append(('soquetes do ESP32', soq, C['plastico_preto']))
    # barras S/V/G: 13 colunas por lado, fileiras a ~4,0 / 6,6 / 9,0 das bordas longas [E] (passo real 2,54)
    plast, pinos = [], []
    for borda, s in ((y0, 1), (y1, -1)):
        for dist in (4.0, 6.54, 9.08):
            ycol = borda + s * dist
            plast.append(cubo(xs0 + 2 * 2.54 - 1.27, ycol - 1.27, z1, xs0 + 14 * 2.54 + 1.27, ycol + 1.27, z1 + 2.5))
            for i in range(2, 15):
                xc = xs0 + i * 2.54
                pinos.append(cubo(xc - 0.32, ycol - 0.32, z0 - 2.8, xc + 0.32, ycol + 0.32, z1 + 8.5))
    itens += [('barras S-V-G (plástico)', uniao(plast), C['plastico_preto']), ('barras S-V-G (pinos)', uniao(pinos), C['ouro'])]
    cp = V.EXP_CONECT
    itens.append(('conector P4', cubo(x0 - 2.6, y0 + cp['p4'] - 4.5, z1, x0 + 11.7, y0 + cp['p4'] + 4.5, z1 + 11.0), C['plastico_preto']))
    itens.append(('USB-C do expansor', ret_arred(x0 - 0.8, y0 + cp['usbc'] - 4.47, x0 + 6.5, y0 + cp['usbc'] + 4.47, z1, z1 + 3.2, 1.2), C['metal']))
    itens.append(('micro-USB do expansor', cubo(x0 - 1.0, y0 + cp['micro'] - 3.75, z1, x0 + 5.0, y0 + cp['micro'] + 3.75, z1 + 2.9), C['metal']))
    itens.append(('jumper 5V e pinos de alimentação', cubo(x0 + 10, y0 + 2, z1, x0 + 15, y0 + 9, z1 + 8.5), C['plastico_preto']))
    # ESP32 DevKit V1 (51,5 x 28,3) por cima dos soquetes: USB para os conectores, antena passando da aba
    zb = z1 + 8.5 + 2.5
    e0, e1 = x0 + 15.5, x0 + 15.5 + 51.5
    itens.append(('ESP32 (placa)', cubo(e0, yc - 14.15, zb, e1, yc + 14.15, zb + 1.6), C['pcb_azul']))
    itens.append(('ESP32 (módulo WROOM)', cubo(e1 - 18.0, yc - 9.0, zb + 1.6, e1, yc + 9.0, zb + 1.6 + 3.1), C['modulo']))
    itens.append(('ESP32 (USB-C e botões)', ret_arred(e0 - 1.0, yc - 4.5, e0 + 6.5, yc + 4.5, zb + 1.6, zb + 4.8, 1.2)
                  + cubo(e0 + 2, yc - 11, zb + 1.6, e0 + 6, yc - 7, zb + 3.2) + cubo(e0 + 2, yc + 7, zb + 1.6, e0 + 6, yc + 11, zb + 3.2), C['metal']))
    itens.append(('ESP32 (pinos para os soquetes)', uniao([cubo(xs0 - 1.27, yc + s * 12.7 - 1.27, z1 + 8.5 - 0.01, xs0 + 14 * 2.54 + 1.27, yc + s * 12.7 + 1.27, zb) for s in (-1, 1)]), C['plastico_preto']))
    return itens


def pino_svg(gpio, col):
    """Posição (x, y, z do topo do plástico) do pino S, V ou G de uma GPIO na fileira de trás do expansor.
    Com o USB do ESP32 virado para os conectores e a antena para a aba, a fileira EN..VIN fica atrás (+y) [E: conferir a serigrafia]."""
    i = ORDEM_GPIO.index(gpio)
    xs0 = V.EXP_X0 + 24.65
    dist = {'S': 4.0, 'V': 6.54, 'G': 9.08}[col]
    return np.array([xs0 + i * 2.54, V.EXP_Y0 + V.EXP[1] - dist, V.ZS + V.EXP_ASSENTO + 1.6 + 2.5])


def servo_mg90s(caso='alto'):
    sv = V.SV
    fundo = sv['fundo_min'] if caso == 'alto' else sv['fundo_max']
    bx0 = V.XS - sv['eixo_ponta']
    bx1 = bx0 + sv['c']
    cx = (bx0 + bx1) / 2
    yo = V.Y_ORELHA
    y_topo = yo - (sv['topo_corpo'] - fundo)
    z0, z1 = V.ZSV - sv['l'] / 2, V.ZSV + sv['l'] / 2
    corpo_ = cubo(bx0, y_topo, z0, bx1, yo + fundo, z1)
    orel = cubo(cx - sv['orelhas'] / 2, yo - sv['orelha_e'], z0, cx + sv['orelhas'] / 2, yo, z1)
    for s in (-1, 1):
        orel = orel - cil_y(cx + s * 14.16, V.ZSV, yo - 4, yo + 1, 2.2, SEG_P)
    torre = cil_y(V.XS, V.ZSV, y_topo - 4.5, y_topo + 0.01, 11.8, 32) + cil_y(bx0 + 13.5, V.ZSV, y_topo - 2.5, y_topo + 0.01, 6.0, SEG_P)
    y_chifre = yo - (sv['braco_max'] if caso == 'alto' else sv['braco_min'])
    eixo = cil_y(V.XS, V.ZSV, y_chifre + V.CANAL_E - 0.01, y_topo - 4.5 + 0.01, 4.8, SEG_P)
    chifre = V.chifre(-V.ANG, caso)
    etiqueta = cubo(bx0 + 2, yo + 2, z1, bx1 - 2, yo + fundo - 2, z1 + 0.1)
    return [('corpo', corpo_ + torre, C['servo']), ('orelhas', orel, C['servo']), ('eixo estriado', eixo, C['ouro']),
            ('braço plástico (cortado a 7 mm)', chifre, C['branco']), ('etiqueta', etiqueta, C['branco'])]


def servo_saida_cabo():
    """Saída do cabo: ponta do corpo do lado oposto ao eixo, perto do fundo [E]."""
    bx1 = V.XS - V.SV['eixo_ponta'] + V.SV['c']
    return np.array([bx1, V.Y_ORELHA + V.SV['fundo_min'] - 3.0, V.ZSV - 3.5])


def chave_yl99(apertada=True):
    """YL-99 deitada: placa 18 x 14 com o comprimento em +y, microchave atravessada na ponta virada para a lâmina,
    alavanca no plano da placa (empurrada pela lâmina para +y), pinos em 90° na outra ponta."""
    xp0, xp1 = V.CH_XC - V.CHAVE['pcb'][1] / 2, V.CH_XC + V.CHAVE['pcb'][1] / 2
    yp0, yp1 = V.CH_YP, V.CH_YP + V.CHAVE['pcb'][0]
    z0, z1 = V.CH_ZP, V.CH_ZP + 1.6
    placa = cubo(xp0, yp0, z0, xp1, yp1, z1) - cil(xp1 - 3.0, V.CH_YF + 10.5, z0 - 1, z1 + 1, 3.3, SEG_P)
    itens = [('placa', placa, C['pcb_azul'])]
    w = V.CHAVE['chave'][0] / 2
    zc0, zc1 = z0 - V.CHAVE['desce'], z0 - V.CHAVE['desce'] + V.CHAVE['chave'][2]
    itens.append(('microchave', cubo(V.CH_XC - w, V.CH_YF, zc0, V.CH_XC + w, yp0, zc1), C['plastico_preto']))
    # alavanca: dobradiça no lado do OUT (-x), ponta passando 1,3 do lado do VCC (+x); livre a 3,0 da face na ponta
    livre = 0.0 if apertada else V.CHAVE['livre']
    hx, tx = V.CH_XC - w + 0.5, V.CH_XC + w + 1.3
    lam = Manifold.batch_hull([cubo(hx - 0.3, V.CH_YF - 0.3, V.CH_ZM - 2.0, hx, V.CH_YF, V.CH_ZM + 2.0),
                               cubo(tx - 0.3, V.CH_YF - 0.3 - livre, V.CH_ZM - 2.0, tx, V.CH_YF - livre, V.CH_ZM + 2.0)])
    itens.append(('alavanca (deitada pela lâmina)' if apertada else 'alavanca (solta)', lam, C['metal']))
    # 3 pinos em 90° saindo da ponta (ordem OUT, GND, VCC de -x para +x), no plano da placa
    pinos = uniao([cubo(V.CH_XC + k * 2.54 - 0.32, yp1 - 2.5, z1 + 1.0, V.CH_XC + k * 2.54 + 0.32, yp1 + V.CHAVE['pinos'], z1 + 1.64) for k in (-1, 0, 1)])
    itens.append(('pinos OUT-GND-VCC (90°)', pinos + cubo(V.CH_XC - 3.8, yp1 - 2.5, z1, V.CH_XC + 3.8, yp1, z1 + 2.5), C['ouro']))
    return itens


def chave_pinos():
    yp1 = V.CH_YP + V.CHAVE['pcb'][0]
    z = V.CH_ZP + 1.6 + 1.32
    return {'OUT': np.array([V.CH_XC - 2.54, yp1 + V.CHAVE['pinos'], z]), 'GND': np.array([V.CH_XC, yp1 + V.CHAVE['pinos'], z]),
            'VCC': np.array([V.CH_XC + 2.54, yp1 + V.CHAVE['pinos'], z])}


def semaforo():
    """Placa em T em pé contra a parede da frente: faixa dos LEDs, pescoço e cabeça com os pinos em 90° para -x."""
    xf, leds = V.semaforo_x()
    xc0 = xf - V.SEMAF['faixa'][0]
    xn = xc0 - V.SEMAF['pescoco'][0]
    ya, yb = V.SEM_YF, V.SEM_YF + V.SEMAF['pcb']
    zc = V.SEM_Z
    placa = (cubo(xc0, ya, zc - V.SEMAF['faixa'][1] / 2, xf, yb, zc + V.SEMAF['faixa'][1] / 2)
             + cubo(xn - 0.01, ya, zc - V.SEMAF['pescoco'][1] / 2, xc0 + 0.01, yb, zc + V.SEMAF['pescoco'][1] / 2)
             + cubo(V.SEM_X0, ya, zc - V.SEMAF['cabeca'][1] / 2, xn, yb, zc + V.SEMAF['cabeca'][1] / 2))
    for dz in (-7.75, 7.75):
        placa = placa - cil_y(V.SEM_X0 + 4.3, zc + dz, ya - 1, yb + 1, 3.0, SEG_P)
    itens = [('placa', placa, C['pcb_preto'])]
    h = 10.5                                                     # altura do LED acima da placa [E: 9,4 a 12,4]
    for x, cor in zip(leds, ('led_g', 'led_y', 'led_r')):
        led = cil_y(x, zc, ya - h + 4.0, ya, 8.0, 24) + Manifold.sphere(4.0, 24).translate([x, ya - h + 4.0, zc])
        led = led + cil_y(x, zc, ya - 1.4, ya, 9.2, 24)
        itens.append((f'LED {cor[-1].upper()}', led, C[cor]))
    itens.append(('resistores', uniao([cubo(x + 4.6, yb, zc - 1.6, x + 6.2, yb + 0.6, zc + 1.6) for x in leds]), C['plastico_preto']))
    pinos = uniao([cubo(V.SEM_X0 - 6.9, (ya + yb) / 2 - 0.32, zc + k * 2.54 - 0.32, V.SEM_X0 + 2.5, (ya + yb) / 2 + 0.32, zc + k * 2.54 + 0.32)
                   for k in (-1.5, -0.5, 0.5, 1.5)])
    itens.append(('pinos GND-R-Y-G (90°)', pinos + cubo(V.SEM_X0, yb, zc - 5.1, V.SEM_X0 + 2.5, yb + 2.5, zc + 5.1), C['ouro']))
    return itens


def semaforo_pinos():
    zc = V.SEM_Z
    y = V.SEM_YF + V.SEMAF['pcb'] / 2
    return {n: np.array([V.SEM_X0 - 6.9, y, zc + k * 2.54]) for n, k in zip(('GND', 'R', 'Y', 'G'), (-1.5, -0.5, 0.5, 1.5))}


def power_bank():
    x0, y0 = V.PB_X0, V.PB_Y0
    x1, y1 = x0 + V.PB[0], y0 + V.PB[1]
    pb = ret_arred(x0, y0, x1, y1, 0, V.PB[2], 6.0)
    portas = []
    for yc, larg, alt in zip([y0 + v for v in V.PB_PORTAS], (12.0, 8.8, 12.0), (4.6, 3.2, 4.6)):
        portas.append(cubo(x0 - 0.01, yc - larg / 2, 7.5 - alt / 2, x0 + 12, yc + larg / 2, 7.5 + alt / 2))
    pb = pb - uniao(portas)
    xb = x0 + (V.PB_BOTAO[0] + V.PB_BOTAO[1]) / 2
    botao = cubo(xb - 4.5, y1 - 0.01, 5.5, xb + 4.5, y1 + 0.4, 9.5)
    return [('carcaça', pb, C['pb']), ('botão', botao, C['modulo'])]


def receptor_qi():
    """Folha de ~75 x 45 x 1,1 no bolso do fundo, rabicho flexível pela canaleta e plugue micro-USB num adaptador reto
    micro-USB fêmea -> USB-C macho, na USB-C do power bank."""
    qx0, qy = V.PB_X0 + 2.5, V.YI / 2
    placa = cubo(qx0, qy - 22.5, -1.5, qx0 + 75.0, qy + 22.5, -0.4)
    bob = cil(qx0 + 37.5, qy, -0.4, -0.2, 40.0, 48) - cil(qx0 + 37.5, qy, -1, 1, 20.0, 32)
    yc = V.PB_Y0 + V.PB_PORTAS[1]
    xa = V.PB_X0 - V.ADAPT_C[0]                   # traseira do adaptador
    xm = xa - 12.0                               # traseira do plugue do Qi
    adapt = ret_arred(xa, yc - V.ADAPT_C[1] / 2, V.PB_X0 - 0.2, yc + V.ADAPT_C[1] / 2, 7.5 - V.ADAPT_C[2] / 2, 7.5 + V.ADAPT_C[2] / 2, 1.5) \
        + cubo(V.PB_X0 - 0.3, yc - 4.2, 7.5 - 1.3, V.PB_X0 + 6.5, yc + 4.2, 7.5 + 1.3)
    plug = ret_arred(xm, yc - 5.0, xa, yc + 5.0, 7.5 - 2.5, 7.5 + 2.5, 1.2)
    rab = fio([(xm - 1.0, yc, 7.5), (xm - 4.0, yc, 5.0), (xm - 4.0, yc, 0.4), (xm, yc, -0.3), (qx0 + 1.0, yc, -0.3)], 1.0)
    return [('folha e bobina', placa, C['qi']), ('bobina', bob, C['cobre']), ('rabicho', rab, C['qi']),
            ('plugue micro-USB do Qi', plug, C['plastico_preto']), ('adaptador micro-USB F -> USB-C M reto', adapt, C['plastico_preto'])]


def cabo_usb():
    """Cabo comum USB-A -> micro-USB, plugues RETOS: sai do power bank para -x, curva para cima, passa pelo furo da
    prateleira e curva para +x até o micro-USB do expansor. A sobra do cabo (de 20 a 30 cm) fica enrolada na frente da zona dos plugues."""
    yA = V.PB_Y0 + V.PB_PORTAS[2]
    aL, aW, aH = V.PLUG_A
    plugA = ret_arred(V.PB_X0 - aL, yA - aW / 2, V.PB_X0 - 0.2, yA + aW / 2, 7.5 - aH / 2, 7.5 + aH / 2, 2.0) \
        + cubo(V.PB_X0 - 0.3, yA - 6.0, 7.5 - 2.25, V.PB_X0 + 11.5, yA + 6.0, 7.5 + 2.25)
    ym = V.EXP_Y0 + V.EXP_CONECT['micro']
    zm = V.ZS + V.EXP_ASSENTO + 1.6 + 1.45
    mL, mW, mH = V.PLUG_M
    xr = V.EXP_X0 - 1.0 - mL
    plugM = ret_arred(xr, ym - mW / 2, V.EXP_X0 - 1.2, ym + mW / 2, zm - mH / 2, zm + mH / 2, 1.5) \
        + cubo(V.EXP_X0 - 1.3, ym - 3.5, zm - 0.9, V.EXP_X0 + 4.5, ym + 3.5, zm + 0.9)
    R = V.R_CABO
    xa = V.PB_X0 - aL
    xv = xa - R                                    # trecho vertical
    pts = [(xa + 1.0, yA, 7.5), (xa - 0.3 * R, yA, 7.5 + 0.05 * R), (xa - 0.7 * R, yA - 0.5, 7.5 + 0.3 * R), (xv, yA - 1.0, 7.5 + R),
           (xv, (yA + ym) / 2, (7.5 + R + zm - R) / 2), (xv, ym, zm - R), (xv + 0.3 * R, ym, zm - 0.3 * R), (xv + R, ym, zm), (xr - 1.0, ym, zm)]
    # sobra: 2 voltas de Ø~24 deitadas na frente da zona dos plugues (embaixo da prateleira)
    voltas = []
    cx, cy = 20.0, 14.0
    for k in range(2):
        z = 2.5 + k * V.D_CABO
        pts_v = [(cx + 11 * np.cos(t), cy + 11 * np.sin(t), z) for t in np.linspace(0, 2 * np.pi, 13)]
        voltas.append(fio(pts_v, V.D_CABO))
    return [('plugue USB-A reto', plugA, C['plastico_preto']), ('plugue micro-USB reto', plugM, C['plastico_preto']),
            ('cabo', fio(pts, V.D_CABO), C['cabo']), ('sobra do cabo enrolada', uniao(voltas), C['cabo'])]


def capacitor():
    """Deitado na prateleira, na frente da zona dos plugues (longe do braço do servo), preso com fita dupla face."""
    x, y, z = 28.0, 8.0, V.ZS + 5.3
    corpo_ = cil_x(y, z, x - 10, x + 10, 10.0, 32)
    pernas = uniao([cil_x(y + s * 2.5, z, x + 9.9, x + 14, 0.6, 8) for s in (-1, 1)])
    return [('corpo 1000 µF', corpo_, C['cap']), ('terminais', pernas, C['metal'])], {'+': np.array([x + 14, y - 2.5, z]), '-': np.array([x + 14, y + 2.5, z])}


# ======================= fiação =======================
Z_FIO = V.ZS + V.EXP_ASSENTO + 1.6 + 2.5 + 14.5 + 2.5   # os fios correm por cima dos housings Dupont do expansor
NOME_CABO = 'Cabo USB-A / micro-USB reto (20 a 30 cm)'


def housing_vertical(p, n=1, eixo='y'):
    """Housing Dupont fêmea encaixado num pino vertical (p = topo do plástico da barra)."""
    w = 2.5 * n / 2
    if eixo == 'y':
        return cubo(p[0] - 1.25, p[1] - w, p[2], p[0] + 1.25, p[1] + w, p[2] + 14.5)
    return cubo(p[0] - w, p[1] - 1.25, p[2], p[0] + w, p[1] + 1.25, p[2] + 14.5)


def housing_x(p, sentido):
    """Housing Dupont num pino horizontal em x (p = ponta do pino; sentido = para onde o fio sai)."""
    x0, x1 = (p[0] - 6.0, p[0] + 8.0) if sentido > 0 else (p[0] - 8.0, p[0] + 6.0)
    return cubo(x0, p[1] - 1.25, p[2] - 1.25, x1, p[1] + 1.25, p[2] + 1.25)


def housing_y(p, sentido):
    """Housing Dupont num pino horizontal em y."""
    y0, y1 = (p[1] - 6.0, p[1] + 8.0) if sentido > 0 else (p[1] - 8.0, p[1] + 6.0)
    return cubo(p[0] - 1.25, y0, p[2] - 1.25, p[0] + 1.25, y1, p[2] + 1.25)


def fiacao():
    """Cada ligação: (nome, housings, fio, cor). Os fios sobem dos componentes, correm por cima dos housings do expansor
    (abaixo da tampa) e descem nos pinos S-V-G da fileira de trás. Longe do braço do servo, da lingueta e da lâmina."""
    L = []
    y_corr = V.YI - 6.0                          # corredor dos fios, atrás, junto da parede
    # servo -> GPIO 13 (o conector de 3 vias do servo encaixa direto no S-V-G)
    pS, pV, pG = (pino_svg(13, c) for c in 'SVG')
    h13 = housing_vertical(pV, 3)
    sai = servo_saida_cabo()
    top = pV[2] + 14.5
    for k, (col, cor) in enumerate((('S', 'fio_laranja'), ('V', 'fio_vermelho'), ('G', 'fio_marrom'))):
        q = pino_svg(13, col)
        dy = (k - 1) * 1.1
        pts = [sai + [0.5, dy, 0], sai + [4.0, dy, 3.0], (sai[0] + 5.0, y_corr + dy, Z_FIO + 1.0),
               (q[0] + 6.0, y_corr + dy, Z_FIO + 1.0), (q[0], q[1], top + 4.0), (q[0], q[1], top)]
        L.append((f'servo -> GPIO 13 ({col})', h13 if col == 'V' else None, fio(pts, 1.0), C[cor]))
    # chave -> GPIO 27 (OUT no S, GND no G); VCC não liga (pull-up interno do ESP32)
    cp = chave_pinos()
    for nome, col, cor in (('OUT', 'S', 'fio_amarelo'), ('GND', 'G', 'fio_preto')):
        p = cp[nome]
        q = pino_svg(27, col)
        hh = housing_y(p, +1)
        e = p + [0, 8.0, 0]
        pts = [e, e + [0, 2.0, 3.0], (e[0], y_corr - 2.0 + (0.8 if nome == 'GND' else 0), Z_FIO + 1.5),
               (q[0] + 4.0, y_corr - 2.0 + (0.8 if nome == 'GND' else 0), Z_FIO + 1.5), (q[0], q[1], q[2] + 14.5 + 3.0), (q[0], q[1], q[2] + 14.5)]
        L.append((f'chave {nome} -> GPIO 27 {col}', hh + housing_vertical(q), fio(pts, 1.4), C[cor]))
    # semáforo -> 26 (R), 33 (Y), 25 (G) e G da 25 (GND): sai para -x, sobe e cruza por cima do ESP32
    sp = semaforo_pinos()
    for k, (nome, (g, col), cor) in enumerate((('R', (26, 'S'), 'fio_vermelho'), ('Y', (33, 'S'), 'fio_amarelo'),
                                                ('G', (25, 'S'), 'fio_verde'), ('GND', (25, 'G'), 'fio_preto'))):
        p = sp[nome]
        q = pino_svg(g, col)
        hh = housing_x(p, -1)
        e = p - [8.0, 0, 0]
        pts = [e, e - [3.0, 0, -3.0], (e[0] - 3.0, 14.0 + k * 1.5, Z_FIO + 2.0), (q[0] - 2.0, 30.0 + k * 1.5, Z_FIO + 2.5),
               (q[0], q[1] - 3.0, q[2] + 14.5 + 4.0), (q[0], q[1], q[2] + 14.5)]
        L.append((f'semáforo {nome} -> GPIO {g} {col}', hh + housing_vertical(q), fio(pts, 1.4), C[cor]))
    # capacitor -> V e G da GPIO 12 (perna dobrada em U dentro do housing)
    _, cpin = capacitor()
    for k, (pol, col, cor) in enumerate((('+', 'V', 'fio_vermelho'), ('-', 'G', 'fio_preto'))):
        p = cpin[pol]
        q = pino_svg(12, col)
        hh = housing_x(p, +1)
        e = p + [8.0, 0, 0]
        pts = [e, e + [2.0, 0, 3.0], (e[0] + 3.0, 12.0 + k * 1.5, Z_FIO + 1.0), (q[0] - 3.0, 26.0 + k * 1.5, Z_FIO + 3.5),
               (q[0], q[1] - 3.0, q[2] + 14.5 + 4.0), (q[0], q[1], q[2] + 14.5)]
        L.append((f'capacitor {pol} -> GPIO 12 {col}', hh + housing_vertical(q), fio(pts, 1.4), C[cor]))
    return L


# ======================= fixadores =======================
def parafusos():
    """Só sobra o parafuso pequeno que vem com o servo (prende o braço impresso no braço plástico)."""
    bra = cil_y(V.XS, V.ZSV, V.Y_BRACO0 + 0.0, V.Y_BRACO0 + 1.2, 4.2, SEG_P)
    return [('parafuso do braço do servo', bra, C['metal'])]


# ======================= conjunto =======================
def conjunto():
    """Árvore da montagem: {grupo: {item: [(sub, sólido, cor)]}}. Garra fechada e travada (lâmina empurrada)."""
    imp = {'V4-1 Base': [('V4-1_base', V.base(), C['pla_base'])],
           'V4-2 Corpo': [('V4-2_corpo', V.corpo(None), C['pla_corpo'])],
           'V4-2 Lâmina da chave': [('lâmina (parte do corpo)', V.lamina_chave(V.LAM_S), C['pla_corpo'])],
           'V4-3 Tampa': [('V4-3_tampa', V.tampa(), C['pla_tampa'])],
           'V4-4 Garra': [('V4-4_garra', V.garra(0.0), C['pla_garra'])],
           'V4-5 Lingueta': [('V4-5_lingueta', V.lingueta(0.0), C['pla_ling'])],
           'V4-6 Braço': [('V4-6_braco', V.braco(-V.ANG), C['pla_braco'])],
           'V4-7 Eixo da garra': [('V4-7_eixo', V.eixo_garra(), C['pla_garra'])]}
    cap, _ = capacitor()
    comp = {'ESP32 + expansor': expansor_e_esp32(), 'Servo MG90S': servo_mg90s(), 'Chave fim de curso YL-99': chave_yl99(),
            'Semáforo LED': semaforo(), 'Power bank ELG PB102BK': power_bank(), 'Receptor Qi + adaptador': receptor_qi(),
            NOME_CABO: cabo_usb(), 'Capacitor 1000 µF 16 V': cap}
    fios = {}
    for nome, hh, f, cor in fiacao():
        itens = [('fio', f, cor)]
        if hh is not None:
            itens.append(('housing Dupont', hh, C['plastico_preto']))
        fios[nome] = itens
    return {'1 Peças impressas': imp, '2 Comprados': comp, '3 Fiação': fios, '4 Fixadores': {'Parafusos': parafusos()}}


def interferencias(arv):
    """Comprados e fiação x peças impressas (e entre si, fora os encaixes esperados)."""
    imp = {k: uniao([s for _, s, _ in v]) for k, v in arv['1 Peças impressas'].items()}
    outros = {}
    for g in ('2 Comprados', '3 Fiação', '4 Fixadores'):
        for k, v in arv[g].items():
            outros[f'{g[2:]}: {k}'] = uniao([s for _, s, _ in v])
    esperado = {('Comprados: Servo MG90S', 'V4-2 Corpo'): 'nervuras de pressão nas ranhuras das orelhas',
                ('Comprados: Servo MG90S', 'V4-6 Braço'): 'braço plástico dentro do canal do braço impresso',
                ('Fixadores: Parafusos', 'V4-6 Braço'): 'parafuso do braço no furo do braço',
                ('Comprados: Chave fim de curso YL-99', 'V4-2 Corpo'): 'pino do pedestal no furo M3 e presilhas na borda da placa',
                ('Comprados: Chave fim de curso YL-99', 'V4-2 Lâmina da chave'): 'lâmina empurrada deitando a alavanca na microchave (é o acionamento)',
                ('Comprados: ESP32 + expansor', 'V4-2 Corpo'): 'ganchos e presilhas na borda da placa',
                ('Comprados: Receptor Qi + adaptador', 'V4-1 Base'): 'rabicho deitado na canaleta do fundo'}
    linhas, problemas = [], []
    for a, ma in outros.items():
        for b, mb in imp.items():
            v = (ma ^ mb).volume()
            if v <= 0.01:
                continue
            if (a, b) in esperado:
                if esperado[(a, b)]:
                    linhas.append(f'| INFO | {a} x {b} | {v:.1f} mm³ | {esperado[(a, b)]} |')
                continue
            bb = (ma ^ mb).bounding_box()
            problemas.append(f'| FALHA | {a} x {b} | {v:.1f} mm³ | x {bb[0]:.0f}-{bb[3]:.0f}, y {bb[1]:.0f}-{bb[4]:.0f}, z {bb[2]:.0f}-{bb[5]:.0f} |')
    nomes = list(outros)
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            if a.startswith('Fiação') and b.startswith('Fiação'):
                continue                                   # fios encostam uns nos outros, como na vida real
            if ('ESP32' in a and b.startswith('Fiação')) or ('ESP32' in b and a.startswith('Fiação')):
                continue                                   # housings encaixados nos pinos
            if 'Semáforo' in a and 'semáforo' in b or 'Chave' in a and 'chave' in b or 'Capacitor' in a and 'capacitor' in b \
                    or 'Servo' in a and 'servo' in b:
                continue                                   # fio saindo do próprio componente
            par = {a, b}
            if par == {'Comprados: ESP32 + expansor', f'Comprados: {NOME_CABO}'}:
                linhas.append('| INFO | plugue micro-USB dentro do conector do expansor | | encaixe |')
                continue
            if par == {'Comprados: Power bank ELG PB102BK', f'Comprados: {NOME_CABO}'} or \
                    par == {'Comprados: Power bank ELG PB102BK', 'Comprados: Receptor Qi + adaptador'}:
                linhas.append('| INFO | plugue dentro da porta do power bank | | encaixe |')
                continue
            v = (outros[a] ^ outros[b]).volume()
            if v > 0.01:
                bb = (outros[a] ^ outros[b]).bounding_box()
                problemas.append(f'| FALHA | {a} x {b} | {v:.1f} mm³ | x {bb[0]:.0f}-{bb[3]:.0f}, y {bb[1]:.0f}-{bb[4]:.0f}, z {bb[2]:.0f}-{bb[5]:.0f} |')
    return problemas, linhas


# ======================= STEP =======================
def ascii_(txt):
    """Nomes só com ASCII: o STEP não guarda acento de forma que o Fusion leia direito."""
    import unicodedata
    txt = txt.replace('°', 'graus').replace('µ', 'u').replace('->', 'para')
    return unicodedata.normalize('NFKD', txt).encode('ascii', 'ignore').decode()


def _solido_occ(m):
    from OCP.gp import gp_Pnt
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace, BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid
    from OCP.TopoDS import TopoDS
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_SHELL
    from OCP.ShapeFix import ShapeFix_Solid
    from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
    from OCP.BRep import BRep_Builder
    from OCP.TopoDS import TopoDS_Compound
    partes = m.decompose()
    comp = TopoDS_Compound()
    bld = BRep_Builder()
    bld.MakeCompound(comp)
    for p in partes:
        k = p.to_mesh()
        v = np.asarray(k.vert_properties)[:, :3]
        f = np.asarray(k.tri_verts)
        q = np.round(v / 1e-4).astype(np.int64)
        _, idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
        v = v[idx]
        f = inv.reshape(-1)[f]
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        sew = BRepBuilderAPI_Sewing(0.01)
        for a, b, c in f:
            pg = BRepBuilderAPI_MakePolygon(gp_Pnt(*v[a]), gp_Pnt(*v[b]), gp_Pnt(*v[c]), True)
            fc = BRepBuilderAPI_MakeFace(pg.Wire(), True)
            if fc.IsDone():
                sew.Add(fc.Face())
        sew.Perform()
        ex = TopExp_Explorer(sew.SewedShape(), TopAbs_SHELL)
        mk = BRepBuilderAPI_MakeSolid()
        while ex.More():
            mk.Add(TopoDS.Shell(ex.Current()))
            ex.Next()
        so = mk.Solid()
        fx = ShapeFix_Solid(so)
        fx.Perform()
        u = ShapeUpgrade_UnifySameDomain(fx.Solid(), True, True, False)
        u.Build()
        bld.Add(comp, u.Shape())
    return comp


def exportar_step(arv, caminho, nome_raiz='TagAndGo_v4'):
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
    from OCP.XCAFApp import XCAFApp_Application
    from OCP.TDataStd import TDataStd_Name
    from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
    from OCP.TopLoc import TopLoc_Location
    from OCP.BRep import BRep_Builder
    from OCP.TopoDS import TopoDS_Compound
    from OCP.STEPCAFControl import STEPCAFControl_Writer
    from OCP.STEPControl import STEPControl_AsIs
    from OCP.Interface import Interface_Static
    import matplotlib.colors as mc

    app = XCAFApp_Application.GetApplication_s()
    doc = TDocStd_Document(TCollection_ExtendedString('MDTV-XCAF'))
    app.InitDocument(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())

    def nomear(lab, txt):
        TDataStd_Name.Set_s(lab, TCollection_ExtendedString(ascii_(txt)))

    def novo_conj(nome):
        b = BRep_Builder()
        c = TopoDS_Compound()
        b.MakeCompound(c)
        lab = st.AddShape(c, True)
        nomear(lab, nome)
        return lab

    raiz = novo_conj(nome_raiz)
    for grupo, itens in arv.items():
        lg = novo_conj(grupo)
        for item, subs in itens.items():
            li = novo_conj(item)
            for sub, m, cor in subs:
                sh = _solido_occ(m)
                ls = st.AddShape(sh, False)
                nomear(ls, f'{item} - {sub}' if len(subs) > 1 else item)
                r, g, b_ = mc.to_rgb(cor)
                ct.SetColor(ls, Quantity_Color(r, g, b_, Quantity_TOC_RGB), XCAFDoc_ColorType.XCAFDoc_ColorSurf)
                comp_lab = st.AddComponent(li, ls, TopLoc_Location())
                nomear(comp_lab, f'{item} - {sub}' if len(subs) > 1 else item)
            cl = st.AddComponent(lg, li, TopLoc_Location())
            nomear(cl, item)
        cg = st.AddComponent(raiz, lg, TopLoc_Location())
        nomear(cg, grupo)
    st.UpdateAssemblies()
    Interface_Static.SetCVal_s('write.step.schema', 'AP214IS')
    Interface_Static.SetCVal_s('write.step.unit', 'MM')
    w = STEPCAFControl_Writer()
    w.SetColorMode(True)
    w.SetNameMode(True)
    w.Transfer(doc, STEPControl_AsIs)
    ok = w.Write(caminho)
    return int(ok) == 1


if __name__ == '__main__':
    import caminhos
    destino = os.path.join(caminhos.FABRICACAO, 'montagem')
    os.makedirs(destino, exist_ok=True)
    arv = conjunto()
    problemas, infos = interferencias(arv)
    n_itens = sum(len(v) for v in arv.values())
    txt = ['# Interferências da montagem realista (v4)', '',
           'Gerado por `prototipo/4-ferramentas/montagem_v4.py`. Confere os comprados modelados de forma realista, os fios, '
           'os housings Dupont e os parafusos contra as 6 peças impressas e entre si.', '',
           f'Itens na montagem: {n_itens}.', '', '| Resultado | Par | Volume | Onde / por quê |', '|---|---|---|---|']
    txt += infos + (problemas or ['| OK | nenhuma interferência inesperada | | |'])
    with open(os.path.join(destino, 'INTERFERENCIAS_v4.md'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(txt) + '\n')
    print('\n'.join(txt))
    caminho = os.path.join(destino, 'TagAndGo_v4_montagem.step')
    print('STEP:', exportar_step(arv, caminho), caminho)


def render(arv, caminho, sem=('V4-3 Tampa', 'V4-4 Garra'), elev=48, azim=-62, titulo=''):
    """Imagem rápida da montagem (sem a tampa e a garra, para ver o interior)."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    import matplotlib.colors as mc
    fig = plt.figure(figsize=(16, 10))
    ax = fig.add_subplot(111, projection='3d')
    tris, cores = [], []
    luz = np.array([0.3, -0.5, 0.8])
    luz = luz / np.linalg.norm(luz)
    for g, itens in arv.items():
        for item, subs in itens.items():
            if item in sem:
                continue
            for _, m, cor in subs:
                k = m.to_mesh()
                v = np.asarray(k.vert_properties)[:, :3]
                f = np.asarray(k.tri_verts)
                t = v[f]
                n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
                n = n / np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-9)
                sh = 0.45 + 0.55 * np.clip(n @ luz, 0, 1)
                base = np.array(mc.to_rgb(cor))
                if item == 'V4-2 Corpo':
                    keep = t[:, :, 1].min(1) > -0.5            # corta a parede da frente para ver dentro
                    t, sh = t[keep], sh[keep]
                tris.append(t)
                cores.append(np.clip(base[None, :] * sh[:, None], 0, 1))
    tris = np.concatenate(tris)
    cores = np.concatenate(cores)
    ax.add_collection3d(Poly3DCollection(tris, facecolors=cores, edgecolors='none'))
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    c, r = (lo + hi) / 2, (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r)
    ax.set_ylim(c[1] - r, c[1] + r)
    ax.set_zlim(c[2] - r * 0.6, c[2] + r * 0.6)
    ax.set_box_aspect((1, 1, 0.6))
    ax.set_axis_off()
    ax.view_init(elev, azim)
    ax.set_title(titulo, fontsize=12)
    fig.tight_layout()
    fig.savefig(caminho, dpi=110)
    plt.close(fig)
