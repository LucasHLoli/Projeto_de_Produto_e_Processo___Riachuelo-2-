"""Animação em HTML (Three.js) da v4: montagem peça a peça e jumper a jumper, e o ciclo de uso.

Usa a mesma geometria da montagem realista (montagem_v4.conjunto()) e o mesmo roteiro do Fusion
(fusion_montagem_passo.etapas). Gera 2-fabricacao/montagem/animacao_v4.html (abre em qualquer navegador).
Rodar (de dentro de prototipo/4-ferramentas): python animacao_html.py
"""
import base64, json, os, re
import numpy as np

import caminhos
import tagandgo_v4 as V
import montagem_v4 as MV
import fusion_montagem_passo as FMP


def ascii_(s):
    return re.sub(r'\s+', ' ', MV.ascii_(s)).strip()


def b64(a, tipo):
    return base64.b64encode(np.ascontiguousarray(a, dtype=tipo).tobytes()).decode()


def malha(m):
    k = m.to_mesh()
    return np.asarray(k.vert_properties)[:, :3], np.asarray(k.tri_verts)


# ------------------------------------------------------------------ itens (como no fusion_v4)
arv = MV.conjunto()
itens = {}          # nome -> [(sub, manifold, cor)]
braco_extra = []
for grupo, d in arv.items():
    for nome, subs in d.items():
        if nome == 'Servo MG90S':
            itens[nome] = [(s, m, c) for s, m, c in subs if not s.startswith('bra')]
            braco_extra += [(s, m, c) for s, m, c in subs if s.startswith('bra')]
        elif nome == 'Chave fim de curso YL-99':
            itens[nome] = [(s, m, c) for s, m, c in subs if not s.startswith('alavanca')]
            itens['Alavanca da chave'] = [(s, m, c) for s, m, c in subs if s.startswith('alavanca')]
        elif nome == 'Parafusos':
            braco_extra += list(subs)
        elif nome.startswith('V4-2 L'):
            itens[nome] = [(s, V.lamina_chave(0.0), c) for s, m, c in subs]        # lâmina livre; a junta empurra
        else:
            itens[nome] = list(subs)
k_braco = [n for n in itens if n.startswith('V4-6')][0]
itens['V4-6 Braco + braco plastico do servo'] = itens.pop(k_braco) + braco_extra
FIOS = list(arv['3 Fiação'].keys())
nomes = {ascii_(n): n for n in itens}
fios_a = [ascii_(n) for n in FIOS]


def no_de(n):
    a = ascii_(n)
    if a.startswith('V4-1') or a.startswith('Receptor Qi'):
        return 'base'
    if a.startswith('Power bank'):
        return 'pb'
    if a.startswith('V4-2 Corpo') or a.startswith('Capacitor') or a.startswith('Cabo USB') or a.startswith('V4-7'):
        return 'corpo'
    if a.startswith('V4-2 L'):
        return 'lamina'
    if a.startswith('ESP32') or a in fios_a:
        return 'esp'
    if a.startswith('Semaforo'):
        return 'sem'
    if a.startswith('Chave'):
        return 'chave'
    if a.startswith('Alavanca'):
        return 'alav'
    if a.startswith('Servo MG90S'):
        return 'servoB'
    if a.startswith('V4-6'):
        return 'servoR'
    if a.startswith('V4-3'):
        return 'tampa'
    if a.startswith('V4-5'):
        return 'ling'
    if a.startswith('V4-4'):
        return 'garra'
    raise KeyError(n)


dados_itens = []
for n, subs in itens.items():
    partes = []
    for s, m, c in subs:
        v, f = malha(m)
        if len(f) == 0:
            continue
        partes.append({'sub': s, 'cor': c, 'v': b64(v, '<f4'), 'f': b64(f, '<u4')})
    dados_itens.append({'nome': ascii_(n), 'rotulo': n, 'no': no_de(n), 'partes': partes,
                        'carcaca': ascii_(n).startswith(('V4-1', 'V4-2 Corpo', 'V4-3'))})

# ------------------------------------------------------------------ juntas (nós) e mecânica da chave
w = V.CHAVE['chave'][0] / 2
hx, tx = V.CH_XC - w + 0.5, V.CH_XC + w + 1.3
a_lam = (V.LAM_PATAMAR[0] + V.LAM_PATAMAR[1]) / 2 - V.LAM_RAIZ
NOS = {   # nó: (pai, tipo, ponto, eixo, nome da junta)
    'base': (None, 'fixo', None, None, None),
    'pb': ('base', 'slider', None, [0, 0, 1], 'Power bank (nervuras)'),
    'corpo': ('base', 'slider', None, [0, 0, 1], 'Corpo (4 presilhas)'),
    'lamina': ('corpo', 'rot', [float((V.LAM_X[0] + V.LAM_X[1]) / 2), float(V.LAM_Y0 + V.LAM_T / 2), float(V.LAM_RAIZ)], [-1, 0, 0], 'Lamina da chave'),
    'esp': ('corpo', 'slider', None, [0, 0, 1], 'ESP32 (4 presilhas)'),
    'sem': ('corpo', 'slider', None, [0, 0, 1], 'Semaforo (2 presilhas)'),
    'chave': ('corpo', 'slider', None, [0, 0, 1], 'Chave (2 presilhas)'),
    'alav': ('chave', 'rot', [float(hx - 0.15), float(V.CH_YF - 0.15), float(V.CH_ZM)], [0, 0, -1], 'Alavanca da chave'),
    'servoB': ('corpo', 'slider', None, [0, 0, 1], 'Servo (berco)'),
    'servoR': ('servoB', 'rot', [float(V.XS), 0.0, float(V.ZSV)], [0, 1, 0], 'Servo'),
    'tampa': ('corpo', 'slider', None, [0, 0, 1], 'Tampa (4 presilhas)'),
    'ling': ('tampa', 'lingueta', None, [1, 0, 0], None),
    'garra': ('corpo', 'rot', [float(V.XA), 0.0, float(V.ZA)], [0, 1, 0], 'Garra'),
}
CH = {'u': float(V.GANCHO_U), 'patamar': float(V.LAM_PATAMAR[1] - V.Z_GANCHO_BAIXO), 's': float(V.LAM_S), 'a': float(a_lam),
      'f': float(V.lamina_deslocamento(V.CH_ZM, 1.0)), 'folga': float(V.CH_FOLGA), 'livre': float(V.CHAVE['livre']),
      'amax': float(np.degrees(np.arctan(V.CHAVE['livre'] / (tx - hx)))), 'curso': float(V.CURSO), 'ang': float(V.ANG)}

# ------------------------------------------------------------------ roteiros
E_mont, oculto, inicio = FMP.etapas(list(nomes), fios_a)
USO = [
    dict(t='0  Etiqueta livre', l=['Servo liberado (+25°), garra aberta. LED verde piscando: livre no servidor.'], j={'Servo': 50, 'Garra': 60}, led='Gp', pano='fora', cam='geral', d=3.0),
    dict(t='1  Cadastro', l=['No painel do vendedor: TAG-01 -> Camisa de linho, R$ 129,90.', 'O vendedor estica a roupa na tampa, do lado da dobradiça da linha marcada.'], j={}, led='Gp', pano='entra', cam='garra', d=3.5),
    dict(t='2  Fecha a garra', l=['Os 4 dentes empurram o tecido para dentro dos furos da tampa.', 'O gancho desce, bate na rampa da lâmina e a lâmina deita a alavanca da chave.'], j={'Garra': 0}, led='Gp', cam='garra', d=3.5),
    dict(t='3  Trava', l=['Chave apertada: ESP32 avisa o servidor (travada). Meio segundo depois o servo vai a -25°', 'e a lingueta entra no entalhe do gancho. LED vermelho.'], j={'Servo': 0}, led='R', cam='mecanismo', transp=True, d=3.5),
    dict(t='4  Tentativa de furto', l=['Alguém puxa a garra: o gancho sobe ~2 mm e para na lingueta. Não abre.'], j={'Garra': 1.75}, led='R', cam='garra', d=2.0),
    dict(t='4  ...e solta', l=['Continua travada. Sem pagamento o servidor não libera.'], j={'Garra': 0}, led='R', cam='garra', d=1.5),
    dict(t='5  Pagamento pelo QR', l=['O cliente lê o QR da tampa no celular e paga (Pix simulado).', 'Servidor: paga. O ESP32 pega o comando na consulta seguinte (até 1 s). LED amarelo.'], j={}, led='Y', cam='geral', d=3.5),
    dict(t='6  Libera', l=['Servo vai a +25°: o pino do braço recua a lingueta 4,65 mm. LED verde.', 'Celular: "Pode retirar a peça".'], j={'Servo': 50}, led='G', cam='mecanismo', transp=True, d=3.5),
    dict(t='7  Abre a garra', l=['Os dentes saem dos furos e soltam o tecido. A chave solta: servidor recebe pino_removido.'], j={'Garra': 60}, led='G', cam='garra', d=3.5),
    dict(t='8  Leva a roupa', l=['O cliente tira a roupa. Servidor: livre. LED verde piscando.', 'Para carregar: etiqueta sobre a base Qi.'], j={}, led='Gp', pano='sai', cam='geral', d=3.5),
]
CAM = dict(FMP.CAMERAS)
CAM['mecanismo'] = ((140.0, 30.0, 36.0), (70.0, -105.0, 140.0))
CAM['garra'] = ((150.0, 30.0, 45.0), (20.0, -210.0, 210.0))
dados = {'itens': dados_itens, 'nos': NOS, 'ch': CH, 'montagem': E_mont, 'oculto': oculto, 'inicio': inicio, 'uso': USO, 'cameras': CAM,
         'tampa_topo': float(V.TT), 'garra_y': [float(V.GY - 14.2), float(V.GY + 14.2)], 'yi': float(V.YI + V.W),
         'x_pano': [float(V.X_LIMITE_PANO + 1), float(V.XA - 8)],
         'dim': f'{V.XI + 2 * V.W:.1f} × {V.YI + 2 * V.W:.1f} × {V.TT + V.FUNDO:.1f} mm'}

HTML = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'animacao_modelo.html'), encoding='utf-8').read()
saida = os.path.join(caminhos.FABRICACAO, 'montagem', 'animacao_v4.html')
open(saida, 'w', encoding='utf-8').write(HTML.replace('/*__DADOS__*/null', json.dumps(dados, ensure_ascii=False)))
print('ok ->', saida, round(os.path.getsize(saida) / 1e6, 2), 'MB')
