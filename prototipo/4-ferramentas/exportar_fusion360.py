"""Exporta o protótipo Tag&Go COMPLETO (versão A: garra com dentes + servo + lingueta), montado,
com a carcaça P revisão 2 (PLA, peça única, Bambu), para abrir e simular no Fusion 360.

Segue a estrutura do produto (prototipo/ESTRUTURA_DO_PRODUTO.md): cada peça leva o código PT e vai
para o sistema dela (PT-100 a PT-500) dentro do Fusion.

Saída: prototipo/1-produto/PT-000_montagem_fusion360/
  stl/PT-xxx_nome.stl                 1 STL por peça, em mm, JÁ NA POSIÇÃO MONTADA (estado TRAVADO)
  TagAndGo_PT-000_montagem.3mf        tudo num arquivo só (cada peça um objeto, com cor)
  TagAndGo_SIMULAR/  script do Fusion: importa tudo, agrupa por sistema e cria as juntas
  VERIFICACAO_MOVIMENTO.md            resultado das checagens de colisão e de funcionamento
  LEIA-ME_FUSION.md

Estado exportado (= "travado"): servo 40°, lingueta avançada, garra fechada (0°), alavanca apertada.
A geometria vem dos mesmos módulos da maquete_v3 (maquete_v3_detalhada.py); as checagens de movimento
repetem as da maquete, agora com a carcaça P revisão 2.

Rodar (de dentro de prototipo/4-ferramentas):  python exportar_fusion360.py
Antes, gere a carcaça: python gerar_carcaca_bambu_v2_arredondada.py
"""
import json, os, re, shutil, unicodedata, zipfile
import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

import caminhos
import tagandgo_v2 as M
import tagandgo_v3 as C
import comprados_detalhados as K
import ligacoes as L
import chave as CH
import caixa_encaixe as E
import carcacas_lisas as CL
from tagandgo_v2 import cil, uniao
import braco_impresso as BI

V2 = caminhos.CARCACA_PLA_V2
OUT = caminhos.MONTAGEM_FUSION
STL_DIR = os.path.join(OUT, 'stl')
SCRIPT_DIR = os.path.join(OUT, 'TagAndGo_SIMULAR')
for velho in ('stl', 'TagAndGo_montagem_v2.3mf', 'LEIA-ME_FUSION.txt'):
    alvo = os.path.join(OUT, velho)
    if os.path.isdir(alvo):
        shutil.rmtree(alvo)
    elif os.path.isfile(alvo):
        os.remove(alvo)
os.makedirs(STL_DIR)
os.makedirs(SCRIPT_DIR, exist_ok=True)

P = C.P
TZ = C.H + M.CAMADAS_A * M.MDF                       # topo da tampa = 77,5 mm
PB = np.array(C.P_pt(M.SX, M.SY, M.Z_BRACO))         # eixo do servo (vertical, +Z)
PG = np.array(C.P_pt(M.A_GX, M.A_EIXO_Y, M.A_GZ0 + M.A_EIXO_DZ))   # eixo da garra (ao longo de Y)
PA, EIXO_AL = CH.A_pivo()                            # dobradiça da alavanca da chave (eixo X)
A_TRAVA, A_SOLTA = M.ANG_TRAVA, M.ANG_SOLTA
CURSO_LING = abs(M.ling_off(A_SOLTA) - M.ling_off(A_TRAVA))
G_MAX = 60.0
TOL = 0.05                                           # mm3: abaixo disso é toque de face, não colisão


def gira(m, ang, piv, eixo):
    e = [0, 0, 0]
    e['xyz'.index(eixo)] = ang
    return m.translate([-piv[0], -piv[1], -piv[2]]).rotate(e).translate(list(piv))


def de_stl(nome, desloc):
    t = trimesh.load(os.path.join(V2, nome))
    t.apply_translation(desloc)
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, dtype=np.float32),
                         tri_verts=np.asarray(t.faces, dtype=np.uint32)))


def v(a, b):
    return (a ^ b).volume()


# ------------------------------------------------------------------ geometria
T = M.MDF
caixa = de_stl('01_caixa_v2.stl', [-T, -T, -T])
tampa = de_stl('02_tampa_v2.stl', [-T, -T, C.H])
prat = de_stl('03_prateleira_v2.stl', [0.3, 0.3, C.Z_PRAT])

horn0 = uniao([P(m.translate([M.SX, M.SY, M.Z_BRACO])) for _, m in K.braco_plastico()])   # a 0°
biela0 = P(M.a_braco(0))


def horn(a):
    return gira(horn0, a, PB, 'z')


def braco(a):
    """A3c (PLA, direto no eixo do servo) + pino A3b colado: giram juntos."""
    return BI.a3c_posto(a) + P(M.a_braco_pino().rotate([0, 0, a]).translate([M.SX, M.SY, M.Z_BRACO]))


def biela(a):
    return gira(biela0, a, PB, 'z')


def lingueta(a):
    return P(M.a_lingueta(M.ling_off(a)))


def garra(g):
    return gira(P(M.a_garra()), -g, PG, 'y')


assert v(biela(A_TRAVA), P(M.a_braco(A_TRAVA))) > 0.99 * biela0.volume()
assert v(garra(60), P(M.a_garra_ang(60))) > 0.99 * P(M.a_garra()).volume()
alav_solta = uniao([m for _, m in CH.A_alavanca(False)])
alav_apert = uniao([m for _, m in CH.A_alavanca(True)])
assert v(gira(alav_solta, CH.ANG_A, PA, 'x'), alav_apert) > 0.95 * alav_apert.volume()

paraf_tampa = cil(0, 0, 0, 1.8, 5.5) + cil(0, 0, 1.7, 16.0, 3.0)   # M3 x 16, cabeça Ø5,5
parafusos = [paraf_tampa.rotate([180, 0, 0]).translate([px, py, TZ + 1.8 - 2.5])   # cabeça no rebaixo de 2,5 mm
             for *_, px, py in CL.PONTOS_TAMPA]

S1, S2, S3, S4, S5 = ('PT-100 Estrutura e fechamento', 'PT-200 Retencao', 'PT-300 Liberacao',
                      'PT-400 Indicacao', 'PT-500 Controle e energia')
FORA = 'Fora da fronteira'

# (código, nome, sistema, cor, [manifolds])
SERVO_SEM_EIXO = P(K.servo_sg90()[0][1] + K.servo_sg90()[1][1])
PECAS = [
    ('PT-111', 'Caixa PLA rev2 (PT-111+112)', S1, '#e5e7eb', [caixa]),
    ('PT-113', 'Prateleira PLA rev2', S1, '#93c5fd', [prat]),
    ('PT-114', 'Tampa PLA rev2', S1, '#f59e0b', [tampa]),
    ('PT-115', 'Parafusos M3x16 da tampa (4)', S1, '#9ca3af', parafusos),
    ('PT-131', 'Base do servo e trilho A1', S1, '#ea580c', [P(M.a_base_mecanismo())]),
    ('PT-132', 'Batentes do power bank C2 (5)', S1, '#a16207', [C.batentes_pb()]),
    ('PT-133', 'Pinos C9 da base do servo (4)', S1, '#22c55e', [E.pino_posto(x, y, C.ZS) for x, y in E.PINO_A1]),
    ('PT-133', 'Pinos C9 do suporte da chave (2)', S1, '#22c55e', [E.pino_posto(x, y, C.ZS) for x, y in E.PINO_CH]),
    ('PT-133', 'Pinos C9 e C14 do semaforo (3)', S1, '#22c55e', [E.pino_posto(x, y, TZ) for x, y in E.PINO_SEM[:2]] + [E.pino_semaforo_posto()]),
    ('PT-134', 'Pinos C14 do suporte do expansor (3)', S1, '#22c55e', [E.pino_aba_posto(x, y, C.ZS) for x, y in E.PINO_C7]),
    ('PT-135', 'Cunhas da dobradica C8 (2)', S1, '#dc2626', list(E.cunhas_dobradica())),
    ('PT-211', 'Garra com dentes A4', S2, '#db2777', [garra(0)]),
    ('PT-212', 'Dobradica A5', S2, '#be185d', [P(M.a_dobradica())]),
    ('PT-213', 'Eixo da garra A7', S2, '#9d174d', [P(M.a_eixo().translate([M.A_GX, M.A_EIXO_Y, M.A_GZ0 + M.A_EIXO_DZ]))]),
    ('PT-214', 'Travas do eixo C11', S2, '#16a34a', [E.trava_eixo_posta()]),
    ('PT-220', 'Lingueta A2 (colada)', S2, '#facc15', [lingueta(A_TRAVA)]),
    ('PT-311', 'Servo MG90S', S3, '#1d4ed8', [P(m) for _, m in K.servo_sg90()[:4]]),

    ('PT-311', 'Cabo do servo', S3, '#b45309', [m for _, m in L.servo_cabo()]),
    ('PT-312', 'Braco do servo A3c impresso (com pino A3b)', S3, '#0284c7', [braco(A_TRAVA)]),
    ('PT-411', 'Modulo semaforo LED', S4, '#0f172a', [m for _, m in L.semaforo(TZ + E.SEM_ALT)]),
    ('PT-412', 'Trilho do semaforo C10', S4, '#a16207', [E.suporte_semaforo()]),
    ('PT-511', 'ESP32 no expansor (PT-511+512)', S5, '#15803d', [m for _, m in K.esp32_expansor()]),
    ('PT-513', 'Suporte do expansor C7', S5, '#a16207', [C.suporte_expansor()]),
    ('PT-514', 'Chave fim de curso', S5, '#334155', [m for _, m in CH.A_estaticas()]),
    ('PT-514', 'Alavanca da chave', S5, '#94a3b8', [alav_apert]),
    ('PT-515', 'Suporte da chave C13', S5, '#a16207', [P(CH.suporte())]),
    ('PT-516', 'Capacitor 1000uF', S5, '#1e3a8a', [m for _, m in L.capacitor()]),
    ('PT-517', 'Jumpers da chave', S5, '#0891b2', [m for _, m in L.chave_a_fios()]),
    ('PT-517', 'Jumpers do semaforo', S5, '#7c3aed', [m for _, m in L.semaforo_fios(TZ + E.SEM_ALT)]),
    ('PT-521', 'Power bank ELG', S5, '#1f2937', [m for _, m in K.power_bank()]),
    ('PT-522', 'Receptor Qi', S5, '#475569', [m for _, m in K.receptor_qi()]),
    ('PT-523', 'Cabo USB', S5, '#374151', [m for _, m in L.cabo_usb()]),
    ('EXT', 'Base de carga Qi HyperX', FORA, '#111827', [m for _, m in K.base_qi()]),
]
NOMES = [p[1] for p in PECAS]
assert len(set(NOMES)) == len(NOMES)
U = {nome: uniao(ms) for _, nome, _, _, ms in PECAS}
MOVEIS = {'Garra com dentes A4', 'Lingueta A2 (colada)', 'Braco do servo A3c impresso (com pino A3b)',
          'Alavanca da chave'}
FIOS = {'Cabo do servo', 'Capacitor 1000uF', 'Jumpers da chave', 'Jumpers do semaforo', 'Cabo USB'}

# Encostos de projeto (iguais aos liberados na maquete_v3 + os da carcaça em PLA)
LIBERADO = {
    frozenset(p) for p in [
        ('Pinos C9 da base do servo (4)', 'Prateleira PLA rev2'),          # pino cônico entra com pressão
        ('Pinos C9 do suporte da chave (2)', 'Prateleira PLA rev2'),
        ('Pinos C14 do suporte do expansor (3)', 'Prateleira PLA rev2'),
        ('Pinos C9 e C14 do semaforo (3)', 'Tampa PLA rev2'),
        ('Parafusos M3x16 da tampa (4)', 'Caixa PLA rev2 (PT-111+112)'),   # rosca aberta no furo piloto 2,7
        ('Braco do servo A3c impresso (com pino A3b)', 'Servo MG90S'),   # braço plástico encaixado no eixo estriado (biela conferida à parte)
        ('Cabo USB', 'Prateleira PLA rev2'), ('Cabo USB', 'ESP32 no expansor (PT-511+512)'),
        ('Cabo USB', 'Power bank ELG'), ('Cabo do servo', 'ESP32 no expansor (PT-511+512)'),
        ('Cabo do servo', 'Servo MG90S'), ('Cabo do servo', 'Base do servo e trilho A1'),
        ('Capacitor 1000uF', 'ESP32 no expansor (PT-511+512)'),
        ('Jumpers do semaforo', 'ESP32 no expansor (PT-511+512)'), ('Jumpers do semaforo', 'Modulo semaforo LED'),
        ('Jumpers da chave', 'ESP32 no expansor (PT-511+512)'), ('Jumpers da chave', 'Chave fim de curso'),
    ]
}


def colide(a, b, ma, mb):
    if frozenset((a, b)) in LIBERADO or (a in FIOS and b in FIOS):
        return 0.0
    x = v(ma, mb)
    return x if x > TOL else 0.0


relatorio = []


def log(s=''):
    print(s)
    relatorio.append(s)


def resultado(ok, texto):
    log(f'- {"OK " if ok else "FALHA"} | {texto}')
    return ok


tudo_ok = True
log('# Verificação da montagem PT-000 (carcaça P rev. 2) para o Fusion 360')
log('')
log(f'Gerado por `4-ferramentas/exportar_fusion360.py`. Tolerância: {TOL} mm³ (abaixo disso é só toque de face).')
log('Encostos de projeto liberados: pinos cônicos com pressão, rosca do M3 no piloto, braço no eixo do servo, fios nos conectores.')
log('')

# 1) montagem parada (travada): todas as peças contra todas
log('## 1. Montagem travada: todas as peças contra todas')
achou = []
for i in range(len(NOMES)):
    for j in range(i + 1, len(NOMES)):
        a, b = NOMES[i], NOMES[j]
        x = colide(a, b, U[a], U[b])
        if x and not ({a, b} == {'Garra com dentes A4', 'Alavanca da chave'}):   # garra fechada aperta a alavanca (ver 3)
            achou.append(f'{a} x {b} = {x:.2f} mm³')
tudo_ok &= resultado(not achou, f'{len(NOMES)} peças, {len(NOMES) * (len(NOMES) - 1) // 2} pares conferidos'
                     + ('' if not achou else ': ' + '; '.join(achou)))

FIXAS = {n: U[n] for n in NOMES if n not in MOVEIS}

# 2) servo de 40° a 90°: braço plástico + biela + lingueta contra tudo que é fixo
log('')
log(f'## 2. Servo de {A_TRAVA:.0f}° a {A_SOLTA:.0f}° (braço, biela e lingueta contra as peças fixas e a garra fechada)')
achou = []
for a in range(int(A_TRAVA), int(A_SOLTA) + 1, 5):
    mov = {'Braco do servo A3c impresso (com pino A3b)': braco(a), 'Lingueta A2 (colada)': lingueta(a)}
    for mn, mm in mov.items():
        for fn, fm in list(FIXAS.items()) + [('Garra com dentes A4', U['Garra com dentes A4'])]:
            if mn == 'Lingueta A2 (colada)' and fn == 'Garra com dentes A4':
                continue          # é o travamento: conferido no item 4
            x = colide(mn, fn, mm, fm)
            if x:
                achou.append(f'{a}°: {mn} x {fn} = {x:.2f} mm³')
    x = v(braco(a), SERVO_SEM_EIXO)
    if x > TOL:
        achou.append(f'{a}°: braço x corpo/torre do servo = {x:.2f} mm³')
tudo_ok &= resultado(not achou, f'11 posições (passo de 5°), lingueta anda {CURSO_LING:.2f} mm'
                     + ('' if not achou else ': ' + '; '.join(achou[:12])))

# 3) garra de 0° a 60° (servo solto) contra tudo
log('')
log(f'## 3. Garra abrindo de 0° a {G_MAX:.0f}° com o servo em {A_SOLTA:.0f}° (solto)')
achou = []
fixas_g = dict(FIXAS)
fixas_g['Lingueta A2 (colada)'] = lingueta(A_SOLTA)
fixas_g['Braco do servo A3c impresso (com pino A3b)'] = braco(A_SOLTA)
for g in range(0, int(G_MAX) + 1, 3):
    mg = garra(g)
    for fn, fm in fixas_g.items():
        x = colide('Garra com dentes A4', fn, mg, fm)
        if x:
            achou.append(f'{g}°: garra x {fn} = {x:.2f} mm³')
tudo_ok &= resultado(not achou, '21 posições (passo de 3°)' + ('' if not achou else ': ' + '; '.join(achou[:12])))
ok_a = v(garra(0), alav_solta) > TOL and v(garra(0), alav_apert) <= TOL
tudo_ok &= resultado(ok_a, 'garra fechada alcança a alavanca solta e não invade a alavanca apertada (a chave detecta a garra)')
x = max(v(garra(g), alav_solta) for g in range(3, int(G_MAX) + 1, 3))
tudo_ok &= resultado(x <= TOL, 'garra de 3° a 60° não encosta na alavanca solta')

# 4) funcionamento: travado não abre, solto abre
log('')
log('## 4. Funcionamento da trava')
bloq = [g for g in (1, 2, 3, 5, 8, 12) if v(garra(g), lingueta(A_TRAVA)) > TOL]
tudo_ok &= resultado(bool(bloq) and bloq[0] <= 5,
                     f'TRAVADO (servo {A_TRAVA:.0f}°): a garra bate na lingueta já em {bloq[0] if bloq else "-"}° e não abre')
livre = max(v(garra(g), lingueta(A_SOLTA)) for g in range(0, int(G_MAX) + 1, 3))
tudo_ok &= resultado(livre <= TOL, f'SOLTO (servo {A_SOLTA:.0f}°): a garra abre de 0° a {G_MAX:.0f}° sem tocar a lingueta')
meio = (A_TRAVA + A_SOLTA) / 2
x = v(garra(3), lingueta(meio))
log(f'- info | no meio do curso ({meio:.0f}°) a garra a 3° {"ainda bate" if x > TOL else "já passa"} na lingueta')
log('')
log(f'**Resultado: {"TUDO OK" if tudo_ok else "HÁ FALHAS, ver acima"}**')


# ------------------------------------------------------------------ exporta
def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_')


def to_tm(m):
    k = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts), process=True)
    t.merge_vertices()
    return t


manifest = []
cena = trimesh.Scene()
for i, (cod, nome, sist, cor, ms) in enumerate(PECAS, 1):
    t = to_tm(U[nome])
    arq = f'{i:02d}_{cod}_{slug(nome)}.stl'
    t.export(os.path.join(STL_DIR, arq))
    rgb = [int(cor[k:k + 2], 16) for k in (1, 3, 5)]
    t.visual.face_colors = rgb + [255]
    rot = f'{cod} {nome}'
    cena.add_geometry(t, node_name=rot, geom_name=rot)
    manifest.append({'codigo': cod, 'nome': nome, 'sistema': sist, 'arquivo': arq, 'cor': rgb})
cena.export(os.path.join(OUT, 'TagAndGo_PT-000_montagem.3mf'))
print(f'{len(manifest)} STLs + 3MF exportados')

juntas = {
    'Servo (PT-311)': {'tipo': 'revolute', 'peca': ['Braco do servo A3c impresso (com pino A3b)'],
                       'base': 'Servo MG90S', 'ponto': [float(c) for c in PB], 'eixo': [0, 0, 1],
                       'min': 0.0, 'max': A_SOLTA - A_TRAVA,
                       'desc': f'Servo: 0 = {A_TRAVA:.0f} graus (TRAVADO) ... {A_SOLTA - A_TRAVA:.0f} = {A_SOLTA:.0f} graus (SOLTO)'},
    'Lingueta (PT-220)': {'tipo': 'slider', 'peca': ['Lingueta A2 (colada)'], 'base': 'Base do servo e trilho A1',
                          'ponto': [float(c) for c in PB], 'eixo': [0, 1, 0], 'min': 0.0, 'max': round(CURSO_LING, 3),
                          'desc': f'Lingueta: 0 = travada ... {CURSO_LING:.2f} mm = recuada'},
    'Garra (PT-211)': {'tipo': 'revolute', 'peca': ['Garra com dentes A4'], 'base': 'Dobradica A5',
                       'ponto': [float(c) for c in PG], 'eixo': [0, -1, 0], 'min': 0.0, 'max': G_MAX,
                       'desc': 'Garra: 0 = fechada ... 60 graus = aberta'},
    'Alavanca da chave (PT-514)': {'tipo': 'revolute', 'peca': ['Alavanca da chave'], 'base': 'Chave fim de curso',
                                   'ponto': [float(c) for c in PA], 'eixo': [float(np.sign(-CH.ANG_A)), 0, 0],
                                   'min': 0.0, 'max': round(abs(CH.ANG_A), 2),
                                   'desc': f'Alavanca: 0 = apertada pela garra ... {abs(CH.ANG_A):.1f} graus = solta'},
}

def ponto_ref(nome, j):
    """Vértice da peça móvel mais longe do eixo: usado no Fusion para conferir o sentido da junta."""
    k = U[nome].to_mesh()
    vv = np.asarray(k.vert_properties)[:, :3]
    if j['tipo'] == 'slider':
        return [float(c) for c in vv.mean(axis=0)]
    e, p0 = np.array(j['eixo'], float), np.array(j['ponto'], float)
    r = vv - p0
    d = np.linalg.norm(r - np.outer(r @ e, e), axis=1)
    return [float(c) for c in vv[int(np.argmax(d))]]


for jn_, j in juntas.items():
    j['ref'] = ponto_ref(j['peca'][0], j)
LIGACAO = {'motor': 'Servo (PT-311)', 'movida': 'Lingueta (PT-220)',
           'valor_motor': A_SOLTA - A_TRAVA, 'valor_movida': round(CURSO_LING, 3)}
SISTEMAS = [S1, S2, S3, S4, S5, FORA]
dados = {'pecas': manifest, 'juntas': juntas, 'fixa': 'Caixa PLA rev2 (PT-111+112)', 'sistemas': SISTEMAS,
         'ligacao': LIGACAO, 'contato': ['Garra com dentes A4', 'Lingueta A2 (colada)']}
json.dump(dados, open(os.path.join(OUT, 'pecas_e_juntas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ------------------------------------------------------------------ script do Fusion 360
FUSION = r'''"""Tag&Go PT-000 - importa a montagem e cria as juntas para simular no Fusion 360.

Como usar: Fusion 360 > UTILITIES > ADD-INS > Scripts and Add-Ins > aba Scripts > "+" > escolha ESTA pasta
(TagAndGo_SIMULAR) > selecione o script > Run.
A pasta "stl" precisa estar ao lado desta pasta, como veio no zip.
Monta um componente por sistema (PT-100 a PT-500) e, dentro dele, um componente por peca, com o codigo PT.
"""
import adsk.core, adsk.fusion, traceback, os, math

DADOS = __DADOS__
PASTA_STL_PROJETO = __PASTA_STL__


def avisar(ui, msg):
    """Mensagem na tela; quando rodado pela ponte de testes (SILENCIOSO), so imprime."""
    if globals().get('SILENCIOSO'):
        print(msg)
    else:
        ui.messageBox(msg)


def cor(app, design, comp, nome, rgb):
    """Pinta a peca (se a biblioteca de aparencias estiver disponivel; se falhar, segue sem cor)."""
    try:
        lib = None
        for nm in ('Fusion Appearance Library', 'Fusion 360 Appearance Library'):
            lib = app.materialLibraries.itemByName(nm)
            if lib:
                break
        base = None
        for nm in ('Plastic - Matte (White)', 'Plastic - Glossy (White)', 'Paint - Enamel Glossy (White)'):
            base = lib.appearances.itemByName(nm)
            if base:
                break
        ap = design.appearances.itemByName(nome)
        if not ap:
            ap = design.appearances.addByCopy(base, nome)
            for k in range(ap.appearanceProperties.count):
                cp = adsk.core.ColorProperty.cast(ap.appearanceProperties.item(k))
                if cp and cp.name in ('Color', 'Cor', 'Base Color'):
                    cp.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 0)
        for k in range(comp.meshBodies.count):
            comp.meshBodies.item(k).appearance = ap
    except Exception:
        pass


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        aqui = os.path.dirname(os.path.realpath(__file__))
        candidatas = [os.path.join(os.path.dirname(aqui), 'stl'), PASTA_STL_PROJETO]
        pasta_stl = next((c for c in candidatas if os.path.isdir(c)), None)
        if not pasta_stl:
            avisar(ui, 'Nao achei a pasta "stl". Procurei em:\n' + '\n'.join(candidatas))
            return
        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent
        try:
            doc = app.activeDocument
            doc.name = 'PT-000 Prototipo Tag&Go versao A'    # o componente raiz nao pode ser renomeado
        except Exception:
            pass
        ident = adsk.core.Matrix3D.create()

        sistemas = {}
        for s in DADOS['sistemas']:
            o = root.occurrences.addNewComponent(ident)
            o.component.name = s
            sistemas[s] = o

        occs = {}
        prog = ui.createProgressDialog()
        prog.show('Tag&Go PT-000', 'Importando %v de %m pecas...', 0, len(DADOS['pecas']))
        for i, p in enumerate(DADOS['pecas']):
            so = sistemas[p['sistema']]
            o = so.component.occurrences.addNewComponent(ident)
            comp = o.component
            comp.name = p['codigo'] + ' ' + p['nome']
            bf = comp.features.baseFeatures.add()
            bf.startEdit()
            comp.meshBodies.add(os.path.join(pasta_stl, p['arquivo']), adsk.fusion.MeshUnits.MillimeterMeshUnit, bf)
            bf.finishEdit()
            cor(app, design, comp, comp.name, p['cor'])
            occs[p['nome']] = o.createForAssemblyContext(so)      # referencia vista a partir da raiz
            prog.progressValue = i + 1
            adsk.doEvents()
        prog.hide()

        try:
            occs[DADOS['fixa']].isGrounded = True
        except Exception:
            sistemas[DADOS['sistemas'][0]].isGrounded = True

        sk = root.sketches.add(root.xYConstructionPlane)
        sk.name = 'Eixos das juntas'

        def pt(c):
            return adsk.core.Point3D.create(c[0] / 10.0, c[1] / 10.0, c[2] / 10.0)    # mm -> cm

        moveis, avisos, feitas = set(), [], []

        def ponto_mundo(occ, r):
            """Onde o ponto r (mm, posicao montada) esta agora, seguindo a peca."""
            q = adsk.core.Point3D.create(r[0] / 10.0, r[1] / 10.0, r[2] / 10.0)
            q.transformBy(occ.transform2)
            return [q.x * 10.0, q.y * 10.0, q.z * 10.0]

        def criar(nome, j, ao_contrario):
            p0 = j['ponto']
            sinal = -1.0 if ao_contrario else 1.0
            p1 = [p0[k] + 2.0 * sinal * j['eixo'][k] for k in range(3)]
            linha = sk.sketchCurves.sketchLines.addByTwoPoints(pt(p0), pt(p1))
            # o eixo Z da geometria fica AO LONGO da linha (o Fusion ignora a direcao custom com ponto)
            geo = adsk.fusion.JointGeometry.createByCurve(linha, adsk.fusion.JointKeyPointTypes.StartKeyPoint)
            ji = root.asBuiltJoints.createInput(occs[j['peca'][0]], occs[j['base']], geo)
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

        def centro(occ):
            """Centro da caixa envolvente da peca, em mm, no sistema da montagem."""
            b = occ.boundingBox
            return [(b.minPoint.x + b.maxPoint.x) * 5.0, (b.minPoint.y + b.maxPoint.y) * 5.0,
                    (b.minPoint.z + b.maxPoint.z) * 5.0]

        def medir(jn, j):
            """Gira/desliza um pouco e mede quanto a peca andou PARA O LADO CERTO (mm; negativo = ao contrario)."""
            occ = occs[j['peca'][0]]
            c0, r0 = centro(occ), ponto_mundo(occ, j['ref'])
            passo = 10.0 if j['tipo'] == 'revolute' else 2.0
            mover(jn, j['tipo'], passo)
            app.activeViewport.refresh()
            c1, r1 = centro(occ), ponto_mundo(occ, j['ref'])
            mover(jn, j['tipo'], 0.0)
            e = j['eixo']

            def ao_longo(a, b, origem):
                real = [b[k] - a[k] for k in range(3)]
                if j['tipo'] == 'revolute':
                    r = [origem[k] - j['ponto'][k] for k in range(3)]
                    esp = [e[1] * r[2] - e[2] * r[1], e[2] * r[0] - e[0] * r[2], e[0] * r[1] - e[1] * r[0]]
                else:
                    esp = list(e)
                n = math.sqrt(sum(x * x for x in esp)) or 1.0
                return sum(real[k] * esp[k] for k in range(3)) / n

            m1, m2 = ao_longo(c0, c1, c0), ao_longo(r0, r1, j['ref'])
            return m1 if abs(m1) >= abs(m2) else m2

        for j in DADOS['juntas'].values():                    # antes das juntas: prende o que nao se mexe
            moveis.update(j['peca'])
        col = adsk.core.ObjectCollection.create()             # tudo que nao se mexe fica preso a caixa
        for p in DADOS['pecas']:
            if p['nome'] not in moveis:
                col.add(occs[p['nome']])
        try:
            root.rigidGroups.add(col, False)
        except Exception:
            avisos.append('rigid group das pecas fixas: ' + traceback.format_exc().strip().splitlines()[-1])
        juntas_fusion = {}
        for nome, j in DADOS['juntas'].items():
            try:
                jn, linha = criar(nome, j, False)
                m = medir(jn, j)
                if m < -0.05:                         # Fusion escolheu o outro sentido: refaz invertido
                    jn.deleteMe()
                    linha.deleteMe()
                    jn, linha = criar(nome, j, True)
                    m = medir(jn, j)
                lim_ok = m > 0.05
                mot = jn.jointMotion
                lim = mot.rotationLimits if j['tipo'] == 'revolute' else mot.slideLimits
                f = math.radians(1) if j['tipo'] == 'revolute' else 0.1
                lim.isMinimumValueEnabled = True
                lim.minimumValue = j['min'] * f
                lim.isMaximumValueEnabled = True
                lim.maximumValue = j['max'] * f
                lim.isRestValueEnabled = True
                lim.restValue = 0.0
                juntas_fusion[nome] = jn
                feitas.append(j['desc'] + ('   [sentido conferido]' if lim_ok else '   [CONFERIR SENTIDO: andou %.2f mm]' % m))
            except Exception:
                avisos.append(nome + ': ' + traceback.format_exc().strip().splitlines()[-1])

        # Motion Link: o servo empurra a lingueta (como o pino do braco no garfo, na peca real)
        lg = DADOS['ligacao']
        try:
            j1, j2 = juntas_fusion[lg['motor']], juntas_fusion[lg['movida']]
            mi = root.motionLinks.createInput(j1, j2)
            mi.valueOne = adsk.core.ValueInput.createByString('%g deg' % lg['valor_motor'])
            mi.valueTwo = adsk.core.ValueInput.createByString('%g mm' % lg['valor_movida'])
            mi.isReversed = False
            ml = root.motionLinks.add(mi)
            ml.name = 'Servo empurra a lingueta'
            jl = DADOS['juntas'][lg['movida']]
            occ_l = occs[jl['peca'][0]]
            antes = centro(occ_l)
            mover(j1, 'revolute', lg['valor_motor'])
            app.activeViewport.refresh()
            depois = centro(occ_l)
            andou = sum((depois[k] - antes[k]) * jl['eixo'][k] for k in range(3))
            if andou < 0:
                ml.isReversed = True
            mover(j1, 'revolute', 0.0)
            feitas.append('Motion Link: servo 0 -> %g graus leva a lingueta 0 -> %g mm' % (lg['valor_motor'], lg['valor_movida']))
        except Exception:
            avisos.append('Motion Link servo -> lingueta: ' + traceback.format_exc().strip().splitlines()[-1])

        # Contato real: garra x lingueta. Converte as 2 malhas em solido (faceted) e liga a analise de contato:
        # com o servo travado, ao arrastar a garra ela PARA na lingueta, como na peca real.
        try:
            occ_c = []
            for nome_c in DADOS['contato']:
                o = occs[nome_c]
                comp = o.component
                mb = comp.meshBodies.item(0)
                mcf = comp.features.meshConvertFeatures
                try:
                    ci = mcf.createInput([mb])
                except Exception:
                    oc = adsk.core.ObjectCollection.create()
                    oc.add(mb)
                    ci = mcf.createInput(oc)
                ci.meshConvertMethodType = adsk.fusion.MeshConvertMethodTypes.FacetedMeshConvertMethodType
                mcf.add(ci)
                mb.isLightBulbOn = False
                cor(app, design, comp, comp.name, [p['cor'] for p in DADOS['pecas'] if p['nome'] == nome_c][0])
                for k in range(comp.bRepBodies.count):
                    try:
                        comp.bRepBodies.item(k).appearance = design.appearances.itemByName(comp.name)
                    except Exception:
                        pass
                occ_c.append(o)
            cs = design.contactSets.add(occ_c)
            cs.name = 'Garra x lingueta (trava real)'
            design.isContactAnalysisEnabled = True
            design.isContactSetAnalysis = True
            feitas.append('Contato real ligado: garra x lingueta (com o servo em 0 a garra nao abre ao arrastar)')
        except Exception:
            avisos.append('Contato garra x lingueta: ' + traceback.format_exc().strip().splitlines()[-1])


        app.activeViewport.fit()
        msg = 'Tag&Go PT-000 importado: %d pecas em %d sistemas.\n\nJuntas (botao direito > Drive Joints):\n' % (
            len(DADOS['pecas']), len(sistemas)) + '\n'.join('- ' + d for d in feitas)
        if avisos:
            msg += '\n\nNao consegui criar (crie na mao pelos eixos do sketch "Eixos das juntas"):\n' + '\n'.join(avisos)
        try:
            open(os.path.join(aqui, 'log_simular.txt'), 'w').write(msg)
        except Exception:
            pass
        avisar(ui, msg)
    except Exception:
        try:
            open(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'log_simular.txt'), 'w').write(traceback.format_exc())
        except Exception:
            pass
        avisar(ui, 'Erro:\n' + traceback.format_exc())
'''
open(os.path.join(SCRIPT_DIR, 'TagAndGo_SIMULAR.py'), 'w', encoding='utf-8').write(
    FUSION.replace('__DADOS__', json.dumps(dados, ensure_ascii=True, indent=1))
    .replace('__PASTA_STL__', json.dumps(os.path.abspath(STL_DIR))))
with open(os.path.join(SCRIPT_DIR, 'TagAndGo_SIMULAR.manifest'), 'w') as fm:
    json.dump({'autodeskProduct': 'Fusion360', 'type': 'script', 'author': 'Tag&Go',
               'description': {'': 'Importa a montagem Tag&Go PT-000 e cria as juntas'},
               'supportedOS': 'windows|mac', 'editEnabled': True}, fm, indent=1)

# ------------------------------------------------------------------ script 2: anima o ciclo inteiro
ANIMAR = r'''"""Tag&Go PT-000 - anima o ciclo inteiro de funcionamento no Fusion 360.

Rode DEPOIS do TagAndGo_SIMULAR, com a montagem aberta. Ele mexe as 4 juntas na ordem real de uso:
travado -> tentativa de abrir -> pagamento -> servo solta -> abre a garra -> fecha -> trava de novo.
Para parar no meio: Cancel na janelinha de progresso.
"""
import adsk.core, adsk.fusion, traceback, math, time, os

J = __JUNTAS__          # nome da junta no Fusion
EIXOS = __EIXOS__       # ponto (mm) e eixo de cada junta, para conferir o sentido
R_BIELA = __R__         # mm
A_TRAVA = __AT__        # graus do servo quando travado
LING_MAX = __LMAX__     # mm
ALAV_MAX = __AMAX__     # graus
VOLTAS = 2              # quantas vezes repete o ciclo
FPS = 30


def avisar(ui, msg):
    """Mensagem na tela; quando rodado pela ponte de testes (SILENCIOSO), so imprime."""
    if globals().get('SILENCIOSO'):
        print(msg)
    else:
        ui.messageBox(msg)

# (texto, duracao s, alvo {servo graus, garra graus}, esconder carcaca?)
ROTEIRO = [
    ('1/8  TRAVADO: roupa presa na garra. Semaforo VERMELHO.', 2.0, {'servo': 0, 'garra': 0}, False),
    ('2/8  Alguem tenta abrir a garra a forca...', 0.8, {'servo': 0, 'garra': 1}, False),   # 1 grau = encosta (0,24 mm); 2 ja atravessaria
    ('2/8  ...a garra bate na lingueta e NAO abre.', 0.8, {'servo': 0, 'garra': 0}, False),
    ('3/8  Pagamento aprovado no app. Olhando por dentro da caixa:', 1.5, {'servo': 0, 'garra': 0}, True),
    ('4/8  O servo gira 40 -> 90 graus e a biela recua a lingueta 4,6 mm.', 3.0, {'servo': 50, 'garra': 0}, True),
    ('5/8  SOLTO. Semaforo VERDE. Fechando a caixa de novo.', 1.5, {'servo': 50, 'garra': 0}, False),
    ('6/8  O funcionario abre a garra (a chave fim de curso solta) e tira a roupa.', 3.0, {'servo': 50, 'garra': 60}, False),
    ('7/8  Garra fechada de novo: ela aperta a alavanca e a chave avisa o ESP32.', 3.0, {'servo': 50, 'garra': 0}, False),
    ('8/8  O servo volta para 40 graus e a lingueta trava a garra. Pronto para a proxima.', 3.0, {'servo': 0, 'garra': 0}, True),
    ('Fim do ciclo.', 1.5, {'servo': 0, 'garra': 0}, False),
]


def achar_junta(root, nome):
    """O Fusion guarda cada junta no subconjunto comum das 2 pecas: procura em todos."""
    design = root.parentDesign
    for comp in design.allComponents:
        for col in (comp.asBuiltJoints, comp.joints):
            try:
                j = col.itemByName(nome)
                if j:
                    return j
            except Exception:
                pass
    return None


def ling(servo):                         # scotch yoke: mesmo calculo da maquete
    a = math.radians(A_TRAVA + servo)
    return max(0.0, min(LING_MAX, R_BIELA * (math.cos(math.radians(A_TRAVA)) - math.cos(a))))


def alav(garra):                         # a garra solta a alavanca nos primeiros graus
    return ALAV_MAX * max(0.0, min(1.0, garra / 6.0))


LOG = []


def log(*a):
    LOG.append(' '.join(str(x) for x in a))


def salvar_log():
    try:
        open(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'log_animar.txt'), 'w').write('\n'.join(LOG))
    except Exception:
        pass


def girar_em(ponto_mm, eixo, graus):
    """Matriz de rotacao em torno de um eixo que passa por ponto_mm (Fusion trabalha em cm)."""
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(graus), adsk.core.Vector3D.create(*eixo),
                    adsk.core.Point3D.create(ponto_mm[0] / 10.0, ponto_mm[1] / 10.0, ponto_mm[2] / 10.0))
    return m


def andar(eixo, mm):
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(eixo[0] * mm / 10.0, eixo[1] * mm / 10.0, eixo[2] * mm / 10.0)
    return m


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    pd = None
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            avisar(ui, 'Abra primeiro a montagem criada pelo TagAndGo_SIMULAR (a aba do desenho tem que estar ativa).')
            return
        root = design.rootComponent
        jt = {k: achar_junta(root, n) for k, n in J.items()}
        log('juntas achadas:', {k: (j.name if j else None) for k, j in jt.items()})
        if not jt.get('garra') or not jt.get('servo'):
            avisar(ui, 'Nao achei as juntas da montagem nesta aba:\n' + '\n'.join(J.values())
                          + '\n\nAbra a aba criada pelo TagAndGo_SIMULAR e rode de novo.')
            return

        # pecas que se mexem e onde estao agora (posicao montada = travada)
        occ = {k: j.occurrenceOne for k, j in jt.items() if j}
        T0 = {k: o.transform2.copy() for k, o in occ.items()}

        def centro(o):
            b = o.boundingBox
            return [(b.minPoint.x + b.maxPoint.x) * 5.0, (b.minPoint.y + b.maxPoint.y) * 5.0,
                    (b.minPoint.z + b.maxPoint.z) * 5.0]

        def por_junta(k, valor):
            m = jt[k].jointMotion
            if k == 'ling':
                adsk.fusion.SliderJointMotion.cast(m).slideValue = valor / 10.0
            else:
                adsk.fusion.RevoluteJointMotion.cast(m).rotationValue = math.radians(valor)

        def por_transform(k, valor):
            e = EIXOS[k]
            m = andar(e['eixo'], valor) if k == 'ling' else girar_em(e['ponto'], e['eixo'], valor)
            t = T0[k].copy()
            t.transformBy(m)
            occ[k].transform2 = t

        # 1) testa se mexer a junta move a peca de verdade; se nao, anima direto pela posicao da peca
        modo = 'junta'
        try:
            c0 = centro(occ['servo'])
            por_junta('servo', 20.0)
            adsk.doEvents()
            c1 = centro(occ['servo'])
            por_junta('servo', 0.0)
            adsk.doEvents()
            mov = math.sqrt(sum((c1[i] - c0[i]) ** 2 for i in range(3)))
            log('teste junta servo 20 graus: centro andou %.3f mm' % mov)
            if mov < 0.05:
                modo = 'posicao'
        except Exception:
            log('junta nao aceitou valor:', traceback.format_exc())
            modo = 'posicao'
        log('modo de animacao:', modo)

        def por(k, valor):
            if k not in occ:
                return
            try:
                if modo == 'junta':
                    if k == 'ling' and LINK:
                        return                      # o Motion Link ja move a lingueta junto com o servo
                    por_junta(k, valor)
                else:
                    por_transform(k, valor)
            except Exception:
                log('falhou', k, valor, traceback.format_exc().strip().splitlines()[-1])

        try:
            LINK = jt['ling'] is not None and len(list(jt['ling'].motionLinks)) > 0
        except Exception:
            LINK = False

        carcaca = [o for o in root.allOccurrences
                   if o.component.name.startswith(('PT-111', 'PT-114', 'PT-115'))]

        def carcaca_visivel(sim):
            for o in carcaca:
                try:
                    o.isLightBulbOn = sim
                except Exception:
                    pass

        def pose(sv, g):
            por('servo', sv)
            por('ling', ling(sv))
            por('garra', g)
            por('alav', alav(g))
            adsk.doEvents()
            app.activeViewport.refresh()

        total = sum(int(d * FPS) for _, d, _, _ in ROTEIRO) * VOLTAS
        pd = ui.createProgressDialog()
        pd.isCancelButtonShown = True
        pd.show('Tag&Go - ciclo de funcionamento', ROTEIRO[0][0], 0, total)
        sv, g, quadro = 0.0, 0.0, 0
        pose(sv, g)
        cancelou = False
        for volta in range(VOLTAS):
            for texto, dur, alvo, esconder in ROTEIRO:
                pd.message = texto + '   (volta %d de %d)' % (volta + 1, VOLTAS)
                carcaca_visivel(not esconder)
                s0, g0 = sv, g
                n = max(1, int(dur * FPS))
                for i in range(1, n + 1):
                    if pd.wasCancelled:
                        log('cancelou no quadro %d (%s)' % (quadro, texto))
                        cancelou = True
                        break
                    t = i / n
                    e = t * t * (3 - 2 * t)
                    sv = s0 + (alvo['servo'] - s0) * e
                    g = g0 + (alvo['garra'] - g0) * e
                    pose(sv, g)
                    quadro += 1
                    pd.progressValue = quadro
                    time.sleep(1.0 / FPS)
                if cancelou:
                    break
            if cancelou:
                break
        pd.hide()
        carcaca_visivel(True)
        pose(0, 0)
        if modo == 'posicao':
            for k, o in occ.items():
                try:
                    o.transform2 = T0[k]
                except Exception:
                    pass
        log('fim, cancelou=%s' % cancelou)
        salvar_log()
        avisar(ui, 'Ciclo terminado (%s).\nModo: %s.' % ('cancelado' if cancelou else 'completo',
                      'pelas juntas' if modo == 'junta' else 'movendo as pecas direto'))
    except Exception:
        log('ERRO', traceback.format_exc())
        salvar_log()
        try:
            if pd:
                pd.hide()
        except Exception:
            pass
        avisar(ui, 'Erro:\n' + traceback.format_exc())


def stop(context):
    pass
'''
ANIM_DIR = os.path.join(OUT, 'TagAndGo_ANIMAR')
os.makedirs(ANIM_DIR, exist_ok=True)
nomes_j = {'servo': 'Servo (PT-311)', 'ling': 'Lingueta (PT-220)', 'garra': 'Garra (PT-211)',
           'alav': 'Alavanca da chave (PT-514)'}
assert set(nomes_j.values()) == set(juntas)
open(os.path.join(ANIM_DIR, 'TagAndGo_ANIMAR.py'), 'w', encoding='utf-8').write(
    ANIMAR.replace('__JUNTAS__', json.dumps(nomes_j))
    .replace('__EIXOS__', json.dumps({k: {'ponto': juntas[n]['ponto'], 'eixo': juntas[n]['eixo'], 'tipo': juntas[n]['tipo']} for k, n in nomes_j.items()})).replace('__R__', repr(float(M.R_BIELA)))
    .replace('__AT__', repr(float(A_TRAVA))).replace('__LMAX__', repr(float(juntas['Lingueta (PT-220)']['max'])))
    .replace('__AMAX__', repr(float(juntas['Alavanca da chave (PT-514)']['max']))))
with open(os.path.join(ANIM_DIR, 'TagAndGo_ANIMAR.manifest'), 'w') as fm:
    json.dump({'autodeskProduct': 'Fusion360', 'type': 'script', 'author': 'Tag&Go',
               'description': {'': 'Anima o ciclo inteiro do Tag&Go (rodar depois do TagAndGo_SIMULAR)'},
               'supportedOS': 'windows|mac', 'editEnabled': True}, fm, indent=1)

# Instala os scripts na pasta de scripts do Fusion deste computador (aparecem sozinhos em "My Scripts")
fusion_scripts = os.path.join(os.environ.get('APPDATA', ''), 'Autodesk', 'Autodesk Fusion 360', 'API', 'Scripts')
if os.path.isdir(fusion_scripts):
    for pasta in (SCRIPT_DIR, ANIM_DIR):
        destino = os.path.join(fusion_scripts, os.path.basename(pasta))
        shutil.copytree(pasta, destino, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('__pycache__'))
        print('Script instalado no Fusion:', destino)

open(os.path.join(OUT, 'VERIFICACAO_MOVIMENTO.md'), 'w', encoding='utf-8').write('\n'.join(relatorio) + '\n')

lista = '\n'.join(f"| {p['codigo']} | {p['nome']} | {p['sistema']} | `stl/{p['arquivo']}` |" for p in manifest)
open(os.path.join(OUT, 'LEIA-ME_FUSION.md'), 'w', encoding='utf-8').write(f"""# PT-000 · Montagem completa para o Fusion 360

Protótipo Tag&Go versão A com a carcaça P revisão 2 (PLA, peça única, Bambu). São {len(manifest)} peças no formato real, já na posição montada, em milímetros. Os códigos PT seguem [`ESTRUTURA_DO_PRODUTO.md`](../../ESTRUTURA_DO_PRODUTO.md).

Estado exportado: **travado**, com o servo em {A_TRAVA:.0f}°, a lingueta avançada, a garra fechada e a alavanca da chave apertada.

## Como abrir

**Jeito 1, recomendado: script que monta e cria as juntas**

1. No Fusion 360, vá em UTILITIES > ADD-INS > Scripts and Add-Ins.
2. Na aba Scripts, clique em **+** e escolha a pasta `TagAndGo_SIMULAR`.
3. Selecione o script e clique em **Run**. Ele cria:
   - um componente por sistema (PT-100 a PT-500) e, dentro de cada um, uma peça com o código PT e a cor;
   - a caixa fixa (ground) e as peças paradas juntas num Rigid Group;
   - estas juntas, com limites:
""" + ''.join(f"     - {j['desc']}\n" for j in juntas.values()) + f"""4. Clique com o botão direito numa junta > **Drive Joints** ou **Animate Joint**.

**Ciclo inteiro animado:** com a montagem aberta, rode o script **TagAndGo_ANIMAR** (Shift+S > TagAndGo_ANIMAR > Run). Ele passa por: travado, tentativa de abrir à força, pagamento, servo solta (mostrando por dentro), garra abre, garra fecha e trava de novo, 2 vezes. Para parar, clique em Cancel na janela de progresso.

O braço plástico, o braço-biela A3 e o pino A3b vêm como **uma peça só (colados)**, centrada no eixo do servo. O script liga a lingueta ao servo com um **Motion Link**: ao girar o servo de 0 a {A_SOLTA - A_TRAVA:.0f}°, a lingueta anda de 0 a {CURSO_LING:.2f} mm sozinha. O script também confere o sentido de cada junta e refaz invertida a que o Fusion criar ao contrário. A peça real segue um scotch yoke (deslocamento = {M.R_BIELA:.1f} mm × (cos {A_TRAVA:.0f}° − cos ângulo)); o Motion Link é linear e se afasta disso no máximo 0,25 mm no meio do curso. O `TagAndGo_ANIMAR` usa o Motion Link.

**Jeito 2: arquivo único.** Insert > Insert Mesh > `TagAndGo_PT-000_montagem.3mf`. Vêm todas as peças com cor, mas sem juntas.

**Jeito 3: peça por peça.** Insert > Insert Mesh > qualquer STL da pasta `stl`. Todas estão no mesmo sistema de coordenadas, então caem no lugar certo.

## Eixos (mm, sistema da caixa: interior de 0 a 224 em X e de 0 a 86 em Y, piso interno em Z = 0)

| Junta | Ponto | Eixo |
|---|---|---|
| Servo | {tuple(round(float(c), 2) for c in PB)} | +Z |
| Garra | {tuple(round(float(c), 2) for c in PG)} | −Y (abrir é positivo) |
| Alavanca da chave | {tuple(round(float(c), 2) for c in PA)} | X |
| Lingueta | desliza em +Y | |

## Verificação

As mesmas checagens da maquete local, refeitas com a carcaça P revisão 2. O resultado está em [`VERIFICACAO_MOVIMENTO.md`](VERIFICACAO_MOVIMENTO.md): **{"tudo OK" if tudo_ok else "HÁ FALHAS"}**.

## Peças

| Código | Peça | Sistema | Arquivo |
|---|---|---|---|
{lista}

## Observações

- As peças são malha (mesh). Para medir ou furar no Fusion, selecione a peça > Mesh > Convert Mesh (Faceted).
- Fios e cabos estão na posição aproximada.
- A base de carga Qi está fora da fronteira do produto e entra só para mostrar onde a caixa apoia.
- O suporte da chave usa a altura padrão do código (C13 médio). Com o C13a, a chave fica 0,7 mm mais baixa.
- Tudo é gerado por `4-ferramentas/exportar_fusion360.py`. Antes de rodar, gere a carcaça com `gerar_carcaca_bambu_v2_arredondada.py`.
""")

# ZIP para levar para outro computador
zp = os.path.join(caminhos.PACOTES_ZIP, 'TagAndGo_PT-000_Fusion360.zip')
os.makedirs(caminhos.PACOTES_ZIP, exist_ok=True)
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for pasta, _, arqs in os.walk(OUT):
        for a in arqs:
            if a.endswith('.pyc'):
                continue
            f = os.path.join(pasta, a)
            z.write(f, os.path.join('PT-000_montagem_fusion360', os.path.relpath(f, OUT)))
print('ZIP:', zp, os.path.getsize(zp) // 1024, 'KB')
print('OK ->', os.path.abspath(OUT))
