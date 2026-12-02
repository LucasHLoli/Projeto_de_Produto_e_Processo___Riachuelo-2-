import adsk.core, adsk.fusion, math, time, traceback

ALVO = 50.0     # 0 = travado (-25 graus), 50 = liberado (+25 graus)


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
