"""Tag&Go PT-000 - anima o ciclo inteiro de funcionamento no Fusion 360.

Rode DEPOIS do TagAndGo_SIMULAR, com a montagem aberta. Ele mexe as 4 juntas na ordem real de uso:
travado -> tentativa de abrir -> pagamento -> servo solta -> abre a garra -> fecha -> trava de novo.
Para parar no meio: Cancel na janelinha de progresso.
"""
import adsk.core, adsk.fusion, traceback, math, time, os

J = {"servo": "Servo (PT-311)", "ling": "Lingueta (PT-220)", "garra": "Garra (PT-211)", "alav": "Alavanca da chave (PT-514)"}          # nome da junta no Fusion
EIXOS = {"servo": {"ponto": [93.0, 34.0, 55.0], "eixo": [0, 0, 1], "tipo": "revolute"}, "ling": {"ponto": [93.0, 34.0, 55.0], "eixo": [0, 1, 0], "tipo": "slider"}, "garra": {"ponto": [11.0, 20.0, 83.0], "eixo": [0, -1, 0], "tipo": "revolute"}, "alav": {"ponto": [109.0, 6.5, 58.9], "eixo": [1.0, 0, 0], "tipo": "revolute"}}       # ponto (mm) e eixo de cada junta, para conferir o sentido
R_BIELA = 6.0         # mm
A_TRAVA = 40.0        # graus do servo quando travado
LING_MAX = 4.596     # mm
ALAV_MAX = 13.61     # graus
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
