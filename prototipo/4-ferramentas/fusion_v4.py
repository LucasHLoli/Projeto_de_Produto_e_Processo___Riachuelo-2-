"""Montagem da v4 para o Fusion 360 COM MOVIMENTO: juntas com limites, servo ligado à lingueta e contato real.

O STEP de montagem_v4.py é ótimo para medir e conferir interferência, mas é estático. Este script usa a mesma
árvore (montagem_v4.conjunto()) e gera:

  2-fabricacao/montagem/fusion/stl/            1 STL por item, já na posição montada (travada), em mm
  2-fabricacao/montagem/fusion/TagAndGo_v4_SIMULAR/   script do Fusion: importa, agrupa e cria as juntas
  2-fabricacao/montagem/fusion/TagAndGo_v4_ANIMAR/    script do Fusion: anima o ciclo de uso
  2-fabricacao/montagem/fusion/LEIA-ME.md

Juntas (como na peça real):
  Servo     gira em torno de +y no eixo do servo; 0 = -25° (TRAVADO) ... 50 = +25° (LIBERADO)
  Lingueta  desliza em +x no trilho da tampa; 0 = dentro do entalhe ... CURSO mm = recuada
            (ligada ao servo por Motion Link: o pino do braço empurra o garfo)
  Garra     gira em torno de +y no eixo M3x40; 0 = fechada ... 60° = aberta (só para cima)
Contato ligado entre a garra e a lingueta: com o servo travado, arrastando a garra ela para na lingueta.

Rodar (de dentro de prototipo/4-ferramentas): python fusion_v4.py
"""
import json, os, re, shutil, unicodedata
import numpy as np
import trimesh
from manifold3d import Manifold

import caminhos
import tagandgo_v4 as V
import montagem_v4 as MV
from tagandgo_v4 import uniao

OUT = os.path.join(caminhos.FABRICACAO, 'montagem', 'fusion')
STL = os.path.join(OUT, 'stl')
if os.path.isdir(STL):
    shutil.rmtree(STL)
os.makedirs(STL)

A_TRAVA, A_SOLTA, G_MAX = -V.ANG, V.ANG, 60.0
CURSO = float(V.CURSO)
P_SERVO = [float(V.XS), float(V.Y_BRACO0), float(V.ZSV)]
P_GARRA = [float(V.XA), float(V.GY), float(V.ZA)]
TOL = 0.05


def ascii_(s):
    s = MV.ascii_(s)
    return re.sub(r'\s+', ' ', s).strip()


def slug(s):
    return re.sub(r'[^A-Za-z0-9]+', '_', ascii_(s)).strip('_')


def hexrgb(c):
    c = c.lstrip('#')
    return [int(c[k:k + 2], 16) for k in (0, 2, 4)]


# ------------------------------------------------------------------ itens a partir da árvore do Danilo
arv = MV.conjunto()
itens = []          # (grupo, nome, cor, manifold)
mov_braco = []
for grupo, d in arv.items():
    for nome, subs in d.items():
        if nome == 'Servo MG90S':
            fixo = [m for s, m, c in subs if not s.startswith('bra')]
            chif = [m for s, m, c in subs if s.startswith('bra')]
            itens.append((grupo, nome, subs[0][2], uniao(fixo)))
            mov_braco += chif
        elif nome == 'Chave fim de curso YL-99':
            itens.append((grupo, nome, subs[0][2], uniao([m for s_, m, _ in subs if not s_.startswith('alavanca')])))
            itens.append((grupo, 'Alavanca da chave', '#c0c4cc', uniao([m for s_, m, _ in subs if s_.startswith('alavanca')])))
        elif nome == 'Parafusos':
            for s, m, c in subs:
                if s.startswith('parafuso do bra'):
                    mov_braco.append(m)
                else:
                    itens.append((grupo, 'Parafuso ' + s, c, m))
        else:
            itens.append((grupo, nome, subs[0][2], uniao([m for _, m, _ in subs])))
itens = [(g, n, c, V.lamina_chave(0.0)) if n.startswith('V4-2 L') else (g, n, c, m) for g, n, c, m in itens]   # lâmina livre
# braço impresso + braço plástico do servo + parafuso do braço giram juntos (são presos um no outro)
i_braco = [k for k, it in enumerate(itens) if it[1].startswith('V4-6')][0]
g, n, c, m = itens[i_braco]
itens[i_braco] = (g, 'V4-6 Braco + braco plastico do servo', c, uniao([m] + mov_braco))

NOME = {ascii_(it[1]): it for it in itens}
N_BRACO = ascii_(itens[i_braco][1])
N_LING = [k for k in NOME if k.startswith('V4-5')][0]
N_GARRA = [k for k in NOME if k.startswith('V4-4')][0]
N_TAMPA = [k for k in NOME if k.startswith('V4-3')][0]
N_CORPO = [k for k in NOME if k.startswith('V4-2')][0]
N_BASE = [k for k in NOME if k.startswith('V4-1')][0]
N_SERVO = 'Servo MG90S'
N_ALAV = 'Alavanca da chave'
N_CHAVE = 'Chave fim de curso YL-99'
N_ESP = 'ESP32 + expansor'
N_SEM = [k for k in NOME if k.startswith('Semaforo')][0]
N_PB = [k for k in NOME if k.startswith('Power bank')][0]
N_QI = [k for k in NOME if k.startswith('Receptor Qi')][0]
N_USB = [k for k in NOME if k.startswith('Cabo USB')][0]
N_CAP = [k for k in NOME if k.startswith('Capacitor')][0]
N_LAM = [k for k in NOME if k.startswith('V4-2 L')][0]
N_EIXO = [k for k in NOME if k.startswith('V4-7')][0]
FIOS = [k for k, it in NOME.items() if 'Fiac' in ascii_(it[0])]
MOVEIS = {N_BRACO, N_LING, N_GARRA, N_ALAV, N_LAM}
# alavanca da chave: gira no plano da placa (eixo z) na dobradiça do lado do OUT; 0 = deitada pela lâmina, ALAV_MAX = solta
_w = V.CHAVE['chave'][0] / 2
_hx, _tx = V.CH_XC - _w + 0.5, V.CH_XC + _w + 1.3
P_ALAV = [float(_hx - 0.15), float(V.CH_YF - 0.15), float(V.CH_ZM)]
ALAV_MAX = float(np.degrees(np.arctan(V.CHAVE['livre'] / (_tx - _hx))))
# lâmina: gira em torno de x na raiz (aproxima a flexão); 0 = livre, LAM_MAX = empurrada pelo gancho (garra fechada)
_a_lam = (V.LAM_PATAMAR[0] + V.LAM_PATAMAR[1]) / 2 - V.LAM_RAIZ
P_LAM = [float((V.LAM_X[0] + V.LAM_X[1]) / 2), float(V.LAM_Y0 + V.LAM_T / 2), float(V.LAM_RAIZ)]
LAM_MAX = float(np.degrees(np.arctan(V.LAM_S / _a_lam)))
CHAVE_MEC = {'u': float(V.GANCHO_U), 'patamar': float(V.LAM_PATAMAR[1] - V.Z_GANCHO_BAIXO), 's': float(V.LAM_S), 'a': float(_a_lam),
             'f': float(V.lamina_deslocamento(V.CH_ZM, 1.0)), 'folga': float(V.CH_FOLGA), 'livre': float(V.CHAVE['livre']),
             'amax': ALAV_MAX, 'lmax': LAM_MAX}


# ------------------------------------------------------------------ conferência do movimento (offline, mesma geometria)
def gira_y(m, ang, p):
    return m.translate([-p[0], 0, -p[2]]).rotate([0, ang, 0]).translate([p[0], 0, p[2]])


braco0 = NOME[N_BRACO][3]
garra0 = NOME[N_GARRA][3]
fixas = {k: it[3] for k, it in NOME.items() if k not in MOVEIS and not k.startswith('Fio') and 'Fiac' not in it[0]}
LIB = {(N_BRACO, N_SERVO)}         # o braço plástico encaixa no eixo estriado do servo
rel = []
ok_tudo = True


def res(ok, txt):
    global ok_tudo
    ok_tudo &= ok
    rel.append(f'- {"OK   " if ok else "FALHA"} | {txt}')


achou = []
for a in np.arange(A_TRAVA, A_SOLTA + 0.1, 5.0):
    b = gira_y(braco0, a - A_TRAVA, P_SERVO)
    lg = V.lingueta(CURSO * (np.sin(np.radians(a)) + np.sin(np.radians(V.ANG))) / (2 * np.sin(np.radians(V.ANG))))
    for k, f in fixas.items():
        for nm, mm in ((N_BRACO, b), (N_LING, lg)):
            if (nm, k) in LIB:
                continue
            x = (mm ^ f).volume()
            if x > TOL:
                achou.append(f'{a:+.0f}°: {nm} x {k} = {x:.2f} mm³')
res(not achou, 'servo de -25° a +25°: braço e lingueta contra todas as peças paradas' + ('' if not achou else ': ' + '; '.join(achou[:8])))
achou = []
lg_solta = V.lingueta(CURSO)
for gg in range(0, int(G_MAX) + 1, 3):
    mg = gira_y(garra0, gg, P_GARRA)
    for k, f in list(fixas.items()) + [(N_LING, lg_solta)]:
        x = (mg ^ f).volume()
        if x > TOL and not (k.startswith('Chave') and gg == 0):
            achou.append(f'{gg}°: garra x {k} = {x:.2f} mm³')
res(not achou, 'garra de 0° a 60° com a lingueta recuada' + ('' if not achou else ': ' + '; '.join(achou[:8])))
lg_trava = V.lingueta(0.0)
bate = [gg for gg in (0.5, 1, 1.5, 2, 2.5, 3, 5) if (gira_y(garra0, gg, P_GARRA) ^ lg_trava).volume() > TOL]
res(bool(bate) and bate[0] <= 3, f'travada: a garra bate na lingueta a {bate[0] if bate else "-"}° e não abre')
assert (gira_y(garra0, 30, P_GARRA) ^ V.garra(30.0)).volume() > 0.99 * garra0.volume(), 'sentido da garra'
alav0 = NOME[N_ALAV][3]


def gira_z(m, ang, p):
    return m.translate([-p[0], -p[1], 0]).rotate([0, 0, -ang]).translate([p[0], p[1], 0])


xs = [(gira_z(alav0, ALAV_MAX, P_ALAV) ^ NOME[k][3]).volume() for k in (N_CORPO, N_TAMPA, N_LING, N_LAM)]
res(max(xs) <= TOL, f'alavanca da chave solta ({ALAV_MAX:.0f}°, no plano da placa) não bate em nada; a lâmina livre fica a {V.CH_FOLGA:.1f} mm dela')

# caminhos de montagem (o contrario da desmontagem): cada submontagem sai pelo seu caminho sem bater
CAMINHO = [  # (nome, pecas que andam juntas, direcao, curso, contra o que ja esta montado)
    ('Power bank sai da base para cima (depois de tirar o adaptador do Qi da USB-C)', [N_PB], (0, 0, 1), 40, [N_BASE]),
    ('Semaforo sai das presilhas para cima', [N_SEM], (0, 0, 1), 25, [N_CORPO]),
    ('Chave sai das presilhas para cima', [N_CHAVE, N_ALAV], (0, 0, 1), 15, [N_CORPO, N_SEM, N_LAM]),
    ('Servo sai do berco para cima (com o braco)', [N_SERVO, N_BRACO], (0, 0, 1), 30, [N_CORPO, N_CHAVE, N_SEM]),
    ('Corpo sai da base (soltando as 4 presilhas da base)', [N_CORPO], (0, 0, 1), 80, [N_BASE, N_PB, N_QI]),
]


def anda(m, d, t):
    return m.translate([d[0] * t, d[1] * t, d[2] * t])


TRAVA_MM = 3.0      # lábio de presilha / nervura de pressão: encosta só nos primeiros mm e depois solta


LABIO_MM = 1.7     # penetracao maxima de um labio de presilha / nervura de pressao (ele flexiona e a peca passa)
fino_ok = {}


def caminho(mm, d, curso, contra):
    vols, finos = [], True
    for t in np.arange(0.25, curso + 0.1, 0.25):
        i = anda(mm, d, t) ^ contra
        v = i.volume()
        vols.append((t, v))
        if v > 0.05:
            for c in i.decompose():
                if c.volume() > 0.01:
                    bb = np.array(c.bounding_box())
                    if min(bb[3:] - bb[:3]) > LABIO_MM:
                        finos = False
    bate = [t for t, v in vols if v > 0.05]
    fino_ok['ult'] = finos
    return (max(v for _, v in vols), max(bate) if bate else 0.0)


for txt, mov, d, curso, contra in CAMINHO:
    pior, ate = caminho(uniao([NOME[k][3] for k in mov]), d, curso, uniao([NOME[k][3] for k in contra]))
    if pior <= 0.05:
        res(True, f'{txt}: livre em {curso} mm')
    elif ate <= TRAVA_MM or fino_ok['ult']:
        res(True, f'{txt}: só os lábios das presilhas / nervuras encostam (até {LABIO_MM} mm de aperto, eles flexionam) nos primeiros {ate:.1f} mm, depois sai livre')
    else:
        res(False, f'{txt}: bate {pior:.1f} mm³ até {ate:.1f} mm')
# expansor (como na mão): solta as 2 presilhas de trás, levanta a borda de trás girando na borda da frente (até 12°),
# puxa 2,5 mm para trás para sair de baixo dos 2 ganchos e levanta
contra_esp = uniao([NOME[k][3] for k in (N_CORPO, N_SEM, N_CHAVE)])
esp0 = NOME[N_ESP][3]
pv = (V.EXP_Y0, V.ZS + V.EXP_ASSENTO)


def gira_x(m, ang):
    return m.translate([0, -pv[0], -pv[1]]).rotate([ang, 0, 0]).translate([0, pv[0], pv[1]])


grossos = []
for a_ in np.arange(1.0, 12.1, 1.0):
    i_ = gira_x(esp0, a_) ^ contra_esp
    for c_ in i_.decompose():
        bb_ = np.array(c_.bounding_box())
        if c_.volume() > 0.05 and min(bb_[3:] - bb_[:3]) > LABIO_MM:
            grossos.append(a_)
inclinado = gira_x(esp0, 12.0)
p2, a2 = caminho(inclinado, (0, 1, 0), 2.5, contra_esp)
f2 = fino_ok['ult']
p3, a3 = caminho(anda(inclinado, (0, 1, 0), 2.5), (0, 0, 1), 25, contra_esp)
res(not grossos and (p2 <= 0.05 or f2) and p3 <= 0.05,
    'ESP32 + expansor sai como na mão: solta as presilhas de trás, levanta a borda de trás girando na da frente (12°), puxa 2,5 mm '
    'para trás (sai de baixo dos ganchos) e sobe livre; jumpers desligados antes'
    + ('' if not grossos else f' [bate de verdade em {grossos[:3]}°]') + ('' if p3 <= 0.05 else f' [sobe batendo {p3:.0f} mm³]'))
lg_s = V.lingueta(CURSO)
tp = uniao([NOME[N_TAMPA][3]])
pior, ate = caminho(tp + lg_s, (0, 0, 1), 45, uniao([NOME[N_CORPO][3], gira_y(braco0, A_SOLTA - A_TRAVA, P_SERVO)]))
res(pior <= 0.05 or ate <= TRAVA_MM or fino_ok['ult'], f'Tampa (com a lingueta, servo liberado) sai para cima: '
    + ('livre' if pior <= 0.05 else f'só os lábios das 4 presilhas encostam nos primeiros {ate:.1f} mm (eles flexionam), depois sai livre' if (ate <= TRAVA_MM or fino_ok['ult']) else f'bate até {ate:.1f} mm')
    + '; a garra fica por cima da tampa: abra a garra (ou tire o eixo de PLA) antes')
pior, ate = caminho(tp + V.lingueta(0.0), (0, 0, 1), 45, garra0)
res(ate > TRAVA_MM and not fino_ok['ult'], f'Com a garra fechada e o servo TRAVADO a tampa não sai: a lingueta está no entalhe do gancho (bate {pior:.0f} mm³)')
print('\n'.join(rel))


# ------------------------------------------------------------------ exporta
def to_tm(m):
    k = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts), process=True)
    t.merge_vertices()
    return t


def ref(nome, ponto, eixo, tipo):
    vv = np.asarray(NOME[nome][3].to_mesh().vert_properties)[:, :3]
    if tipo == 'slider':
        return [float(c) for c in vv.mean(axis=0)]
    e, p0 = np.array(eixo, float), np.array(ponto, float)
    r = vv - p0
    d = np.linalg.norm(r - np.outer(r @ e, e), axis=1)
    return [float(c) for c in vv[int(np.argmax(d))]]


pecas = []
for i, (grupo, nome, cor, m) in enumerate(itens, 1):
    n = ascii_(nome)
    arq = f'{i:02d}_{slug(nome)}.stl'
    to_tm(m).export(os.path.join(STL, arq))
    pecas.append({'nome': n, 'grupo': ascii_(grupo), 'arquivo': arq, 'cor': hexrgb(cor)})

juntas = {
    'Servo': dict(tipo='revolute', travavel=True, peca=N_BRACO, base=N_SERVO, ponto=P_SERVO, eixo=[0, 1, 0], min=0.0, max=A_SOLTA - A_TRAVA,
                  desc='Servo: 0 = -25 graus (TRAVADO) ... 50 = +25 graus (LIBERADO)'),
    'Lingueta': dict(tipo='slider', peca=N_LING, base=N_TAMPA, ponto=P_SERVO, eixo=[1, 0, 0], min=0.0, max=round(CURSO, 3),
                     desc='Lingueta: 0 = dentro do entalhe ... %.2f mm = recuada' % CURSO),
    'Garra': dict(tipo='revolute', peca=N_GARRA, base=N_CORPO, ponto=P_GARRA, eixo=[0, 1, 0], min=0.0, max=G_MAX,
                  desc='Garra: 0 = fechada ... 60 graus = aberta (so para cima)'),
    'Alavanca da chave': dict(tipo='revolute', peca=N_ALAV, base=N_CHAVE, ponto=P_ALAV, eixo=[0, 0, -1], min=0.0, max=ALAV_MAX,
                              desc='Alavanca da chave: 0 = deitada pela lamina (chave apertada) ... %.0f graus = solta' % ALAV_MAX),
    'Lamina da chave': dict(tipo='revolute', peca=N_LAM, base=N_CORPO, ponto=P_LAM, eixo=[-1, 0, 0], min=0.0, max=LAM_MAX,
                            desc='Lamina da chave: 0 = livre ... %.0f graus = empurrada pelo gancho (garra fechada)' % LAM_MAX),
    # travas e caminhos de montagem (0 = montado; puxe para ver a peca sair por onde ela entra)
    'Corpo (4 presilhas)': dict(tipo='slider', travavel=True, peca=N_CORPO, junto=[N_USB, N_EIXO], base=N_BASE, ponto=[90.0, 37.0, 15.5], eixo=[0, 0, 1], min=0.0, max=80.0,
                                desc='Corpo: 0 = preso na base pelas 4 presilhas ... 80 mm = fora'),
    'Tampa (4 presilhas)': dict(tipo='slider', travavel=True, peca=N_TAMPA, base=N_CORPO, ponto=[90.0, 37.0, 55.9], eixo=[0, 0, 1], min=0.0, max=45.0,
                                desc='Tampa: 0 = presilhas travadas ... 45 mm = fora (abra a garra antes)'),
    'Power bank (nervuras)': dict(tipo='slider', travavel=True, peca=N_PB, base=N_BASE, ponto=[88.0, 36.0, 0.0], eixo=[0, 0, 1], min=0.0, max=40.0,
                                  desc='Power bank: 0 = entre as nervuras ... 40 mm = fora'),
    'ESP32 (4 presilhas)': dict(tipo='slider', travavel=True, peca=N_ESP, junto=FIOS, base=N_CORPO, ponto=[80.0, 40.0, 26.0], eixo=[0, 0, 1], min=0.0, max=25.0,
                                desc='ESP32 + expansor: 0 = nos ganchos e presilhas ... 25 mm = fora (na real sai inclinado para tras)'),
    'Semaforo (2 presilhas)': dict(tipo='slider', travavel=True, peca=N_SEM, base=N_CORPO, ponto=[121.0, 6.0, 17.9], eixo=[0, 0, 1], min=0.0, max=25.0,
                                   desc='Semaforo: 0 = presilhas travadas ... 25 mm = fora'),
    'Chave (2 presilhas)': dict(tipo='slider', travavel=True, peca=N_CHAVE, base=N_CORPO, ponto=[115.0, 21.0, 30.7], eixo=[0, 0, 1], min=0.0, max=15.0,
                                desc='Chave: 0 = no pedestal ... 15 mm = fora'),
    'Servo (berco)': dict(tipo='slider', travavel=True, peca=N_SERVO, base=N_CORPO, ponto=[129.0, 50.0, 29.7], eixo=[0, 0, 1], min=0.0, max=30.0,
                          desc='Servo: 0 = orelhas no berco ... 30 mm = fora (leva o braco junto)'),
}
juntas['Servo']['desc'] = 'Servo (giro): 0 = -25 graus (TRAVADO) ... 50 = +25 graus (LIBERADO)'
for j in juntas.values():
    j['ref'] = ref(j['peca'], j['ponto'], j['eixo'], j['tipo'])
dados = {'pecas': pecas, 'juntas': juntas, 'fixa': N_BASE, 'fixa_junto': [N_QI], 'lamina': {'nome': 'Lamina da chave', 'valor': LAM_MAX}, 'grupos': sorted({p['grupo'] for p in pecas}),
         'ligacao': {'motor': 'Servo', 'movida': 'Lingueta', 'valor_motor': A_SOLTA - A_TRAVA, 'valor_movida': round(CURSO, 3)},
         'contato': [N_GARRA, N_LING], 'esconder_carcaca': [N_TAMPA, N_CORPO], 'transparentes': [N_TAMPA, N_CORPO, N_BASE]}

SIMULAR = r'''"""Tag&Go v4 - importa a montagem e cria as juntas para mexer no Fusion 360 como na peca real."""
import adsk.core, adsk.fusion, traceback, os, math

DADOS = __DADOS__
PASTA_STL = __PASTA__


def avisar(ui, msg):
    if globals().get('SILENCIOSO'):
        print(msg)
    else:
        ui.messageBox(msg)


def pintar(app, design, comp, rgb):
    try:
        lib = app.materialLibraries.itemByName('Fusion Appearance Library') or app.materialLibraries.itemByName('Fusion 360 Appearance Library')
        base = None
        for nm in ('Plastic - Matte (White)', 'Plastic - Glossy (White)', 'Paint - Enamel Glossy (White)'):
            base = lib.appearances.itemByName(nm)
            if base:
                break
        nome = 'TG %d %d %d' % tuple(rgb)
        ap = design.appearances.itemByName(nome)
        if not ap:
            ap = design.appearances.addByCopy(base, nome)
            for k in range(ap.appearanceProperties.count):
                cp = adsk.core.ColorProperty.cast(ap.appearanceProperties.item(k))
                if cp:
                    cp.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
        for col in (comp.meshBodies, comp.bRepBodies):
            for k in range(col.count):
                col.item(k).appearance = ap
    except Exception:
        pass


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        try:
            app.activeDocument.name = 'TagAndGo v4 - simulacao'
        except Exception:
            pass
        root = design.rootComponent
        I = adsk.core.Matrix3D.create()
        grupos = {}
        for gname in DADOS['grupos']:
            o = root.occurrences.addNewComponent(I)
            o.component.name = gname
            grupos[gname] = o
        occs, comps = {}, {}
        prog = ui.createProgressDialog()
        prog.show('Tag&Go v4', 'Importando %v de %m pecas...', 0, len(DADOS['pecas']))
        for i, p in enumerate(DADOS['pecas']):
            go = grupos[p['grupo']]
            o = go.component.occurrences.addNewComponent(I)
            c = o.component
            c.name = p['nome']
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            c.meshBodies.add(os.path.join(PASTA_STL, p['arquivo']), adsk.fusion.MeshUnits.MillimeterMeshUnit, bf)
            bf.finishEdit()
            occs[p['nome']] = o.createForAssemblyContext(go)
            comps[p['nome']] = (c, p['cor'])
            prog.progressValue = i + 1
            adsk.doEvents()
        prog.hide()

        avisos, feitas = [], []
        # contato real: converte para solido as pecas que encostam e liga a analise de contato
        for n in DADOS['contato']:
            try:
                c = comps[n][0]
                mb = c.meshBodies.item(0)
                ci = c.features.meshConvertFeatures.createInput([mb])
                ci.meshConvertMethodType = adsk.fusion.MeshConvertMethodTypes.FacetedMeshConvertMethodType
                c.features.meshConvertFeatures.add(ci)
                mb.isLightBulbOn = False
            except Exception:
                avisos.append('solido de ' + n + ': ' + traceback.format_exc().strip().splitlines()[-1])
        for n, (c, rgb) in comps.items():
            pintar(app, design, c, rgb)

        occs[DADOS['fixa']].isGrounded = True
        for n in DADOS.get('transparentes', []):      # carcaça transparente: dá para ver mecanismo e eletrônica
            try:
                occs[n].component.opacity = 0.25
            except Exception:
                pass

        def grupo_rigido(nomes):
            if len(nomes) < 2:
                return
            col = adsk.core.ObjectCollection.create()
            for n in nomes:
                col.add(occs[n])
            root.rigidGroups.add(col, False)
        usados = {DADOS['fixa']}
        grupo_rigido([DADOS['fixa']] + DADOS['fixa_junto'])
        usados.update(DADOS['fixa_junto'])
        for j in DADOS['juntas'].values():
            grupo_rigido([j['peca']] + j.get('junto', []))
            usados.add(j['peca'])
            usados.update(j.get('junto', []))
        sobra = [p['nome'] for p in DADOS['pecas'] if p['nome'] not in usados]
        if sobra:
            grupo_rigido([DADOS['fixa']] + sobra)

        sk = root.sketches.add(root.xYConstructionPlane)
        sk.name = 'Eixos das juntas'

        def pt(c):
            return adsk.core.Point3D.create(c[0] / 10.0, c[1] / 10.0, c[2] / 10.0)

        def centro(o):
            b = o.boundingBox
            return [(b.minPoint.x + b.maxPoint.x) * 5, (b.minPoint.y + b.maxPoint.y) * 5, (b.minPoint.z + b.maxPoint.z) * 5]

        def ponto_mundo(o, r):
            q = pt(r)
            q.transformBy(o.transform2)
            return [q.x * 10, q.y * 10, q.z * 10]

        def linha_em(occ, p0, p1, nome):
            c = occ.component
            sko = c.sketches.add(c.xYConstructionPlane)
            sko.name = nome
            return sko, sko.sketchCurves.sketchLines.addByTwoPoints(pt(p0), pt(p1)).createForAssemblyContext(occ)

        class _Par:
            def __init__(self, *a):
                self.a = a

            def deleteMe(self):
                for x in self.a:
                    x.deleteMe()

        def criar(nome, j, inv):
            s = -1.0 if inv else 1.0
            p0 = j['ponto']
            p1 = [p0[k] + 2 * s * j['eixo'][k] for k in range(3)]
            if j.get('travavel'):
                # junta normal (nao as-built) para poder TRAVAR: o servo ligado segura a posicao, como o real
                s1, l1 = linha_em(occs[j['peca']], p0, p1, 'eixo ' + nome)
                s2, l2 = linha_em(occs[j['base']], p0, p1, 'eixo ' + nome)
                ji = root.joints.createInput(adsk.fusion.JointGeometry.createByCurve(l1, adsk.fusion.JointKeyPointTypes.StartKeyPoint),
                                             adsk.fusion.JointGeometry.createByCurve(l2, adsk.fusion.JointKeyPointTypes.StartKeyPoint))
                if j['tipo'] == 'revolute':
                    ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
                else:
                    ji.setAsSliderJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
                jn = root.joints.add(ji)
                jn.name = nome
                return jn, _Par(s1, s2)
            linha = sk.sketchCurves.sketchLines.addByTwoPoints(pt(p0), pt(p1))
            geo = adsk.fusion.JointGeometry.createByCurve(linha, adsk.fusion.JointKeyPointTypes.StartKeyPoint)
            ji = root.asBuiltJoints.createInput(occs[j['peca']], occs[j['base']], geo)
            if j['tipo'] == 'revolute':
                ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
            else:
                ji.setAsSliderJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
            jn = root.asBuiltJoints.add(ji)
            jn.name = nome
            return jn, linha

        def mover(jn, tipo, v):
            m = jn.jointMotion
            if tipo == 'revolute':
                adsk.fusion.RevoluteJointMotion.cast(m).rotationValue = math.radians(v)
            else:
                adsk.fusion.SliderJointMotion.cast(m).slideValue = v / 10.0
            adsk.doEvents()

        def medir(jn, j):
            o = occs[j['peca']]
            c0, r0 = centro(o), ponto_mundo(o, j['ref'])
            mover(jn, j['tipo'], 10.0 if j['tipo'] == 'revolute' else 2.0)
            c1, r1 = centro(o), ponto_mundo(o, j['ref'])
            mover(jn, j['tipo'], 0.0)
            e = j['eixo']

            def ao_longo(a, b, origem):
                d = [b[k] - a[k] for k in range(3)]
                if j['tipo'] == 'revolute':
                    r = [origem[k] - j['ponto'][k] for k in range(3)]
                    esp = [e[1] * r[2] - e[2] * r[1], e[2] * r[0] - e[0] * r[2], e[0] * r[1] - e[1] * r[0]]
                else:
                    esp = e
                n = math.sqrt(sum(x * x for x in esp)) or 1
                return sum(d[k] * esp[k] for k in range(3)) / n
            m1, m2 = ao_longo(c0, c1, c0), ao_longo(r0, r1, j['ref'])
            return m1 if abs(m1) >= abs(m2) else m2

        jf = {}
        for nome, j in DADOS['juntas'].items():
            try:
                jn, linha = criar(nome, j, False)
                m = medir(jn, j)
                if m < -0.05:
                    jn.deleteMe()
                    linha.deleteMe()
                    jn, linha = criar(nome, j, True)
                    m = medir(jn, j)
                mot = jn.jointMotion
                lim = mot.rotationLimits if j['tipo'] == 'revolute' else mot.slideLimits
                f = math.radians(1) if j['tipo'] == 'revolute' else 0.1
                lim.isMinimumValueEnabled = True
                lim.minimumValue = j['min'] * f
                lim.isMaximumValueEnabled = True
                lim.maximumValue = j['max'] * f
                lim.isRestValueEnabled = False      # com 'rest' ligado, mexer numa junta devolve as outras para 0
                jf[nome] = jn
                feitas.append(j['desc'] + ('   [sentido conferido]' if m > 0.05 else '   [CONFERIR SENTIDO: %.2f mm]' % m))
            except Exception:
                avisos.append(nome + ': ' + traceback.format_exc().strip().splitlines()[-1])

        lg = DADOS['ligacao']
        try:
            mi = root.motionLinks.createInput(jf[lg['motor']], jf[lg['movida']])
            mi.valueOne = adsk.core.ValueInput.createByString('%g deg' % lg['valor_motor'])
            mi.valueTwo = adsk.core.ValueInput.createByString('%g mm' % lg['valor_movida'])
            ml = root.motionLinks.add(mi)
            ml.name = 'Servo empurra a lingueta'
            jl = DADOS['juntas'][lg['movida']]
            o = occs[jl['peca']]
            a = centro(o)
            mover(jf[lg['motor']], 'revolute', lg['valor_motor'])
            b = centro(o)
            if sum((b[k] - a[k]) * jl['eixo'][k] for k in range(3)) < 0:
                ml.isReversed = True
            mover(jf[lg['motor']], 'revolute', 0.0)
            feitas.append('Motion Link: servo 0 -> %g graus leva a lingueta 0 -> %g mm' % (lg['valor_motor'], lg['valor_movida']))
        except Exception:
            avisos.append('Motion Link: ' + traceback.format_exc().strip().splitlines()[-1])
        # servo ligado = travado (cadeado). Contato garra x lingueta conferido de verdade:
        try:
            def junta(n):
                for comp in design.allComponents:
                    for col in (comp.joints, comp.asBuiltJoints):
                        jj = col.itemByName(n)
                        if jj:
                            return jj
            js, jg = junta('Servo'), junta('Garra')
            g = adsk.fusion.RevoluteJointMotion.cast(jg.jointMotion)
            sv = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)

            def travar_servo():
                # servo em 0 (travado) ANTES do cadeado: se a garra empurrou o mecanismo, ele volta para o lugar
                js.isLocked = False
                adsk.doEvents()
                g.rotationValue = 0
                sv.rotationValue = 0
                adsk.doEvents()
                js.isLocked = True
                adsk.doEvents()

            def fechar_travas():                      # presilhas, berco e parafusos fechados (o Fusion guarda a junta no subconjunto)
                for comp in design.allComponents:
                    for k in range(comp.joints.count):
                        jj = comp.joints.item(k)
                        if jj.name != 'Servo':
                            jj.isLocked = True
                adsk.doEvents()
            fechar_travas()

            def bloqueia():
                g.rotationValue = 0
                adsk.doEvents()
                for a in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0):
                    g.rotationValue = math.radians(a)
                    adsk.doEvents()
                fim = math.degrees(g.rotationValue)
                g.rotationValue = 0
                adsk.doEvents()
                return fim
            fim = 99
            for tentativa in range(3):        # o Fusion as vezes so liga o contato na 2a vez
                for i in range(design.contactSets.count - 1, -1, -1):
                    design.contactSets.item(i).deleteMe()
                corpos = []
                for n in DADOS['contato']:
                    o = occs[n]
                    corpos.append(o.component.bRepBodies.item(0).createForAssemblyContext(o))
                cs = design.contactSets.add(corpos)
                cs.name = 'Garra x lingueta (trava real)'
                design.isContactAnalysisEnabled = True
                design.isContactSetAnalysis = True
                adsk.doEvents()
                travar_servo()
                fim = bloqueia()
                if fim < 3.0:
                    break
            travar_servo()
            fechar_travas()
            try:                         # garra fechada: o gancho empurra a lamina da chave
                jl = junta(DADOS['lamina']['nome'])
                rl = adsk.fusion.RevoluteJointMotion.cast(jl.jointMotion)
                rl.rotationLimits.isRestValueEnabled = False
                rl.rotationValue = math.radians(DADOS['lamina']['valor'])
                adsk.doEvents()
            except Exception:
                pass
            js.isLocked = False          # servo livre para girar com o mouse (TagAndGo_v4_TRAVAR prende de novo)
            adsk.doEvents()
            if fim < 3.0:
                feitas.append('Contato real conferido: com o servo travado a garra para em %.1f graus na lingueta' % fim)
            else:
                feitas.append('Contato real ligado: garra x lingueta (servo travado = a garra para na lingueta ao arrastar)')
            feitas.append('Servo LIVRE para girar com o mouse. Travas (presilhas, parafusos) fechadas: botao direito > Unlock para mexer.')
        except Exception:
            avisos.append('contato: ' + traceback.format_exc().strip().splitlines()[-1])
        app.activeViewport.fit()
        msg = 'Tag&Go v4 importado: %d pecas.\n\nJuntas (arraste a peca ou botao direito > Drive Joints):\n' % len(DADOS['pecas']) \
            + '\n'.join('- ' + d for d in feitas)
        if avisos:
            msg += '\n\nAvisos:\n' + '\n'.join(avisos)
        avisar(ui, msg)
    except Exception:
        avisar(ui, 'Erro:\n' + traceback.format_exc())
'''

MOTOR = r'''import adsk.core, adsk.fusion, traceback, math, time

ESCONDER = __ESCONDER__
CH = __CHAVE__
FPS = 30


def lamina_e_alavanca(g):
    """Garra (graus) -> lâmina (graus) e alavanca (graus): o gancho sobe CH['u'] * sen(g); no patamar a lâmina fica
    empurrada; na rampa volta; a lâmina deita a alavanca na microchave."""
    dz = CH['u'] * math.sin(math.radians(max(g, 0.0)))
    s = CH['s'] if dz <= CH['patamar'] else max(0.0, CH['s'] - (dz - CH['patamar']))
    lam = math.degrees(math.atan(s / CH['a']))
    empurra = min(CH['livre'], max(0.0, s * CH['f'] - CH['folga']))
    return lam, CH['amax'] * (1.0 - empurra / CH['livre'])
ROTEIRO = __ROTEIRO__     # (texto, segundos, {junta: valor}, esconder tampa/corpo?)
INICIO = __INICIO__       # pose antes de comecar


def avisar(ui, msg):
    if globals().get('SILENCIOSO'):
        print(msg)
    else:
        ui.messageBox(msg)


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    pd = None
    J, M = {}, {}
    casca = []

    def cadeado(sim, nomes=None):
        for n in (nomes if nomes is not None else list(J)):
            try:
                if hasattr(J[n], 'isLocked'):
                    J[n].isLocked = sim
            except Exception:
                pass

    def por(nome, v):
        m = M.get(nome)
        if m is None:
            return
        if getattr(J[nome], 'isLocked', False):
            return
        try:
            r = adsk.fusion.RevoluteJointMotion.cast(m)
            if r:
                r.rotationValue = math.radians(v)
            else:
                adsk.fusion.SliderJointMotion.cast(m).slideValue = v / 10.0
        except Exception:
            pass

    def ler(nome):
        m = M.get(nome)
        r = adsk.fusion.RevoluteJointMotion.cast(m)
        return math.degrees(r.rotationValue) if r else adsk.fusion.SliderJointMotion.cast(m).slideValue * 10.0

    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        nomes = set(INICIO) | {k for r in ROTEIRO for k in r[2]} | {'Alavanca da chave', 'Lamina da chave'}
        for n in nomes:
            for comp in design.allComponents:
                j = comp.joints.itemByName(n) or comp.asBuiltJoints.itemByName(n)
                if j:
                    J[n], M[n] = j, j.jointMotion
                    break
        if 'Garra' not in J or 'Servo' not in J:
            avisar(ui, 'Abra a aba criada pelo TagAndGo_v4_SIMULAR e rode de novo.')
            return
        casca = [o for o in design.rootComponent.allOccurrences if o.component.name in ESCONDER]
        for n in J:
            try:
                r = adsk.fusion.RevoluteJointMotion.cast(M[n])
                (r.rotationLimits if r else adsk.fusion.SliderJointMotion.cast(M[n]).slideLimits).isRestValueEnabled = False
            except Exception:
                pass
        atual = {n: ler(n) for n in J}

        def aplica(pose):
            for n, v in pose.items():
                por(n, v)
            adsk.doEvents()
            app.activeViewport.refresh()

        cadeado(False)
        aplica(INICIO)
        atual.update(INICIO)
        n_total = sum(int(r[1] * FPS) for r in ROTEIRO)
        pd = ui.createProgressDialog()
        pd.isCancelButtonShown = True
        pd.show('Tag&Go v4', ROTEIRO[0][0], 0, n_total)
        q = 0
        for txt, dur, alvo, esc in ROTEIRO:
            pd.message = txt
            for o in casca:
                o.isLightBulbOn = not esc
            ini = {n: atual.get(n, 0.0) for n in alvo}
            muda = [k for k in alvo if abs(alvo[k] - ini[k]) > 1e-6]
            cadeado(True, [k for k in J if k not in muda])
            cadeado(False, muda)
            n = max(1, int(dur * FPS))
            for i in range(1, n + 1):
                if pd.wasCancelled:
                    raise KeyboardInterrupt
                t = i / n
                e = t * t * (3 - 2 * t)
                pose = {k: ini[k] + (alvo[k] - ini[k]) * e for k in alvo}
                if 'Garra' in pose:
                    lam, alv = lamina_e_alavanca(pose['Garra'])
                    pose.setdefault('Lamina da chave', lam)
                    pose.setdefault('Alavanca da chave', alv)
                aplica(pose)
                q += 1
                pd.progressValue = q
                time.sleep(1.0 / FPS)
            atual.update(alvo)
        pd.hide()
    except KeyboardInterrupt:
        pass
    except Exception:
        avisar(ui, 'Erro:\\n' + traceback.format_exc())
    finally:
        try:
            if pd:
                pd.hide()
            for o in casca:
                o.isLightBulbOn = True
            cadeado(False)
            for n in J:
                por(n, 0.0)
            lam, alv = lamina_e_alavanca(0.0)
            por('Lamina da chave', lam)
            por('Alavanca da chave', alv)
            adsk.doEvents()
            cadeado(True, [k for k in J if k != 'Servo'])     # o servo fica livre para girar com o mouse
        except Exception:
            pass
'''

CICLO = [
    ('1/7  TRAVADO: roupa presa. LED vermelho.', 2.0, {'Servo': 0, 'Garra': 0}, False),
    ('2/7  Alguem puxa a garra: ela encosta na lingueta e nao abre.', 0.8, {'Servo': 0, 'Garra': 1.5}, False),
    ('2/7  ...e volta.', 0.6, {'Servo': 0, 'Garra': 0}, False),
    ('3/7  Pagamento aprovado. Olhando por dentro:', 1.2, {'Servo': 0, 'Garra': 0}, True),
    ('4/7  O servo gira -25 -> +25 graus e o pino recua a lingueta.', 3.0, {'Servo': 50, 'Garra': 0}, True),
    ('5/7  LIBERADO. LED verde. A garra abre e a alavanca da chave sobe.', 3.0, {'Servo': 50, 'Garra': 60}, False),
    ('6/7  A garra fecha de novo e aperta a chave.', 3.0, {'Servo': 50, 'Garra': 0}, False),
    ('7/7  O servo trava de novo. Pronto para a proxima peca.', 3.0, {'Servo': 0, 'Garra': 0}, True),
    ('Fim.', 1.0, {'Servo': 0, 'Garra': 0}, False),
]
EXPLODIDO = {'Corpo (4 presilhas)': 80, 'Tampa (4 presilhas)': 45, 'Power bank (nervuras)': 40, 'ESP32 (4 presilhas)': 25,
             'Semaforo (2 presilhas)': 25, 'Chave (2 presilhas)': 15, 'Servo (berco)': 30, 'Garra': 60, 'Servo': 50}
MONTAGEM = [
    ('Pecas separadas. Montagem na ordem do README da fabricacao.', 2.0, dict(EXPLODIDO), False),
    ('1  Base: power bank entra entre as nervuras.', 2.5, {'Power bank (nervuras)': 0}, False),
    ('2  Expansor + ESP32 entra por baixo dos 2 ganchos da frente e estala nas 2 presilhas de tras.', 2.5, {'ESP32 (4 presilhas)': 0}, False),
    ('3  Semaforo desce em pe contra a parede da frente (LEDs nos 3 furos): 2 presilhas.', 2.5, {'Semaforo (2 presilhas)': 0}, False),
    ('4  Chave deita no pedestal: 2 presilhas.', 2.5, {'Chave (2 presilhas)': 0}, False),
    ('5  Servo (em 90 = liberado, braco ja preso) desce no berco.', 2.5, {'Servo (berco)': 0}, False),
    ('7  Corpo desce na base: as 4 presilhas da base estalam por cima da prateleira.', 3.0, {'Corpo (4 presilhas)': 0}, False),
    ('9  Tampa desce com a lingueta no trilho: 4 presilhas nas janelas.', 3.0, {'Tampa (4 presilhas)': 0}, False),
    ('10 Garra fecha (eixo de PLA): o gancho empurra a lamina, que aperta a chave.', 2.5, {'Garra': 0}, False),
    ('11 Servo trava: a lingueta entra no entalhe do gancho. Pronto.', 2.5, {'Servo': 0}, False),
]


def motor(roteiro, inicio):
    return (MOTOR.replace('__ESCONDER__', json.dumps(dados['esconder_carcaca'])).replace('__ROTEIRO__', repr(roteiro))
            .replace('__INICIO__', repr(inicio)).replace('__CHAVE__', repr(CHAVE_MEC)))


def instalar(nome, codigo, desc):
    pasta = os.path.join(OUT, nome)
    os.makedirs(pasta, exist_ok=True)
    open(os.path.join(pasta, nome + '.py'), 'w', encoding='utf-8').write(codigo)
    with open(os.path.join(pasta, nome + '.manifest'), 'w') as f:
        json.dump({'autodeskProduct': 'Fusion360', 'type': 'script', 'author': 'Tag&Go', 'description': {'': desc},
                   'supportedOS': 'windows|mac', 'editEnabled': True}, f, indent=1)
    fs = os.path.join(os.environ.get('APPDATA', ''), 'Autodesk', 'Autodesk Fusion 360', 'API', 'Scripts')
    if os.path.isdir(fs):
        shutil.copytree(pasta, os.path.join(fs, nome), dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
        print('instalado no Fusion:', nome)


instalar('TagAndGo_v4_SIMULAR', SIMULAR.replace('__DADOS__', repr(json.loads(json.dumps(dados)))).replace('__PASTA__', json.dumps(os.path.abspath(STL))),
         'Tag&Go v4: importa a montagem e cria as juntas')
instalar('TagAndGo_v4_ANIMAR', '"""Tag&Go v4 - ciclo de uso."""\n' + motor(CICLO, {'Servo': 0, 'Garra': 0}),
         'Tag&Go v4: anima o ciclo de uso (rodar depois do SIMULAR)')
BOTAO = r"""import adsk.core, adsk.fusion, math, time, traceback

ALVO = __ALVO__     # 0 = travado (-25 graus), 50 = liberado (+25 graus)


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        d = adsk.fusion.Design.cast(app.activeProduct)
        js = None
        for c in d.allComponents:
            js = c.joints.itemByName('Servo') or c.asBuiltJoints.itemByName('Servo') or js
        if js is None:
            ui.messageBox('Abra a aba criada pelo TagAndGo_v4_SIMULAR e rode de novo.')
            return
        s = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)
        js.isLocked = False
        a0 = math.degrees(s.rotationValue)
        n = 30
        for i in range(1, n + 1):
            t = i / n
            s.rotationValue = math.radians(a0 + (ALVO - a0) * t * t * (3 - 2 * t))
            adsk.doEvents()
            app.activeViewport.refresh()
            time.sleep(1.0 / 30)
        js.isLocked = True
    except Exception:
        ui.messageBox('Erro:\n' + traceback.format_exc())
"""
instalar('TagAndGo_v4_LIBERAR', BOTAO.replace('__ALVO__', '50.0'), 'Tag&Go v4: servo vai para +25 graus (liberado) e trava ali')
instalar('TagAndGo_v4_TRAVAR', BOTAO.replace('__ALVO__', '0.0'), 'Tag&Go v4: servo volta para -25 graus (travado) e trava ali')
instalar('TagAndGo_v4_MONTAR', '"""Tag&Go v4 - montagem passo a passo."""\n' + motor(MONTAGEM, {}),
         'Tag&Go v4: anima a montagem peca a peca (rodar depois do SIMULAR)')
import fusion_ciclo_completo as FC
import fusion_montagem_passo as FMP
instalar('TagAndGo_v4_MONTAGEM_PASSO_A_PASSO', FMP.script(list(NOME), FIOS, CHAVE_MEC, dados['transparentes']),
         'Tag&Go v4: montagem peca a peca e jumper a jumper, com as instrucoes na tela (rodar depois do SIMULAR)')
FMP.markdown(list(NOME), FIOS, os.path.join(caminhos.FABRICACAO, 'MONTAGEM_PASSO_A_PASSO.md'))
instalar('TagAndGo_v4_CICLO_COMPLETO', FC.script(dados['esconder_carcaca'], CHAVE_MEC, dados['transparentes']),
         'Tag&Go v4: uso completo, do cadastro da peca a retirada da roupa (rodar depois do SIMULAR)')

open(os.path.join(OUT, 'LEIA-ME.md'), 'w', encoding='utf-8').write(f"""# v4 no Fusion 360 com movimento

O `TagAndGo_v4_montagem.step` da pasta de cima é a montagem para medir e conferir interferência. Esta pasta traz a mesma montagem **com as peças se mexendo como na realidade**.

## Como abrir

1. No Fusion, aperte **Shift+S**, escolha **TagAndGo_v4_SIMULAR** e clique em **Run**. Os scripts já ficam instalados neste computador pelo `4-ferramentas/fusion_v4.py`. Em outro computador, clique no **+** e escolha a pasta `TagAndGo_v4_SIMULAR`.
2. Ele monta as {len(pecas)} peças nos grupos do STEP (impressas, comprados, fiação, fixadores) e cria:
""" + ''.join(f"   - {j['desc']}\n" for j in juntas.values()) + f"""   - Motion Link: girar o servo leva a lingueta junto (o pino do braço empurra o garfo);
   - contato real entre garra e lingueta: com o servo travado, ao arrastar a garra ela para na lingueta.
3. **Mexer:** clique com o botão direito na junta (pasta *Joints*, dentro de cada grupo) e escolha **Drive Joints**, ou arraste a peça.
   - Juntas com **cadeado** (servo e todas as travas: corpo, tampa, power bank, ESP32, semáforo, chave e servo no berço) começam **fechadas**, como na peça montada. Para mexer: botão direito > **Unlock**, mexa, e **Lock** de novo.
   - Com tudo fechado e o servo travado, ao arrastar a garra ela para na lingueta (contato real).
   - Para desmontar na mão: destrave e puxe na ordem contrária da montagem (garra aberta, servo liberado, tampa, corpo, peças do corpo, power bank).
   - **Girar o servo sem mexer em cadeado:** Shift+S > **TagAndGo_v4_LIBERAR** (servo vai para +25°, lingueta recua) ou **TagAndGo_v4_TRAVAR** (volta para -25°). É o mesmo que o comando `l` / `t` do firmware.
4. **Uso completo (~50 s):** Shift+S > **TagAndGo_v4_CICLO_COMPLETO** > Run. Com textos na tela, LEDs acesos, tecido, QR da tampa e celular do cliente: etiqueta ligada, cadastro da peça no painel, vendedor fecha a garra na roupa, chave apertada e servo trava (vermelho), alguém tenta puxar a garra (ela para na lingueta), cliente lê o QR e paga (amarelo), servo libera (verde), cliente abre a garra e leva a roupa (verde piscando). Os estados e LEDs seguem o plano de software (`3-software/plano-desenvolvimento.md`). Tecido, celular, QR e luzes são só desenho e somem no fim.
   - Versão curta, só o mecanismo: **TagAndGo_v4_ANIMAR**.
5. **Montagem passo a passo (peça a peça e jumper a jumper, ~2 min):** Shift+S > **TagAndGo_v4_MONTAGEM_PASSO_A_PASSO** > Run. Começa só com a base e monta tudo com a instrução de cada etapa na tela. O mesmo roteiro em texto está em `2-fabricacao/MONTAGEM_PASSO_A_PASSO.md`. Versão rápida, sem fios: **TagAndGo_v4_MONTAR**.

O contato só segura quando a peça anda aos poucos (arrastando). Um salto grande digitado de uma vez atravessa, porque o Fusion teleporta a peça.

## Conferência do movimento (mesma geometria, fora do Fusion)

""" + '\n'.join(rel) + f"""

**{"Tudo certo." if ok_tudo else "HÁ FALHAS."}**

Gerado por `4-ferramentas/fusion_v4.py` a partir de `montagem_v4.conjunto()`.
""")
print('OK ->', OUT)

