"""Tag&Go v4 - montagem passo a passo."""
import adsk.core, adsk.fusion, traceback, math, time

ESCONDER = ["V4-3 Tampa", "V4-2 Corpo"]
CH = {'u': 72.0, 'patamar': 2.5, 's': 5.5, 'a': 20.249999999999993, 'f': 0.7613262808100998, 'folga': 1.2, 'livre': 3.0, 'amax': 12.264773727892393, 'lmax': 15.195248526819887}
FPS = 30


def lamina_e_alavanca(g):
    """Garra (graus) -> lâmina (graus) e alavanca (graus): o gancho sobe CH['u'] * sen(g); no patamar a lâmina fica
    empurrada; na rampa volta; a lâmina deita a alavanca na microchave."""
    dz = CH['u'] * math.sin(math.radians(max(g, 0.0)))
    s = CH['s'] if dz <= CH['patamar'] else max(0.0, CH['s'] - (dz - CH['patamar']))
    lam = math.degrees(math.atan(s / CH['a']))
    empurra = min(CH['livre'], max(0.0, s * CH['f'] - CH['folga']))
    return lam, CH['amax'] * (1.0 - empurra / CH['livre'])
ROTEIRO = [('Pecas separadas. Montagem na ordem do README da fabricacao.', 2.0, {'Corpo (4 presilhas)': 80, 'Tampa (4 presilhas)': 45, 'Power bank (nervuras)': 40, 'ESP32 (4 presilhas)': 25, 'Semaforo (2 presilhas)': 25, 'Chave (2 presilhas)': 15, 'Servo (berco)': 30, 'Garra': 60, 'Servo': 50}, False), ('1  Base: power bank entra entre as nervuras.', 2.5, {'Power bank (nervuras)': 0}, False), ('2  Expansor + ESP32 entra por baixo dos 2 ganchos da frente e estala nas 2 presilhas de tras.', 2.5, {'ESP32 (4 presilhas)': 0}, False), ('3  Semaforo desce em pe contra a parede da frente (LEDs nos 3 furos): 2 presilhas.', 2.5, {'Semaforo (2 presilhas)': 0}, False), ('4  Chave deita no pedestal: 2 presilhas.', 2.5, {'Chave (2 presilhas)': 0}, False), ('5  Servo (em 90 = liberado, braco ja preso) desce no berco.', 2.5, {'Servo (berco)': 0}, False), ('7  Corpo desce na base: as 4 presilhas da base estalam por cima da prateleira.', 3.0, {'Corpo (4 presilhas)': 0}, False), ('9  Tampa desce com a lingueta no trilho: 4 presilhas nas janelas.', 3.0, {'Tampa (4 presilhas)': 0}, False), ('10 Garra fecha (eixo de PLA): o gancho empurra a lamina, que aperta a chave.', 2.5, {'Garra': 0}, False), ('11 Servo trava: a lingueta entra no entalhe do gancho. Pronto.', 2.5, {'Servo': 0}, False)]     # (texto, segundos, {junta: valor}, esconder tampa/corpo?)
INICIO = {}       # pose antes de comecar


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
