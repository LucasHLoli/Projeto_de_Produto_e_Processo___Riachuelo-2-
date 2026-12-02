"""Tag&Go v4 - importa a montagem e cria as juntas para mexer no Fusion 360 como na peca real."""
import adsk.core, adsk.fusion, traceback, os, math

DADOS = {'pecas': [{'nome': 'V4-1 Base', 'grupo': '1 Pecas impressas', 'arquivo': '01_V4_1_Base.stl', 'cor': [148, 163, 184]}, {'nome': 'V4-2 Corpo', 'grupo': '1 Pecas impressas', 'arquivo': '02_V4_2_Corpo.stl', 'cor': [229, 231, 235]}, {'nome': 'V4-2 Lamina da chave', 'grupo': '1 Pecas impressas', 'arquivo': '03_V4_2_Lamina_da_chave.stl', 'cor': [229, 231, 235]}, {'nome': 'V4-3 Tampa', 'grupo': '1 Pecas impressas', 'arquivo': '04_V4_3_Tampa.stl', 'cor': [203, 213, 225]}, {'nome': 'V4-4 Garra', 'grupo': '1 Pecas impressas', 'arquivo': '05_V4_4_Garra.stl', 'cor': [249, 115, 22]}, {'nome': 'V4-5 Lingueta', 'grupo': '1 Pecas impressas', 'arquivo': '06_V4_5_Lingueta.stl', 'cor': [22, 163, 74]}, {'nome': 'V4-6 Braco + braco plastico do servo', 'grupo': '1 Pecas impressas', 'arquivo': '07_V4_6_Braco_braco_plastico_do_servo.stl', 'cor': [37, 99, 235]}, {'nome': 'V4-7 Eixo da garra', 'grupo': '1 Pecas impressas', 'arquivo': '08_V4_7_Eixo_da_garra.stl', 'cor': [249, 115, 22]}, {'nome': 'ESP32 + expansor', 'grupo': '2 Comprados', 'arquivo': '09_ESP32_expansor.stl', 'cor': [17, 24, 39]}, {'nome': 'Servo MG90S', 'grupo': '2 Comprados', 'arquivo': '10_Servo_MG90S.stl', 'cor': [29, 78, 216]}, {'nome': 'Chave fim de curso YL-99', 'grupo': '2 Comprados', 'arquivo': '11_Chave_fim_de_curso_YL_99.stl', 'cor': [30, 58, 138]}, {'nome': 'Alavanca da chave', 'grupo': '2 Comprados', 'arquivo': '12_Alavanca_da_chave.stl', 'cor': [192, 196, 204]}, {'nome': 'Semaforo LED', 'grupo': '2 Comprados', 'arquivo': '13_Semaforo_LED.stl', 'cor': [17, 24, 39]}, {'nome': 'Power bank ELG PB102BK', 'grupo': '2 Comprados', 'arquivo': '14_Power_bank_ELG_PB102BK.stl', 'cor': [15, 23, 42]}, {'nome': 'Receptor Qi + adaptador', 'grupo': '2 Comprados', 'arquivo': '15_Receptor_Qi_adaptador.stl', 'cor': [124, 45, 18]}, {'nome': 'Cabo USB-A / micro-USB reto (20 a 30 cm)', 'grupo': '2 Comprados', 'arquivo': '16_Cabo_USB_A_micro_USB_reto_20_a_30_cm.stl', 'cor': [31, 41, 55]}, {'nome': 'Capacitor 1000 uF 16 V', 'grupo': '2 Comprados', 'arquivo': '17_Capacitor_1000_uF_16_V.stl', 'cor': [30, 64, 175]}, {'nome': 'servo para GPIO 13 (S)', 'grupo': '3 Fiacao', 'arquivo': '18_servo_para_GPIO_13_S.stl', 'cor': [249, 115, 22]}, {'nome': 'servo para GPIO 13 (V)', 'grupo': '3 Fiacao', 'arquivo': '19_servo_para_GPIO_13_V.stl', 'cor': [220, 38, 38]}, {'nome': 'servo para GPIO 13 (G)', 'grupo': '3 Fiacao', 'arquivo': '20_servo_para_GPIO_13_G.stl', 'cor': [120, 53, 15]}, {'nome': 'chave OUT para GPIO 27 S', 'grupo': '3 Fiacao', 'arquivo': '21_chave_OUT_para_GPIO_27_S.stl', 'cor': [234, 179, 8]}, {'nome': 'chave GND para GPIO 27 G', 'grupo': '3 Fiacao', 'arquivo': '22_chave_GND_para_GPIO_27_G.stl', 'cor': [10, 10, 10]}, {'nome': 'semaforo R para GPIO 26 S', 'grupo': '3 Fiacao', 'arquivo': '23_semaforo_R_para_GPIO_26_S.stl', 'cor': [220, 38, 38]}, {'nome': 'semaforo Y para GPIO 33 S', 'grupo': '3 Fiacao', 'arquivo': '24_semaforo_Y_para_GPIO_33_S.stl', 'cor': [234, 179, 8]}, {'nome': 'semaforo G para GPIO 25 S', 'grupo': '3 Fiacao', 'arquivo': '25_semaforo_G_para_GPIO_25_S.stl', 'cor': [22, 163, 74]}, {'nome': 'semaforo GND para GPIO 25 G', 'grupo': '3 Fiacao', 'arquivo': '26_semaforo_GND_para_GPIO_25_G.stl', 'cor': [10, 10, 10]}, {'nome': 'capacitor + para GPIO 12 V', 'grupo': '3 Fiacao', 'arquivo': '27_capacitor_para_GPIO_12_V.stl', 'cor': [220, 38, 38]}, {'nome': 'capacitor - para GPIO 12 G', 'grupo': '3 Fiacao', 'arquivo': '28_capacitor_para_GPIO_12_G.stl', 'cor': [10, 10, 10]}], 'juntas': {'Servo': {'tipo': 'revolute', 'travavel': True, 'peca': 'V4-6 Braco + braco plastico do servo', 'base': 'Servo MG90S', 'ponto': [154.82440043957385, 21.6, 35.91530717129842], 'eixo': [0, 1, 0], 'min': 0.0, 'max': 50.0, 'desc': 'Servo (giro): 0 = -25 graus (TRAVADO) ... 50 = +25 graus (LIBERADO)', 'ref': [150.97857666015625, 24.0, 44.1627082824707]}, 'Lingueta': {'tipo': 'slider', 'peca': 'V4-5 Lingueta', 'base': 'V4-3 Tampa', 'ponto': [154.82440043957385, 21.6, 35.91530717129842], 'eixo': [1, 0, 0], 'min': 0.0, 'max': 4.649, 'desc': 'Lingueta: 0 = dentro do entalhe ... 4.65 mm = recuada', 'ref': [145.5642852783203, 17.999998092651367, 40.830753326416016]}, 'Garra': {'tipo': 'revolute', 'peca': 'V4-4 Garra', 'base': 'V4-2 Corpo', 'ponto': [202.5, 18.0, 61.4], 'eixo': [0, 1, 0], 'min': 0.0, 'max': 60.0, 'desc': 'Garra: 0 = fechada ... 60 graus = aberta (so para cima)', 'ref': [126.5, 13.5, 36.099998474121094]}, 'Alavanca da chave': {'tipo': 'revolute', 'peca': 'Alavanca da chave', 'base': 'Chave fim de curso YL-99', 'ponto': [116.85, 27.75, 33.1], 'eixo': [0, 0, -1], 'min': 0.0, 'max': 12.264773727892393, 'desc': 'Alavanca da chave: 0 = deitada pela lamina (chave apertada) ... 12 graus = solta', 'ref': [130.8000030517578, 27.600000381469727, 31.100000381469727]}, 'Lamina da chave': {'tipo': 'revolute', 'peca': 'V4-2 Lamina da chave', 'base': 'V4-2 Corpo', 'ponto': [129.0, 23.299999999999997, 16.1], 'eixo': [-1, 0, 0], 'min': 0.0, 'max': 15.195248526819887, 'desc': 'Lamina da chave: 0 = livre ... 15 graus = empurrada pelo gancho (garra fechada)', 'ref': [127.0, 23.700000762939453, 44.5]}, 'Corpo (4 presilhas)': {'tipo': 'slider', 'travavel': True, 'peca': 'V4-2 Corpo', 'junto': ['Cabo USB-A / micro-USB reto (20 a 30 cm)', 'V4-7 Eixo da garra'], 'base': 'V4-1 Base', 'ponto': [90.0, 37.0, 15.5], 'eixo': [0, 0, 1], 'min': 0.0, 'max': 80.0, 'desc': 'Corpo: 0 = preso na base pelas 4 presilhas ... 80 mm = fora', 'ref': [125.82669830322266, 25.070253372192383, 36.71635055541992]}, 'Tampa (4 presilhas)': {'tipo': 'slider', 'travavel': True, 'peca': 'V4-3 Tampa', 'base': 'V4-2 Corpo', 'ponto': [90.0, 37.0, 55.9], 'eixo': [0, 0, 1], 'min': 0.0, 'max': 45.0, 'desc': 'Tampa: 0 = presilhas travadas ... 45 mm = fora (abra a garra antes)', 'ref': [101.93053436279297, 29.23401641845703, 50.97239303588867]}, 'Power bank (nervuras)': {'tipo': 'slider', 'travavel': True, 'peca': 'Power bank ELG PB102BK', 'base': 'V4-1 Base', 'ponto': [88.0, 36.0, 0.0], 'eixo': [0, 0, 1], 'min': 0.0, 'max': 40.0, 'desc': 'Power bank: 0 = entre as nervuras ... 40 mm = fora', 'ref': [105.70584869384766, 38.04117202758789, 7.5]}, 'ESP32 (4 presilhas)': {'tipo': 'slider', 'travavel': True, 'peca': 'ESP32 + expansor', 'junto': ['servo para GPIO 13 (S)', 'servo para GPIO 13 (V)', 'servo para GPIO 13 (G)', 'chave OUT para GPIO 27 S', 'chave GND para GPIO 27 G', 'semaforo R para GPIO 26 S', 'semaforo Y para GPIO 33 S', 'semaforo G para GPIO 25 S', 'semaforo GND para GPIO 25 G', 'capacitor + para GPIO 12 V', 'capacitor - para GPIO 12 G'], 'base': 'V4-2 Corpo', 'ponto': [80.0, 40.0, 26.0], 'eixo': [0, 0, 1], 'min': 0.0, 'max': 25.0, 'desc': 'ESP32 + expansor: 0 = nos ganchos e presilhas ... 25 mm = fora (na real sai inclinado para tras)', 'ref': [86.01344299316406, 40.86243438720703, 29.671918869018555]}, 'Semaforo (2 presilhas)': {'tipo': 'slider', 'travavel': True, 'peca': 'Semaforo LED', 'base': 'V4-2 Corpo', 'ponto': [121.0, 6.0, 17.9], 'eixo': [0, 0, 1], 'min': 0.0, 'max': 25.0, 'desc': 'Semaforo: 0 = presilhas travadas ... 25 mm = fora', 'ref': [90.76133728027344, 6.154480457305908, 32.899986267089844]}, 'Chave (2 presilhas)': {'tipo': 'slider', 'travavel': True, 'peca': 'Chave fim de curso YL-99', 'base': 'V4-2 Corpo', 'ponto': [115.0, 21.0, 30.7], 'eixo': [0, 0, 1], 'min': 0.0, 'max': 15.0, 'desc': 'Chave: 0 = no pedestal ... 15 mm = fora', 'ref': [124.73914337158203, 43.95216751098633, 32.82695770263672]}, 'Servo (berco)': {'tipo': 'slider', 'travavel': True, 'peca': 'Servo MG90S', 'base': 'V4-2 Corpo', 'ponto': [129.0, 50.0, 29.7], 'eixo': [0, 0, 1], 'min': 0.0, 'max': 30.0, 'desc': 'Servo: 0 = orelhas no berco ... 30 mm = fora (leva o braco junto)', 'ref': [158.71371459960938, 33.576560974121094, 36.10991668701172]}}, 'fixa': 'V4-1 Base', 'fixa_junto': ['Receptor Qi + adaptador'], 'lamina': {'nome': 'Lamina da chave', 'valor': 15.195248526819887}, 'grupos': ['1 Pecas impressas', '2 Comprados', '3 Fiacao'], 'ligacao': {'motor': 'Servo', 'movida': 'Lingueta', 'valor_motor': 50.0, 'valor_movida': 4.649}, 'contato': ['V4-4 Garra', 'V4-5 Lingueta'], 'esconder_carcaca': ['V4-3 Tampa', 'V4-2 Corpo'], 'transparentes': ['V4-3 Tampa', 'V4-2 Corpo', 'V4-1 Base']}
PASTA_STL = "C:\\Users\\lolil\\Downloads\\Downloads\\1300 - 31-08-2026\\Projeto_de_Produto_e_Processo___Riachuelo\\prototipo\\2-fabricacao\\montagem\\fusion\\stl"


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
