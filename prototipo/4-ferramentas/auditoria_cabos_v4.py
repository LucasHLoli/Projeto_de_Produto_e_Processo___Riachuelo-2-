"""Auditoria da fiação e das medidas de todos os itens da v4.

Confere, a partir da montagem de montagem_v4.py:
  - comprimento de cada fio/cabo (rota modelada + folga de 20%) contra o que se compra (jumper 20 cm, cabo do servo
    ~175 mm, cabo USB comum de plugues retos de 20 a 30 cm, rabicho do Qi ~40 mm);
  - curva mais fechada de cada fio (raio mínimo de dobra ~ 3x o diâmetro);
  - cada conector Dupont num pino diferente e sem um housing invadir o vizinho;
  - fios contra as peças paradas e contra o caminho da tampa fechando;
  - pinos usados x LIGACOES.md x firmware;
  - tabela com a medida de todos os itens (peças impressas, comprados, fios, fixadores).

Saída: 2-fabricacao/AUDITORIA_CABOS_v4.md
Rodar (de dentro de prototipo/4-ferramentas): python auditoria_cabos_v4.py
"""
import os, re
import numpy as np

import caminhos
import tagandgo_v4 as V
import montagem_v4 as MV
from tagandgo_v4 import uniao

# grava a rota de cada fio que o modelo desenha
ROTAS = []
_fio = MV.fio


def _fio_gravando(pts, d=1.5):
    ROTAS.append((np.array(pts, float), d))
    return _fio(pts, d)


MV.fio = _fio_gravando
arv = MV.conjunto()
MV.fio = _fio

md = ['# Auditoria de cabos e medidas da v4', '', 'Gerado por `4-ferramentas/auditoria_cabos_v4.py`. Medidas em mm.', '']
ok_geral = True


def linha(ok, txt, aviso=False):
    global ok_geral
    if not ok and not aviso:
        ok_geral = False
    md.append(f'| {"OK" if ok else ("aviso" if aviso else "**ATENÇÃO**")} | {txt} |')


def comp(p):
    return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())


def curva(p):
    """Raio aproximado da curva mais fechada (pelos cantos da poligonal)."""
    rmin = np.inf
    for a, b, c in zip(p[:-2], p[1:-1], p[2:]):
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1e-6 or lv < 1e-6:
            continue
        ang = np.arccos(np.clip(u @ v / (lu * lv), -1, 1))      # 180° = reto
        if ang < np.pi - 1e-3:
            rmin = min(rmin, min(lu, lv) / 2 * np.tan(ang / 2))
    return rmin


# ------------------------------------------------------------------ 1. fios: comprimento e dobra
FOLGA = 1.2
nomes_fios = list(arv['3 Fiação'].keys())
# ordem das rotas gravadas: cabo USB (cabo_usb, chamado em conjunto antes da fiação) e depois os fios da fiação
rot_usb = [r for r in ROTAS if abs(r[1] - 3.6) < 1e-6]
rot_fios = [r for r in ROTAS if abs(r[1] - 3.6) > 1e-6]
rot_fios = rot_fios[-len(nomes_fios):]
md += ['## 1. Comprimento e dobra de cada fio', '',
       f'Comprimento = rota modelada × {FOLGA} (folga para acomodar). Dobra: raio mínimo recomendado ≈ 3 × diâmetro do fio.', '',
       '| Situação | Fio: rota → precisa → disponível; curva mais fechada |', '|---|---|']
for nome, (p, d) in zip(nomes_fios, rot_fios):
    L = comp(p)
    if nome.startswith('servo'):
        disp, txt = 175.0, 'cabo do servo ~175 [L MakerHero]'
        L_total = L + 14.5
    else:
        disp, txt = 200.0, 'jumper fêmea-fêmea 20 cm'
        L_total = L + 2 * 14.5      # os 2 housings
    r = curva(p)
    ok = L_total * FOLGA <= disp
    if nome.startswith('servo'):           # o cabo do servo tem comprimento fixo: basta caber com alguma sobra
        ok = L_total <= 0.9 * disp
        txt += f' (sobra {disp - L_total:.0f} mm; se faltar, extensão de servo 3 vias 10 cm)'
    linha(ok, f'{nome}: rota {L:.0f} + conector = {L_total:.0f} (com folga {L_total * FOLGA:.0f}) → {txt}'
          + ('' if r >= 3 * d else f'; o modelo dobra em quina ({r:.1f}), na montagem faça curva de ≥ {3 * d:.0f} mm'))
    if L_total * FOLGA < 0.4 * disp and not nome.startswith('servo'):
        md.append(f'| aviso | {nome}: sobram ~{disp - L_total:.0f} mm de jumper: enrolar ou prender com abraçadeira, longe do braço do servo |')
for p, d in rot_usb[:1]:
    L = comp(p) + V.PLUG_A[0] + V.PLUG_M[0]
    linha(L <= 200, f'cabo USB power bank → expansor, plugues retos: rota {comp(p):.0f} + capas {V.PLUG_A[0] + V.PLUG_M[0]:.0f} = {L:.0f}; '
          f'com cabo de 20 a 30 cm sobram {200 - L:.0f} a {300 - L:.0f} mm, enrolados em 2 a 3 voltas na frente da zona dos plugues '
          f'(embaixo da prateleira, já modelados). Cabo de 1 m não cabe')

# rabicho do Qi
rot_qi = [r for r in ROTAS if abs(r[1] - 1.0) < 1e-6 and r[0][-1][0] > V.PB_X0]
Lqi = comp(rot_qi[0][0]) if rot_qi else 0.0
linha(True, f'rabicho do receptor Qi: o caminho do plugue até a folha tem {Lqi:.0f} mm; receptores parecidos têm rabicho de 20, 40 ou 60 '
            f'(sem medida do Comtac 9353). Com 20 mm não alcança: use uma extensão micro-USB curta', aviso=True)

# ------------------------------------------------------------------ 2. conectores
md += ['', '## 2. Conectores Dupont nos pinos do expansor', '', '| Situação | Teste |', '|---|---|']
usos = {}
for nome in nomes_fios:
    m = re.search(r'GPIO (\d+)\s*\(?([SVG])', nome)
    if m:
        usos.setdefault((int(m.group(1)), m.group(2)), []).append(nome)
if any(n.startswith('servo') for n in nomes_fios):
    for c_ in 'SVG':
        usos.setdefault((13, c_), [])
duplos = {k: v for k, v in usos.items() if len(v) > 1}
linha(not duplos, f'{len(usos)} pinos usados, nenhum pino com 2 conectores' + ('' if not duplos else f': {duplos}'))
hs = []
for nome, subs in arv['3 Fiação'].items():
    for s, m, c in subs:
        if s.startswith('housing'):
            hs.append((nome, m))
bate = []
for i in range(len(hs)):
    for j in range(i + 1, len(hs)):
        x = (hs[i][1] ^ hs[j][1]).volume()
        if x > 0.05:
            bate.append(f'{hs[i][0]} × {hs[j][0]} ({x:.1f} mm³)')
linha(not bate, 'housings Dupont não se invadem (passo 2,54, housing 2,5)' + ('' if not bate else ': ' + '; '.join(bate)))

# ------------------------------------------------------------------ 3. fios contra peças
md += ['', '## 3. Fios contra as peças', '', '| Situação | Teste |', '|---|---|']
fios = uniao([m for n, subs in arv['3 Fiação'].items() for s, m, c in subs] + [m for s, m, c in arv['2 Comprados'][MV.NOME_CABO]])
LIB = {'ESP32 + expansor', 'Semáforo LED', 'Chave fim de curso YL-99', 'Capacitor 1000 µF 16 V', 'Servo MG90S', 'Power bank ELG PB102BK', MV.NOME_CABO}
achou = []
for g, d in arv.items():
    if g.startswith('3'):
        continue
    for n, subs in d.items():
        if n in LIB:
            continue
        for s, m, c in subs:
            x = (fios ^ m).volume()
            if x > 0.05:
                achou.append(f'{n}/{s}: {x:.1f} mm³')
linha(not achou, 'fios e cabo USB contra as peças impressas e fixadores (fora os conectores onde eles encaixam)' + ('' if not achou else ': ' + '; '.join(achou)))
tampa = V.tampa()
pior = max((tampa.translate([0, 0, t]) ^ fios).volume() for t in np.arange(0.0, 40.1, 1.0))
linha(pior <= 0.05, f'tampa descendo de 40 mm até fechar não prensa nenhum fio (pior {pior:.2f} mm³)')
zmax = fios.bounding_box()[5]
d_min = min(float(np.min(np.abs(np.array(tampa.to_mesh().vert_properties)[:, 2] - zmax))), 99)
linha(zmax < V.RIM, f'fio mais alto em z = {zmax:.1f}, abaixo do topo do corpo ({V.RIM:.1f}); o bloco da tampa desce a {V.HB:.1f} só na faixa da garra, longe dos fios (conferido acima)')

# ------------------------------------------------------------------ 4. pinos x documentação
md += ['', '## 4. Pinos do modelo x LIGACOES.md x firmware', '', '| Situação | Ligação |', '|---|---|']
lig = open(os.path.join(caminhos.PRODUTO, 'PT-500_controle_e_energia', 'LIGACOES.md'), encoding='utf-8').read()
ino = open(os.path.join(caminhos.PRODUTO, 'PT-500_controle_e_energia', 'firmware', 'teste_bancada', 'teste_bancada.ino'), encoding='utf-8').read()
fw = {k: int(v) for k, v in re.findall(r'(PINO_SERVO|PINO_CHAVE|LED_R|LED_Y|LED_G)\s*=\s*(\d+)', ino)}
ESPERADO = [('servo sinal', 13, 'S', 'PINO_SERVO'), ('chave OUT', 27, 'S', 'PINO_CHAVE'), ('semáforo R', 26, 'S', 'LED_R'),
            ('semáforo Y', 33, 'S', 'LED_Y'), ('semáforo G', 25, 'S', 'LED_G')]
for txt, g, c_, chave in ESPERADO:
    no_mod = (g, c_) in usos
    no_doc = f'GPIO {g}' in lig
    no_fw = fw.get(chave) == g
    linha(no_mod and no_doc and no_fw, f'{txt}: GPIO {g} {c_} — modelo {"sim" if no_mod else "NÃO"}, LIGACOES {"sim" if no_doc else "NÃO"}, firmware {"sim" if no_fw else "NÃO"}')
gnd_sem = [k for k, v in usos.items() if any('GND' in n and 'sem' in n.lower() for n in v)]
doc_gnd = re.search(r'Sem[aá]foro \| GND \| G do GPIO (\d+)', lig)
if gnd_sem and doc_gnd:
    linha(gnd_sem[0][0] == int(doc_gnd.group(1)), f'GND do semáforo: modelo no G do GPIO {gnd_sem[0][0]}, LIGACOES no G do GPIO {doc_gnd.group(1)} (qualquer G serve; o documento deve dizer o mesmo)')
linha('USB-C' in lig and 'adaptador' in lig and 'reto' in lig, 'receptor Qi: liga pelo adaptador reto micro-USB F → USB-C M na USB-C do power bank; LIGACOES.md diz o mesmo')

# ------------------------------------------------------------------ 5. medidas de tudo
md += ['', '## 5. Medida de todos os itens (posição montada)', '', '| Grupo | Item | Parte | C × L × A |', '|---|---|---|---|']
for g, d in arv.items():
    for n, subs in d.items():
        for s, m, c in subs:
            b = np.array(m.bounding_box())
            e = b[3:] - b[:3]
            md.append(f'| {g} | {n} | {s} | {e[0]:.1f} × {e[1]:.1f} × {e[2]:.1f} |')

md += ['', f'**Resultado: {"tudo certo" if ok_geral else "há pontos de atenção (ver acima)"}.**']
open(os.path.join(caminhos.FABRICACAO, 'AUDITORIA_CABOS_v4.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\n'.join(l for l in md if not l.startswith('| 1 ') and not l.startswith('| 2 ') and not l.startswith('| 3 ') and not l.startswith('| 4 ')))
