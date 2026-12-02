"""Script do Fusion 360 com o uso completo do Tag&Go v4, do cadastro da peça à retirada da roupa.

Roda na aba criada pelo TagAndGo_v4_SIMULAR e usa as mesmas juntas (Servo, Garra, Alavanca da chave; a lingueta
anda junto com o servo pelo Motion Link). O que não é peça (tecido, celular, QR, LEDs acesos, textos) é desenhado
com Custom Graphics e some no fim, sem mexer no modelo.

Etapas (iguais ao plano de software, prototipo/3-software/plano-desenvolvimento.md, seções 1, 4.5 e 7):
  0 liga: amarelo piscando (Wi-Fi) e verde piscando (livre)
  1 cadastro da peça no painel     2 vendedor fecha a garra na roupa     3 chave apertada: servo trava (vermelho)
  4 tentativa de furto: a garra para na lingueta     5 cliente lê o QR da tampa     6 pagamento aprovado (amarelo)
  7 servo libera (verde)     8 cliente abre a garra     9 cliente retira a roupa (verde piscando = livre)

Gerado por fusion_v4.py (função script()).
"""
import json

import numpy as np
import qrcode

import tagandgo_v4 as V
import montagem_v4 as MV

URL = 'http://192.168.43.10:5000/pagar/TAG-01'       # mesmo formato do plano de software (IP do notebook)
PRODUTO = ('Camisa de linho manga curta', 'Tam. M  |  azul', 'R$ 129,90')

E = {'tampa': False}
ETAPAS = [
    # t: título; sub: linhas do texto; d: segundos; servo/garra: alvo (None = fica); led: R, Y, G, Yp, Gp (p = pisca)
    # dentro: esconde tampa e corpo; pano: fora/entra/preso/sai; cel: fora/qr/sai; tela: linhas da tela do celular
    dict(t='0  Etiqueta ligada', sub=['Saiu da base de carga (Qi por baixo da base).', 'Conecta no Wi-Fi: amarelo piscando. Servo vai para liberado.'],
         d=3.0, servo=50, led='Yp', estado='sem Wi-Fi', cam='geral', pano='fora', cel='fora'),
    dict(t='0  Etiqueta livre', sub=['Wi-Fi ok, servidor responde: verde piscando.', 'Servo liberado (+25 graus): a garra abre livre.'],
         d=2.5, garra=60, led='Gp', estado='livre', cam='geral'),
    dict(t='1  Cadastro da peça', sub=['No painel do vendedor (notebook):', 'TAG-01  ->  ' + PRODUTO[0] + ', ' + PRODUTO[2] + '.'],
         d=3.5, led='Gp', estado='livre', cam='geral', painel=True),
    dict(t='1  O vendedor estica a roupa na tampa', sub=['O tecido fica do lado da dobradiça da linha marcada na tampa', '(sem cobrir o furo do gancho).'],
         d=3.0, led='Gp', estado='livre', cam='garra', pano='entra'),
    dict(t='2  O vendedor fecha a garra', sub=['Os 4 dentes empurram o tecido para dentro dos furos da tampa.', 'O gancho desce, bate na rampa da lâmina e a empurra contra a alavanca da chave.'],
         d=3.5, garra=0, led='Gp', estado='livre', cam='garra', pano='preso'),
    dict(t='3  Chave apertada: a etiqueta trava', sub=['O gancho empurrou a lâmina, que deitou a alavanca da chave.', 'ESP32 -> servidor: travada. Meio segundo depois o servo gira para -25 graus e a lingueta entra no gancho.'],
         d=3.5, servo=0, led='R', estado='travada', cam='mecanismo', dentro=True),
    dict(t='3  Travada', sub=['LED vermelho fixo. O servo fica parado segurando a lingueta.'],
         d=2.0, led='R', estado='travada', cam='garra'),
    dict(t='4  Alguém tenta puxar a garra', sub=['O gancho sobe ~2 mm e para na lingueta: a garra não abre.',
                                              'O esforço vai garra -> gancho -> lingueta -> tampa -> presilhas -> corpo.'],
         d=2.0, garra=1.75, led='R', estado='travada', cam='garra', puxao=True),
    dict(t='4  ...e solta', sub=['Nada mudou: continua travada e o servidor não libera sem pagamento.'],
         d=1.5, garra=0, led='R', estado='travada', cam='garra'),
    dict(t='5  O cliente aponta a câmera para o QR da tampa', sub=['O celular abre a página de pagamento da TAG-01', '(' + URL + ').'],
         d=3.5, led='R', estado='travada', cam='qr', cel='qr', tela=['Tag&Go  |  TAG-01', PRODUTO[0][:15], PRODUTO[0][16:] + '  ' + PRODUTO[1][-4:], PRODUTO[2], '[ Pagar com Pix ]']),
    dict(t='5  Pagamento (simulado)', sub=['O cliente confirma o Pix na página.'],
         d=2.5, led='R', estado='travada', cam='qr', tela=['Tag&Go  |  TAG-01', 'Pix', 'Confirmando...', PRODUTO[2], '']),
    dict(t='6  Pagamento aprovado', sub=['Servidor: estado paga e comando "liberar" pendente.', 'O ESP32 pega o comando na consulta seguinte (até 1 s): amarelo fixo.'],
         d=3.0, led='Y', estado='paga', cam='qr', tela=['Pagamento', 'aprovado', 'Liberando a', 'etiqueta...', '']),
    dict(t='7  O servo libera', sub=['Servo gira para +25 graus: o pino do braço recua a lingueta 4,65 mm.', 'ESP32 confirma: estado liberada, verde fixo. Celular: "Pode retirar a peça".'],
         d=3.5, servo=50, led='G', estado='liberada', cam='mecanismo', dentro=True, cel='sai', tela=['Pode retirar', 'a peça', '', PRODUTO[2] + '  Pix', 'Comprovante']),
    dict(t='7  Liberada', sub=['O servo fica em +25 graus até a garra abrir e fechar de novo.'],
         d=2.0, led='G', estado='liberada', cam='garra'),
    dict(t='8  O cliente abre a garra', sub=['Os dentes saem dos furos e soltam o tecido.', 'A chave solta: ESP32 -> servidor: pino_presente = false.'],
         d=3.5, garra=60, led='G', estado='liberada', cam='garra', pano='preso'),
    dict(t='9  O cliente leva a roupa', sub=['Servidor: estado livre (pino_removido). Verde piscando.', 'A etiqueta fica no caixa para a próxima peça.'],
         d=3.5, led='Gp', estado='livre', cam='geral', pano='sai'),
    dict(t='Fim do ciclo', sub=['Para recarregar: etiqueta sobre a base Qi (o receptor fica no fundo da base).'],
         d=3.0, led='Gp', estado='livre', cam='geral'),
]

CAMERAS = {   # (alvo, olho) em mm
    'geral': ((110.0, 40.0, 35.0), (-80.0, -290.0, 280.0)),
    'garra': ((150.0, 28.0, 50.0), (55.0, -150.0, 160.0)),
    'mecanismo': ((140.0, 30.0, 36.0), (70.0, -105.0, 140.0)),
    'qr': ((70.0, 38.0, 70.0), (-60.0, -250.0, 250.0)),
}


def dados(esconder, chave_mec, transparentes):
    leds = {}
    for n, m, c in MV.semaforo():
        if n.startswith('LED'):
            b = np.array(m.bounding_box())
            leds[n[-1]] = [float((b[0] + b[3]) / 2), -1.0, float((b[2] + b[5]) / 2)]
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(URL)
    q.make(fit=True)
    mat = [''.join('1' if v else '0' for v in lin) for lin in q.get_matrix()]
    return {
        'etapas': ETAPAS, 'cameras': CAMERAS, 'leds': leds, 'qr': mat, 'qr_caixa': list(V.QR), 'esconder': esconder,
        'ch': chave_mec, 'TT': float(V.TT), 'GZ0': float(V.GZ0), 'XA': float(V.XA), 'ZA': float(V.ZA), 'GY': float(V.GY),
        'dentes': [float(u) for u in V.DENTES_U], 'dente_meia': float(V.DENTE_U / 2), 'dente_v': float(V.DENTE_V / 2),
        'dente_fundo': float(V.DENTE_FUNDO), 'folga_pano': float(V.FOLGA_PANO), 'x_limite': float(V.X_LIMITE_PANO),
        'x_garra_ponta': float(V.XA - V.GANCHO_U - 6), 'yi': float(V.YI + V.W), 'transparentes': transparentes,
    }


def script(esconder, chave_mec, transparentes):
    return MODELO.replace('__DADOS__', repr(json.loads(json.dumps(dados(esconder, chave_mec, transparentes)))))


MODELO = r'''"""Tag&Go v4 - simulacao completa do uso (rodar depois do TagAndGo_v4_SIMULAR, na mesma aba)."""
import adsk.core, adsk.fusion, traceback, math, time

D = __DADOS__
FPS = 15
PANO_ESP = 0.7          # espessura do tecido (mm)
COR_PANO = (20, 62, 150)


def avisar(ui, msg):
    if globals().get('SILENCIOSO'):
        print(msg)
    else:
        ui.messageBox(msg)


def cor(r, g, b, a=255):
    return adsk.core.Color.create(int(r), int(g), int(b), int(a))


def solida(rgb, a=255):
    return adsk.fusion.CustomGraphicsSolidColorEffect.create(cor(rgb[0], rgb[1], rgb[2], a))


def material(rgb, brilho=False, opac=1.0):
    c = cor(*rgb)
    try:
        return adsk.fusion.CustomGraphicsBasicMaterialColorEffect.create(c, c, cor(60, 60, 60), c if brilho else cor(0, 0, 0), 10.0, opac)
    except Exception:
        return solida(rgb, int(255 * opac))


def lamina_e_alavanca(g):
    """Garra (graus) -> lâmina e alavanca da chave (graus), pela geometria do came da lâmina."""
    CH = D['ch']
    dz = CH['u'] * math.sin(math.radians(max(g, 0.0)))
    s = CH['s'] if dz <= CH['patamar'] else max(0.0, CH['s'] - (dz - CH['patamar']))
    lam = math.degrees(math.atan(s / CH['a']))
    empurra = min(CH['livre'], max(0.0, s * CH['f'] - CH['folga']))
    return lam, CH['amax'] * (1.0 - empurra / CH['livre'])


def suave(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def mistura(a, b, e):
    return [a[k] + (b[k] - a[k]) * e for k in range(len(a))]


class Desenho:
    """Custom Graphics: malhas (mm) com normais por vértice e textos."""

    def __init__(self, raiz):
        self.g = raiz.customGraphicsGroups.add()

    def malha(self, verts, tris, efeito, normais=None):
        coords = []
        for v in verts:
            coords += [v[0] / 10.0, v[1] / 10.0, v[2] / 10.0]
        idx = []
        for t in tris:
            idx += [t[0], t[1], t[2]]
        if normais is None:
            normais = [0.0, 0.0, 1.0]
            nidx = [0] * len(idx)
        else:
            nidx = idx
        m = self.g.addMesh(adsk.fusion.CustomGraphicsCoordinates.create(coords), idx, normais, nidx)
        m.color = efeito
        try:
            m.cullMode = adsk.fusion.CustomGraphicsCullModes.CustomGraphicsCullNone     # tecido visto dos dois lados
        except Exception:
            pass
        return m

    def caixa(self, x0, y0, z0, x1, y1, z1, efeito):
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
        nv, nn, ni = [], [], []
        for a, b, c in f:
            p, q, r = v[a], v[b], v[c]
            u = [q[k] - p[k] for k in range(3)]
            w = [r[k] - p[k] for k in range(3)]
            n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
            s = math.sqrt(sum(x * x for x in n)) or 1.0
            nn += [n[0] / s, n[1] / s, n[2] / s]
            k = len(nv)
            nv += [p, q, r]
            ni.append((k, k + 1, k + 2))
        coords = []
        for p in nv:
            coords += [p[0] / 10.0, p[1] / 10.0, p[2] / 10.0]
        idx = [i for t in ni for i in t]
        nidx = [i // 3 for i in range(len(idx))]
        m = self.g.addMesh(adsk.fusion.CustomGraphicsCoordinates.create(coords), idx, nn, nidx)
        m.color = efeito
        return m

    def esfera(self, c, r, efeito, n=14):
        verts, norms, tris = [], [], []
        for i in range(n + 1):
            th = math.pi * i / n
            for j in range(2 * n):
                ph = math.pi * j / n
                d = (math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
                verts.append((c[0] + r * d[0], c[1] + r * d[1], c[2] + r * d[2]))
                norms += list(d)
        for i in range(n):
            for j in range(2 * n):
                a, b = i * 2 * n + j, i * 2 * n + (j + 1) % (2 * n)
                tris += [(a, a + 2 * n, b), (b, a + 2 * n, b + 2 * n)]
        return self.malha(verts, tris, efeito, norms)

    def texto(self, s, alt_mm, x, y, z, rgb=(20, 20, 20)):
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(x / 10.0, y / 10.0, z / 10.0)
        t = self.g.addText(s, 'Arial', alt_mm / 10.0, m)
        t.color = solida(rgb)
        return t

    def tela(self, s, px, py, tam, rgb=(20, 20, 20), negrito=False):
        """Texto preso no canto de cima à esquerda da tela (px, py em pixels)."""
        t = self.g.addText(s, 'Arial', 1.0, adsk.core.Matrix3D.create())
        t.color = solida(rgb)
        try:
            t.isBold = negrito
        except Exception:
            pass
        t.viewPlacement = adsk.fusion.CustomGraphicsViewPlacement.create(
            adsk.core.Point3D.create(0, 0, 0), adsk.fusion.ViewCorners.upperLeftViewCorner, adsk.core.Point2D.create(px, py))
        t.viewScale = adsk.fusion.CustomGraphicsViewScale.create(tam, adsk.core.Point3D.create(0, 0, 0))
        try:
            t.billBoarding = adsk.fusion.CustomGraphicsBillBoard.create(adsk.core.Point3D.create(0, 0, 0))   # de frente para a tela
        except Exception:
            pass
        return t


# ------------------------------------------------------------------ tecido
def pano_grade():
    xs = set()
    x = D['x_limite'] + 1.0
    while x <= D['XA'] - 8.0:
        xs.add(round(x, 2))
        x += 1.5
    for u in D['dentes']:
        xc = D['XA'] - u
        k = -4.4
        while k <= 4.41:
            xs.add(round(xc + k, 2))
            k += 0.3
    xs = sorted(xs)
    gy, dv = D['GY'], D['dente_v']
    ys = set()
    y = 5.0
    while y <= D['yi'] - 0.5:
        ys.add(round(y, 2))
        y += 2.0
    for yy in (gy - dv - 1.5, gy - dv - 1.0, gy - dv - 0.5, gy - dv, gy - dv + 0.5, gy + dv - 0.5, gy + dv, gy + dv + 0.5, gy + dv + 1.0, gy + dv + 1.5):
        ys.add(round(yy, 2))
    ys = sorted(ys)
    return xs, ys


def pano_forma(xs, ys, garra_graus):
    """Superfície do tecido (malha em grade): plano na tampa, afundando nos furos onde os dentes empurram,
    e caindo pela parede de trás da caixa (a roupa pendurada)."""
    TT, GZ0, XA, ZA = D['TT'], D['GZ0'], D['XA'], D['ZA']
    zp = TT + 0.8          # meio do tecido: 0,45 acima da tampa (abaixo da garra fechada, que fica a 1,5)
    a = math.radians(garra_graus)
    fundos = []
    for u in D['dentes']:
        dx0, dz0 = -u, GZ0 + D['dente_fundo'] - ZA
        fundos.append((XA + dx0 * math.cos(a) + dz0 * math.sin(a), ZA - dx0 * math.sin(a) + dz0 * math.cos(a)))
    rm = D['dente_meia'] + PANO_ESP / 2
    rf = D['dente_meia'] + D['folga_pano']
    gy, dv = D['GY'], D['dente_v']

    def peso_y(y):
        if gy - dv <= y <= gy + dv:
            return 1.0
        d = (gy - dv - y) if y < gy - dv else (y - gy - dv)
        return max(0.0, 1.0 - d / 1.5)

    def z_de(x, y):
        z = zp
        w = peso_y(y)
        if w <= 0:
            return z
        for xc, zc in fundos:
            dx = abs(x - xc)
            if dx >= rf:
                continue
            if dx <= rm:
                zz = zc - math.sqrt(max(0.0, rm * rm - dx * dx))
            else:
                zz = zc + (zp - zc) * (dx - rm) / (rf - rm)
            z = min(z, zp + (zz - zp) * w)
        return z

    perfil = [(y, None) for y in ys]
    yb = D['yi'] + PANO_ESP / 2
    zc0 = zp - 2.5
    canto = [(yb - 2.5 + 2.5 * math.sin(math.radians(t)), zc0 + 2.5 * math.cos(math.radians(t))) for t in (20, 40, 60, 75, 90)]
    queda = [(yb, zc0 - k * 5.0) for k in range(1, 17)]
    verts = []
    linhas = []
    for y, _ in perfil:
        linhas.append([(x, y, z_de(x, y)) for x in xs])
    x0 = xs[0]
    for k, (y, z) in enumerate(canto + queda):
        prof = max(0.0, (zc0 - z) / 80.0)              # a roupa pendurada faz dobras que crescem para baixo
        linhas.append([(x, y + (1.0 + 7.0 * prof) * prof * 6.0 + 4.0 * prof * math.sin((x - x0) / 9.0 + 1.3 * k * 0.15), z) for x in xs])
    for lin in linhas:
        verts += lin
    nx = len(xs)
    tris = []
    for j in range(len(linhas) - 1):
        for i in range(nx - 1):
            a0 = j * nx + i
            tris += [(a0, a0 + 1, a0 + nx + 1), (a0, a0 + nx + 1, a0 + nx)]
    norms = []
    nl = len(linhas)
    for j in range(nl):
        for i in range(nx):
            p0 = linhas[j][max(i - 1, 0)]
            p1 = linhas[j][min(i + 1, nx - 1)]
            q0 = linhas[max(j - 1, 0)][i]
            q1 = linhas[min(j + 1, nl - 1)][i]
            u = [p1[k] - p0[k] for k in range(3)]
            w = [q1[k] - q0[k] for k in range(3)]
            n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
            s = math.sqrt(sum(c * c for c in n)) or 1.0
            norms += [n[0] / s, n[1] / s, n[2] / s]
    return verts, tris, norms


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    J = {}
    casca = []
    des = None
    design = None
    contato0 = True
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        for comp in design.allComponents:
            for col in (comp.joints, comp.asBuiltJoints):
                for i in range(col.count):
                    J[col.item(i).name] = col.item(i)
        if 'Garra' not in J or 'Servo' not in J:
            avisar(ui, 'Abra a aba criada pelo TagAndGo_v4_SIMULAR e rode de novo.')
            return
        casca = [o for o in root.allOccurrences if o.component.name in D['esconder']]
        vp = app.activeViewport

        def movimento(n):
            m = J[n].jointMotion
            r = adsk.fusion.RevoluteJointMotion.cast(m)
            return r, (None if r else adsk.fusion.SliderJointMotion.cast(m))

        def ler(n):
            r, s = movimento(n)
            return math.degrees(r.rotationValue) if r else s.slideValue * 10.0

        def por(n, v):
            if n not in J:
                return
            r, s = movimento(n)
            try:
                if r:
                    r.rotationValue = math.radians(v)
                else:
                    s.slideValue = v / 10.0
            except Exception as ex:
                if globals().get('DEPURAR'):
                    print('por', n, round(v, 2), str(ex)[:120])

        def cadeado(n, sim):
            try:
                if n in J and J[n].isLocked != sim:
                    J[n].isLocked = sim
            except Exception:
                pass

        for n in ('Servo', 'Garra', 'Alavanca da chave', 'Lamina da chave'):
            cadeado(n, False)
        for n in J:      # 'rest' ligado faz uma junta voltar a 0 quando outra se mexe
            try:
                r, sl = movimento(n)
                (r.rotationLimits if r else sl.slideLimits).isRestValueEnabled = False
            except Exception:
                pass
        # carcaça transparente o tempo todo: mecanismo e eletrônica à vista
        contato0 = design.isContactAnalysisEnabled
        design.isContactAnalysisEnabled = False      # o contato deixa cada quadro lento; a parada da garra usa o ângulo conferido (1,75°)
        for o in root.allOccurrences:
            if o.component.name in D['transparentes']:
                try:
                    o.component.opacity = 0.22
                except Exception:
                    pass

        des = Desenho(root)
        # adesivo do QR nos cantos marcados da tampa
        qx, qy, ql = D['qr_caixa']
        z_qr = D['TT'] + 0.06
        des.caixa(qx + 0.5, qy + 0.5, D['TT'], qx + ql - 0.5, qy + ql - 0.5, z_qr, material((250, 250, 250)))
        mat = D['qr']
        nmod = len(mat)
        lado = (ql - 5.0) / nmod
        verts, tris = [], []
        for i, lin in enumerate(mat):
            for j, b in enumerate(lin):
                if b == '1':
                    x0 = qx + 2.5 + j * lado
                    y0 = qy + ql - 2.5 - (i + 1) * lado
                    k = len(verts)
                    verts += [(x0, y0, z_qr + 0.03), (x0 + lado, y0, z_qr + 0.03), (x0 + lado, y0 + lado, z_qr + 0.03), (x0, y0 + lado, z_qr + 0.03)]
                    tris += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        des.malha(verts, tris, solida((15, 15, 15)))
        des.texto('Pague aqui', 3.2, qx + 6.5, qy - 5.0, D['TT'] + 0.05, (60, 60, 60))

        # LEDs acesos (esferas que brilham nos 3 furos da parede da frente) e um halo
        CORES = {'R': (255, 40, 30), 'Y': (255, 200, 20), 'G': (40, 230, 70)}
        led_on = {}
        for k, c in D['leds'].items():
            a = des.esfera(c, 4.3, material(CORES[k], brilho=True))
            h = des.esfera([c[0], c[1] - 2.0, c[2]], 7.0, material(CORES[k], brilho=True, opac=0.35))
            a.isVisible = h.isVisible = False
            led_on[k] = (a, h)

        def leds(modo, t):
            k = modo[0] if modo else ''
            acesa = True
            if modo and len(modo) > 1:
                acesa = (t % (1.0 if k == 'Y' else 2.0)) < (0.5 if k == 'Y' else 1.0)
            for kk, (a, h) in led_on.items():
                a.isVisible = h.isVisible = (kk == k and acesa)

        # seta do puxão
        xp = D['x_garra_ponta'] + 6.0
        seta = des.g.addLines(adsk.fusion.CustomGraphicsCoordinates.create(
            [v / 10.0 for v in (xp, D['GY'], D['GZ0'] + 14, xp, D['GY'], D['GZ0'] + 44, xp - 4, D['GY'], D['GZ0'] + 37, xp + 4, D['GY'], D['GZ0'] + 37)]),
            [0, 1, 1, 2, 1, 3], False)
        seta.color = solida((220, 30, 30))
        try:
            seta.weight = 4.0
        except Exception:
            pass
        seta.isVisible = False

        # celular (corpo, tela e textos), montado num grupo próprio para andar junto
        cel_g = des.g.addGroup()
        cel = Desenho.__new__(Desenho)
        cel.g = cel_g
        cx, cy, cz = qx + ql / 2, qy + ql / 2, D['TT'] + 75.0
        cel.caixa(cx - 37, cy - 76, cz, cx + 37, cy + 76, cz + 8, material((30, 30, 34)))
        cel.caixa(cx - 33, cy - 68, cz + 8, cx + 33, cy + 68, cz + 8.3, material((245, 247, 250)))
        cel_txt = []

        def tela_celular(linhas):
            for t in cel_txt:
                t.deleteMe()
            del cel_txt[:]
            for i, s in enumerate(linhas):
                if s:
                    alt = 6.5 if i in (0,) else 7.0
                    rgb = (0, 120, 60) if 'Pode' in s or 'aprovado' in s else (20, 20, 20)
                    cel_txt.append(cel.texto(s, alt, cx - 29, cy + 52 - i * 18, cz + 8.5, rgb))

        def pos_celular(dx, dy, dz):
            m = adsk.core.Matrix3D.create()
            m.translation = adsk.core.Vector3D.create(dx / 10.0, dy / 10.0, dz / 10.0)
            cel_g.transform = m

        FORA_CEL = (-260.0, -40.0, 60.0)
        pos_celular(*FORA_CEL)

        # tecido
        xs, ys = pano_grade()
        pano = {'m': None, 'ang': None, 'off': (0.0, 0.0, 0.0), 'vis': False}
        efeito_pano = material(COR_PANO)

        def pano_atualiza(ang, off, vis):
            if not vis:
                if pano['m']:
                    pano['m'].isVisible = False
                pano['vis'] = False
                return
            ang = ang if ang < 14.0 else 14.0          # acima de ~12 graus os dentes já saíram do tecido: forma plana
            if pano['m'] is None or pano['ang'] is None or abs(ang - pano['ang']) > 0.05:
                if pano['m']:
                    pano['m'].deleteMe()
                v, t, n = pano_forma(xs, ys, ang)
                pano['m'] = des.malha(v, t, efeito_pano, n)
                pano['ang'] = ang
            m = adsk.core.Matrix3D.create()
            m.translation = adsk.core.Vector3D.create(off[0] / 10.0, off[1] / 10.0, off[2] / 10.0)
            pano['m'].transform = m
            pano['m'].isVisible = True
            pano['vis'] = True

        PANO_FORA = (0.0, 150.0, 7.0)
        PANO_ENTRA = [PANO_FORA, (0.0, 0.0, 7.0), (0.0, 0.0, 0.0)]     # desliza por trás, por baixo da garra aberta, e assenta
        PANO_SAI = [(0.0, 0.0, 0.0), (0.0, 0.0, 7.0), PANO_FORA]        # o cliente levanta e puxa para trás

        def caminho(pts, e):
            if e <= 0:
                return list(pts[0])
            n_ = len(pts) - 1
            k = min(int(e * n_), n_ - 1)
            return mistura(pts[k], pts[k + 1], e * n_ - k)

        # textos fixos na tela
        hud = []

        def escreve(titulo, linhas, estado, painel):
            for t in hud:
                t.deleteMe()
            del hud[:]
            x0 = 340      # à direita do navegador (árvore) do Fusion
            hud.append(des.tela('Tag&Go v4  |  simulação do uso', x0, 34, 16, (200, 200, 210)))
            hud.append(des.tela(titulo, x0, 70, 28, (255, 255, 255), True))
            for i, s in enumerate(linhas):
                hud.append(des.tela(s, x0, 106 + i * 26, 19, (225, 225, 230)))
            hud.append(des.tela('Servidor: ' + estado, x0, 106 + len(linhas) * 26 + 16, 18, (120, 200, 255)))
            if painel:
                hud.append(des.tela('PAINEL DO VENDEDOR   TAG-01   livre   ->   produto: CAM-001  Camisa de linho  R$ 129,90   [salvar]',
                                    x0, 106 + len(linhas) * 26 + 48, 17, (255, 190, 90)))

        cam0 = vp.camera
        cam_atual = {'alvo': None, 'olho': None}

        def camera(alvo, olho):
            c = vp.camera
            c.isSmoothTransition = False
            c.target = adsk.core.Point3D.create(alvo[0] / 10.0, alvo[1] / 10.0, alvo[2] / 10.0)
            c.eye = adsk.core.Point3D.create(olho[0] / 10.0, olho[1] / 10.0, olho[2] / 10.0)
            c.upVector = adsk.core.Vector3D.create(0, 0, 1)
            vp.camera = c

        g0 = ler('Garra')
        s0 = ler('Servo')
        atual = {'Servo': s0, 'Garra': g0}
        cel_pos = list(FORA_CEL)
        pano_off = list(PANO_FORA)
        pano_vis = False
        relogio = 0.0
        for e in D['etapas']:
            escreve(e['t'], e['sub'], e['estado'], e.get('painel'))
            if e.get('tela'):
                tela_celular(e['tela'])
            alvo_cam = D['cameras'][e['cam']]
            cam_ini = (cam_atual['alvo'] or alvo_cam[0], cam_atual['olho'] or alvo_cam[1])
            ini = dict(atual)
            fim = {k: (e[k.lower()] if e.get(k.lower()) is not None else ini[k]) for k in ('Servo', 'Garra')}
            # servo ligado segura a lingueta: na tentativa de furto a junta fica travada e o contato para a garra
            cadeado('Servo', e.get('puxao', False))
            p = e.get('pano')
            cel_ini, cel_fim = list(cel_pos), list(cel_pos)
            if e.get('cel') == 'qr':
                cel_fim = [0.0, 0.0, 0.0]
            elif e.get('cel') in ('sai', 'fora'):
                cel_fim = list(FORA_CEL)
            trajeto = [list(pano_off), list(pano_off)]
            if p == 'entra':
                pano_vis, trajeto = True, PANO_ENTRA
            elif p == 'sai':
                trajeto = PANO_SAI
            elif p == 'fora':
                pano_vis = False
            pano_fim = list(trajeto[-1])
            seta.isVisible = bool(e.get('puxao'))
            n = max(1, int(e['d'] * FPS * globals().get('VELOCIDADE', 1.0)))
            t_ini = time.perf_counter()
            for i in range(1, n + 1):
                t = i / n
                ev = suave(t)
                em = suave(min(1.0, t * 1.6))     # movimentos terminam antes do texto sair
                ec = suave(min(1.0, t * 2.5))
                camera(mistura(cam_ini[0], alvo_cam[0], ec), mistura(cam_ini[1], alvo_cam[1], ec))
                for k in ('Servo', 'Garra'):
                    if abs(fim[k] - ini[k]) > 1e-6:
                        por(k, ini[k] + (fim[k] - ini[k]) * em)
                ga = ler('Garra')
                lam, alv = lamina_e_alavanca(ga)
                por('Lamina da chave', lam)
                por('Alavanca da chave', alv)
                pos_celular(*mistura(cel_ini, cel_fim, em))
                po = caminho(trajeto, em)
                pano_atualiza(ga, po, pano_vis and not (p == 'sai' and t > 0.98))
                leds(e['led'], relogio)
                adsk.doEvents()
                vp.refresh()
                espera = t_ini + i / FPS - time.perf_counter()     # mantém o tempo real: só dorme se o quadro foi rápido
                if espera > 0:
                    time.sleep(espera)
                relogio += 1.0 / FPS
            atual = {'Servo': ler('Servo'), 'Garra': ler('Garra')}
            if globals().get('DEPURAR'):
                print(e['t'][:30], {k: round(v, 2) for k, v in atual.items()}, 'pedido', fim)
            if e.get('puxao'):
                print('tentativa de furto: garra parou em %.2f graus' % atual['Garra'])
            cel_pos = cel_fim
            pano_off = pano_fim
            if p == 'sai':
                pano_vis = False
            cam_atual['alvo'], cam_atual['olho'] = alvo_cam
            if globals().get('CAPTURA'):      # pasta para salvar uma imagem por etapa (teste fora do Fusion)
                vp.saveAsImageFile('%s/etapa_%02d.png' % (CAPTURA, D['etapas'].index(e)), 1280, 720)
        print('fim: servo %.1f, garra %.1f' % (atual['Servo'], atual['Garra']))
    except Exception:
        avisar(ui, 'Erro:\n' + traceback.format_exc())
    finally:
        try:
            for o in casca:
                o.isLightBulbOn = True
            if des:
                des.g.deleteMe()
            try:
                design.isContactAnalysisEnabled = contato0
            except Exception:
                pass
            for n in ('Servo', 'Garra', 'Alavanca da chave'):
                cadeado(n, False)
            por('Garra', 0.0)
            lam, alv = lamina_e_alavanca(0.0)
            por('Lamina da chave', lam)
            por('Alavanca da chave', alv)
            por('Servo', 0.0)
            adsk.doEvents()
            app.activeViewport.refresh()
        except Exception:
            pass
'''
