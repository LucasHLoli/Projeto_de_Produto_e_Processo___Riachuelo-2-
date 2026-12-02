"""Tag&Go PT-000 - importa a montagem e cria as juntas para simular no Fusion 360.

Como usar: Fusion 360 > UTILITIES > ADD-INS > Scripts and Add-Ins > aba Scripts > "+" > escolha ESTA pasta
(TagAndGo_SIMULAR) > selecione o script > Run.
A pasta "stl" precisa estar ao lado desta pasta, como veio no zip.
Monta um componente por sistema (PT-100 a PT-500) e, dentro dele, um componente por peca, com o codigo PT.
"""
import adsk.core, adsk.fusion, traceback, os, math

DADOS = {
 "pecas": [
  {
   "codigo": "PT-111",
   "nome": "Caixa PLA rev2 (PT-111+112)",
   "sistema": "PT-100 Estrutura e fechamento",
   "arquivo": "01_PT-111_Caixa_PLA_rev2_PT_111_112.stl",
   "cor": [
    229,
    231,
    235
   ]
  },
  {
   "codigo": "PT-113",
   "nome": "Prateleira PLA rev2",
   "sistema": "PT-100 Estrutura e fechamento",
   "arquivo": "02_PT-113_Prateleira_PLA_rev2.stl",
   "cor": [
    147,
    197,
    253
   ]
  },
  {
   "codigo": "PT-114",
   "nome": "Tampa PLA rev2",
   "sistema": "PT-100 Estrutura e fechamento",
   "arquivo": "03_PT-114_Tampa_PLA_rev2.stl",
   "cor": [
    245,
    158,
    11
   ]
  },
  {
   "codigo": "PT-115",
   "nome": "Parafusos M3x16 da tampa (4)",
   "sistema": "PT-100 Estrutura e fechamento",
   "arquivo": "04_PT-115_Parafusos_M3x16_da_tampa_4.stl",
   "cor": [
    156,
    163,
    175
   ]
  },
  {
   "codigo": "PT-131",
   "nome": "Base do servo e trilho A1",
   "sistema": "PT-100 Estrutura e fechamento",
   "arquivo": "05_PT-131_Base_do_servo_e_trilho_A1.stl",
   "cor": [
    234,
    88,
    12
   ]
  },
  {
   "codigo": "PT-132",
   "nome": "Batentes do power bank C2 (5)",
   "sistema": "PT-100 Estrutura e fechamento",
   "arquivo": "06_PT-132_Batentes_do_power_bank_C2_5.stl",
   "cor": [
    161,
    98,
    7
   ]
  },
  {
   "codigo": "PT-133",
   "nome": "Pinos C9 da base do servo (4)",
   "sistema": "PT-100 Estrutura e fechamento",
   "arquivo": "07_PT-133_Pinos_C9_da_base_do_servo_4.stl",
   "cor": [
    34,
    197,
    94
   ]
  },
  {
   "codigo": "PT-133",
   "nome": "Pinos C9 do suporte da chave (2)",
   "sistema": "PT-100 Estrutura e fechamento",
   "arquivo": "08_PT-133_Pinos_C9_do_suporte_da_chave_2.stl",
   "cor": [
    34,
    197,
    94
   ]
  },
  {
   "codigo": "PT-133",
   "nome": "Pinos C9 e C14 do semaforo (3)",
   "sistema": "PT-100 Estrutura e fechamento",
   "arquivo": "09_PT-133_Pinos_C9_e_C14_do_semaforo_3.stl",
   "cor": [
    34,
    197,
    94
   ]
  },
  {
   "codigo": "PT-134",
   "nome": "Pinos C14 do suporte do expansor (3)",
   "sistema": "PT-100 Estrutura e fechamento",
   "arquivo": "10_PT-134_Pinos_C14_do_suporte_do_expansor_3.stl",
   "cor": [
    34,
    197,
    94
   ]
  },
  {
   "codigo": "PT-135",
   "nome": "Cunhas da dobradica C8 (2)",
   "sistema": "PT-100 Estrutura e fechamento",
   "arquivo": "11_PT-135_Cunhas_da_dobradica_C8_2.stl",
   "cor": [
    220,
    38,
    38
   ]
  },
  {
   "codigo": "PT-211",
   "nome": "Garra com dentes A4",
   "sistema": "PT-200 Retencao",
   "arquivo": "12_PT-211_Garra_com_dentes_A4.stl",
   "cor": [
    219,
    39,
    119
   ]
  },
  {
   "codigo": "PT-212",
   "nome": "Dobradica A5",
   "sistema": "PT-200 Retencao",
   "arquivo": "13_PT-212_Dobradica_A5.stl",
   "cor": [
    190,
    24,
    93
   ]
  },
  {
   "codigo": "PT-213",
   "nome": "Eixo da garra A7",
   "sistema": "PT-200 Retencao",
   "arquivo": "14_PT-213_Eixo_da_garra_A7.stl",
   "cor": [
    157,
    23,
    77
   ]
  },
  {
   "codigo": "PT-214",
   "nome": "Travas do eixo C11",
   "sistema": "PT-200 Retencao",
   "arquivo": "15_PT-214_Travas_do_eixo_C11.stl",
   "cor": [
    22,
    163,
    74
   ]
  },
  {
   "codigo": "PT-220",
   "nome": "Lingueta A2 (colada)",
   "sistema": "PT-200 Retencao",
   "arquivo": "16_PT-220_Lingueta_A2_colada.stl",
   "cor": [
    250,
    204,
    21
   ]
  },
  {
   "codigo": "PT-311",
   "nome": "Servo MG90S",
   "sistema": "PT-300 Liberacao",
   "arquivo": "17_PT-311_Servo_MG90S.stl",
   "cor": [
    29,
    78,
    216
   ]
  },
  {
   "codigo": "PT-311",
   "nome": "Cabo do servo",
   "sistema": "PT-300 Liberacao",
   "arquivo": "18_PT-311_Cabo_do_servo.stl",
   "cor": [
    180,
    83,
    9
   ]
  },
  {
   "codigo": "PT-312",
   "nome": "Braco do servo A3c impresso (com pino A3b)",
   "sistema": "PT-300 Liberacao",
   "arquivo": "19_PT-312_Braco_do_servo_A3c_impresso_com_pino_A3b.stl",
   "cor": [
    2,
    132,
    199
   ]
  },
  {
   "codigo": "PT-411",
   "nome": "Modulo semaforo LED",
   "sistema": "PT-400 Indicacao",
   "arquivo": "20_PT-411_Modulo_semaforo_LED.stl",
   "cor": [
    15,
    23,
    42
   ]
  },
  {
   "codigo": "PT-412",
   "nome": "Trilho do semaforo C10",
   "sistema": "PT-400 Indicacao",
   "arquivo": "21_PT-412_Trilho_do_semaforo_C10.stl",
   "cor": [
    161,
    98,
    7
   ]
  },
  {
   "codigo": "PT-511",
   "nome": "ESP32 no expansor (PT-511+512)",
   "sistema": "PT-500 Controle e energia",
   "arquivo": "22_PT-511_ESP32_no_expansor_PT_511_512.stl",
   "cor": [
    21,
    128,
    61
   ]
  },
  {
   "codigo": "PT-513",
   "nome": "Suporte do expansor C7",
   "sistema": "PT-500 Controle e energia",
   "arquivo": "23_PT-513_Suporte_do_expansor_C7.stl",
   "cor": [
    161,
    98,
    7
   ]
  },
  {
   "codigo": "PT-514",
   "nome": "Chave fim de curso",
   "sistema": "PT-500 Controle e energia",
   "arquivo": "24_PT-514_Chave_fim_de_curso.stl",
   "cor": [
    51,
    65,
    85
   ]
  },
  {
   "codigo": "PT-514",
   "nome": "Alavanca da chave",
   "sistema": "PT-500 Controle e energia",
   "arquivo": "25_PT-514_Alavanca_da_chave.stl",
   "cor": [
    148,
    163,
    184
   ]
  },
  {
   "codigo": "PT-515",
   "nome": "Suporte da chave C13",
   "sistema": "PT-500 Controle e energia",
   "arquivo": "26_PT-515_Suporte_da_chave_C13.stl",
   "cor": [
    161,
    98,
    7
   ]
  },
  {
   "codigo": "PT-516",
   "nome": "Capacitor 1000uF",
   "sistema": "PT-500 Controle e energia",
   "arquivo": "27_PT-516_Capacitor_1000uF.stl",
   "cor": [
    30,
    58,
    138
   ]
  },
  {
   "codigo": "PT-517",
   "nome": "Jumpers da chave",
   "sistema": "PT-500 Controle e energia",
   "arquivo": "28_PT-517_Jumpers_da_chave.stl",
   "cor": [
    8,
    145,
    178
   ]
  },
  {
   "codigo": "PT-517",
   "nome": "Jumpers do semaforo",
   "sistema": "PT-500 Controle e energia",
   "arquivo": "29_PT-517_Jumpers_do_semaforo.stl",
   "cor": [
    124,
    58,
    237
   ]
  },
  {
   "codigo": "PT-521",
   "nome": "Power bank ELG",
   "sistema": "PT-500 Controle e energia",
   "arquivo": "30_PT-521_Power_bank_ELG.stl",
   "cor": [
    31,
    41,
    55
   ]
  },
  {
   "codigo": "PT-522",
   "nome": "Receptor Qi",
   "sistema": "PT-500 Controle e energia",
   "arquivo": "31_PT-522_Receptor_Qi.stl",
   "cor": [
    71,
    85,
    105
   ]
  },
  {
   "codigo": "PT-523",
   "nome": "Cabo USB",
   "sistema": "PT-500 Controle e energia",
   "arquivo": "32_PT-523_Cabo_USB.stl",
   "cor": [
    55,
    65,
    81
   ]
  },
  {
   "codigo": "EXT",
   "nome": "Base de carga Qi HyperX",
   "sistema": "Fora da fronteira",
   "arquivo": "33_EXT_Base_de_carga_Qi_HyperX.stl",
   "cor": [
    17,
    24,
    39
   ]
  }
 ],
 "juntas": {
  "Servo (PT-311)": {
   "tipo": "revolute",
   "peca": [
    "Braco do servo A3c impresso (com pino A3b)"
   ],
   "base": "Servo MG90S",
   "ponto": [
    93.0,
    34.0,
    55.0
   ],
   "eixo": [
    0,
    0,
    1
   ],
   "min": 0.0,
   "max": 50.0,
   "desc": "Servo: 0 = 40 graus (TRAVADO) ... 50 = 90 graus (SOLTO)",
   "ref": [
    102.93670654296875,
    29.93651580810547,
    53.400001525878906
   ]
  },
  "Lingueta (PT-220)": {
   "tipo": "slider",
   "peca": [
    "Lingueta A2 (colada)"
   ],
   "base": "Base do servo e trilho A1",
   "ponto": [
    93.0,
    34.0,
    55.0
   ],
   "eixo": [
    0,
    1,
    0
   ],
   "min": 0.0,
   "max": 4.596,
   "desc": "Lingueta: 0 = travada ... 4.60 mm = recuada",
   "ref": [
    105.98749542236328,
    31.136449813842773,
    63.30001449584961
   ]
  },
  "Garra (PT-211)": {
   "tipo": "revolute",
   "peca": [
    "Garra com dentes A4"
   ],
   "base": "Dobradica A5",
   "ponto": [
    11.0,
    20.0,
    83.0
   ],
   "eixo": [
    0,
    -1,
    0
   ],
   "min": 0.0,
   "max": 60.0,
   "desc": "Garra: 0 = fechada ... 60 graus = aberta",
   "ref": [
    115.0,
    33.0,
    88.0
   ]
  },
  "Alavanca da chave (PT-514)": {
   "tipo": "revolute",
   "peca": [
    "Alavanca da chave"
   ],
   "base": "Chave fim de curso",
   "ponto": [
    109.0,
    6.5,
    58.9
   ],
   "eixo": [
    1.0,
    0,
    0
   ],
   "min": 0.0,
   "max": 13.61,
   "desc": "Alavanca: 0 = apertada pela garra ... 13.6 graus = solta",
   "ref": [
    107.0,
    25.715932846069336,
    59.64860534667969
   ]
  }
 },
 "fixa": "Caixa PLA rev2 (PT-111+112)",
 "sistemas": [
  "PT-100 Estrutura e fechamento",
  "PT-200 Retencao",
  "PT-300 Liberacao",
  "PT-400 Indicacao",
  "PT-500 Controle e energia",
  "Fora da fronteira"
 ],
 "ligacao": {
  "motor": "Servo (PT-311)",
  "movida": "Lingueta (PT-220)",
  "valor_motor": 50.0,
  "valor_movida": 4.596
 },
 "contato": [
  "Garra com dentes A4",
  "Lingueta A2 (colada)"
 ]
}
PASTA_STL_PROJETO = "C:\\Users\\lolil\\Downloads\\Downloads\\1300 - 31-08-2026\\Projeto_de_Produto_e_Processo___Riachuelo\\prototipo\\1-produto\\PT-000_montagem_fusion360\\stl"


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
