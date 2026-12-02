"""Tutorial animado de montagem da v4 no Fusion, peça a peça e jumper a jumper (TagAndGo_v4_MONTAGEM_PASSO_A_PASSO).

Roda na aba do TagAndGo_v4_SIMULAR. Começa só com a base; cada etapa mostra a peça nova, leva até o lugar pela junta
(quando tem) e escreve na tela o que fazer na mão. Os mesmos passos estão em 2-fabricacao/MONTAGEM_PASSO_A_PASSO.md.
Gerado por fusion_v4.py (função script()).
"""
import json


def etapas(nomes, fios):
    """Lista de etapas: (titulo, linhas, mostrar[prefixos], juntas{nome: valor}, camera, segundos)."""
    def ach(prefixo):
        r = [n for n in nomes if n.startswith(prefixo)]
        assert r, prefixo
        return r[0]
    BASE, CORPO, LAM, TAMPA = ach('V4-1'), ach('V4-2 Corpo'), ach('V4-2 L'), ach('V4-3')
    GARRA, LING, BRACO, EIXO = ach('V4-4'), ach('V4-5'), ach('V4-6'), ach('V4-7')
    ESP, SERVO, CHAVE, ALAV = ach('ESP32'), ach('Servo MG90S'), ach('Chave fim'), ach('Alavanca')
    SEM, PB, QI, USB, CAP = ach('Semaforo'), ach('Power bank'), ach('Receptor Qi'), ach('Cabo USB'), ach('Capacitor')
    PAR = [n for n in nomes if n.startswith('Parafuso')]
    f = {k: [n for n in fios if n.lower().startswith(k)] for k in ('servo', 'chave out', 'chave gnd', 'semaforo r', 'semaforo y',
                                                                        'semaforo g ', 'semaforo gnd', 'capacitor +', 'capacitor -')}
    E = []

    def e(t, linhas, mostrar=(), juntas=None, cam='alto', d=3.5):
        E.append({'t': t, 'l': linhas, 'm': list(mostrar), 'j': juntas or {}, 'cam': cam, 'd': d})

    e('Peças', ['7 peças de PLA (lingueta e braço em dobro, 1 de reserva), ESP32 + expansor, servo MG90S, chave YL-99,',
                'semáforo, power bank, receptor Qi + adaptador reto, cabo USB-A -> micro-USB reto curto, capacitor e 8 jumpers F-F.'],
      [BASE], {}, 'base', 4.0)
    e('1.1  Base: receptor Qi', ['Deite a folha do receptor Qi no rebaixo do fundo da base (bobina para baixo).',
                                 'Passe o rabicho pela canaleta até a zona dos plugues e encaixe o adaptador reto micro-USB -> USB-C.'],
      [QI], {}, 'base')
    e('1.2  Base: power bank', ['Desça o power bank entre as nervuras, com as portas para a zona dos plugues.',
                                'Encaixe o adaptador do Qi na USB-C do meio. O botão fica numa das aberturas laterais.'],
      [PB], {'Power bank (nervuras)': 0}, 'base')
    e('2.1  Corpo', ['Separe o corpo (com a lâmina da chave, impressa junto). Os passos 2 a 6 são feitos com o corpo',
                     'fora da base, em cima da mesa.'], [CORPO, LAM], {}, 'alto')
    e('2.2  Expansor + ESP32', ['Encaixe o ESP32 no expansor, com o USB do ESP32 para o lado dos conectores.',
                                'Entre com a borda da frente (lado do USB-C) inclinada por baixo dos 2 ganchos e abaixe a de trás:',
                                'as 2 presilhas de trás estalam. Confira o jumper do expansor em 5 V.'],
      [ESP], {'ESP32 (4 presilhas)': 0}, 'alto', 4.0)
    e('3  Semáforo', ['Ponha o módulo em pé contra a parede da frente, com a cabeça (pinos) para o lado dos plugues',
                      'e os 3 LEDs nos furos. Apoie a borda de baixo nas calhas e empurre: as 2 presilhas estalam por cima.'],
      [SEM], {'Semaforo (2 presilhas)': 0}, 'alto', 4.0)
    e('4  Chave YL-99', ['Deite a placa no pedestal atrás da lâmina, microchave virada para a lâmina, furo da placa no pino.',
                         'Empurre: as 2 presilhas estalam. Empurre a lâmina com o dedo: ela deita a alavanca e a chave clica.'],
      [CHAVE, ALAV], {'Chave (2 presilhas)': 0}, 'chave', 4.0)
    e('5.1  Servo: braço', ['Corte o braço plástico de uma ponta a 7 mm do centro. Ligue o servo e mande para 90 graus.',
                            'Encaixe o braço plástico com a ponta para cima, ponha o braço impresso V4-6 por cima',
                            '(pino longe do servo) e prenda com o parafuso pequeno do servo.'],
      [SERVO, BRACO] + PAR, {'Servo': 25}, 'servo', 4.5)
    e('5.2  Servo no berço', ['Desça o servo no berço com o eixo para a frente: as orelhas entram nas 2 ranhuras chanfradas',
                              'e ficam presas pelas nervuras.'], [], {'Servo (berco)': 0}, 'servo', 3.5)
    e('6.0  Capacitor', ['Deite o capacitor de 1000 uF na prateleira, na frente da zona dos plugues, e prenda com fita dupla face.',
                         'Dobre a ponta de cada perna em U (fica firme no jumper).'], [CAP], {}, 'plugues')
    nomes_fio = [('servo', 'Jumper do servo', 'Conector de 3 vias do servo no S-V-G do GPIO 13 (fileira de trás):',
                  'laranja no S, vermelho no V, marrom no G. O cabo corre junto da parede de trás.'),
                 ('chave out', 'Jumper 1: chave OUT', 'Jumper F-F do pino OUT da chave ao S do GPIO 27.', 'Sobe pelo corredor da parede de trás.'),
                 ('chave gnd', 'Jumper 2: chave GND', 'Jumper F-F do GND da chave ao G do GPIO 27. O VCC da chave fica livre.', ''),
                 ('semaforo r', 'Jumper 3: semáforo R', 'Do pino R do semáforo ao S do GPIO 26 (vermelho).', 'Sai para a zona dos plugues, sobe e cruza por cima do ESP32.'),
                 ('semaforo y', 'Jumper 4: semáforo Y', 'Do pino Y ao S do GPIO 33 (amarelo).', ''),
                 ('semaforo g ', 'Jumper 5: semáforo G', 'Do pino G ao S do GPIO 25 (verde).', ''),
                 ('semaforo gnd', 'Jumper 6: semáforo GND', 'Do GND do semáforo ao G do GPIO 25.', ''),
                 ('capacitor +', 'Jumper 7: capacitor +', 'Da perna longa (+) ao V do GPIO 12.', ''),
                 ('capacitor -', 'Jumper 8: capacitor -', 'Da perna do lado da faixa (-) ao G do GPIO 12.', 'Confira: nenhum fio passa pelo braço do servo nem pela lâmina.')]
    for k, t, l1, l2 in nomes_fio:
        e('6  ' + t, [l1] + ([l2] if l2 else []), f[k], {}, 'fios', 3.0)
    e('7  Corpo na base', ['Passe o plugue micro-USB do cabo pelo furo da prateleira e desça o corpo na base:',
                           'as 4 presilhas da base estalam por cima da prateleira. Ligue o cabo no micro-USB do expansor.',
                           'A sobra do cabo fica enrolada embaixo da prateleira, na frente da zona dos plugues.'],
      [USB], {'Corpo (4 presilhas)': 0}, 'geral', 4.5)
    e('8  Teste de bancada', ['Grave o teste_bancada, Monitor Serial a 115200: os LEDs piscam R, Y, G.',
                              'Empurre a lâmina: "chave: apertada". Digite t (servo a 65°) e l (115°).'],
      [], {'Servo': 0}, 'servo_baixo', 3.5)
    e('8  ...liberado', ['Deixe o servo em 115 graus (liberado) para pôr a tampa.'], [], {'Servo': 50}, 'servo_baixo', 2.5)
    e('9  Tampa', ['Vire a tampa e deslize a lingueta no trilho (ponta para o furo do gancho) até o batente.',
                   'Desça a tampa: o garfo da lingueta encaixa no pino do braço e as 4 presilhas estalam nas janelas.',
                   'Cole o adesivo do QR entre os 4 cantos marcados.'], [TAMPA, LING], {'Tampa (4 presilhas)': 0}, 'geral', 4.5)
    e('10.1  Garra', ['Ponha a garra aberta entre as 2 orelhas da dobradiça.'], [GARRA], {}, 'garra')
    e('10.2  Eixo de PLA', ['Empurre o eixo V4-7 pela orelha da frente e pela garra até entrar apertado na orelha de trás.',
                            'A cabeça fica do lado da frente.'], [EIXO], {}, 'garra')
    e('11.1  Teste: fechar', ['Feche a garra e segure: o gancho empurra a lâmina, que deita a alavanca (chave clica).'],
      [], {'Garra': 0}, 'garra')
    e('11.2  Teste: trava', ['Meio segundo depois o servo trava (65°): a lingueta entra no entalhe do gancho. LED vermelho.'],
      [], {'Servo': 0}, 'garra')
    e('11.3  Teste: puxão', ['Puxe a garra: o gancho sobe ~2 mm e para na lingueta. Não abre.'], [], {'Garra': 1.75}, 'garra', 2.0)
    e('11.4  Teste: liberar', ['Volta a garra. Digite l: o servo vai a 115° e a lingueta recua. LED verde.'],
      [], {'Garra': 0, 'Servo': 50}, 'garra')
    e('11.5  Teste: abrir', ['A garra abre livre. Pronto: etiqueta montada.'], [], {'Garra': 60}, 'geral', 3.5)
    oculto = [BASE, CORPO, LAM, TAMPA, GARRA, LING, BRACO, EIXO, ESP, SERVO, CHAVE, ALAV, SEM, PB, QI, USB, CAP] + PAR + list(fios)
    inicio = {'Corpo (4 presilhas)': 70, 'ESP32 (4 presilhas)': 25, 'Semaforo (2 presilhas)': 25, 'Chave (2 presilhas)': 15,
              'Servo (berco)': 30, 'Power bank (nervuras)': 30, 'Tampa (4 presilhas)': 45, 'Garra': 60, 'Servo': 25}
    return E, oculto, inicio


CAMERAS = {   # (alvo, olho) em mm, com o corpo levantado 70 mm nos passos 2 a 6
    'base': ((100.0, 38.0, 5.0), (-40.0, -230.0, 190.0)),
    'alto': ((100.0, 38.0, 95.0), (-40.0, -220.0, 260.0)),
    'chave': ((125.0, 40.0, 100.0), (60.0, -100.0, 230.0)),
    'servo': ((150.0, 45.0, 100.0), (90.0, -90.0, 230.0)),
    'servo_baixo': ((150.0, 40.0, 30.0), (90.0, -100.0, 160.0)),
    'plugues': ((40.0, 30.0, 90.0), (-60.0, -150.0, 220.0)),
    'fios': ((95.0, 45.0, 100.0), (-10.0, -170.0, 270.0)),
    'geral': ((105.0, 38.0, 30.0), (-80.0, -280.0, 260.0)),
    'garra': ((160.0, 25.0, 55.0), (60.0, -150.0, 170.0)),
}


def script(nomes, fios, chave_mec, transparentes):
    E, oculto, inicio = etapas(nomes, fios)
    dados = {'etapas': E, 'oculto': oculto, 'inicio': inicio, 'cameras': CAMERAS, 'ch': chave_mec, 'transparentes': transparentes}
    return MODELO.replace('__DADOS__', repr(json.loads(json.dumps(dados))))


MODELO = r'''"""Tag&Go v4 - montagem passo a passo, peça a peça e jumper a jumper (rodar depois do TagAndGo_v4_SIMULAR)."""
import adsk.core, adsk.fusion, traceback, math, time

D = __DADOS__
FPS = 15


def avisar(ui, msg):
    if globals().get('SILENCIOSO'):
        print(msg)
    else:
        ui.messageBox(msg)


def cor(r, g, b, a=255):
    return adsk.core.Color.create(int(r), int(g), int(b), int(a))


def suave(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lamina_e_alavanca(g):
    CH = D['ch']
    dz = CH['u'] * math.sin(math.radians(max(g, 0.0)))
    s = CH['s'] if dz <= CH['patamar'] else max(0.0, CH['s'] - (dz - CH['patamar']))
    lam = math.degrees(math.atan(s / CH['a']))
    empurra = min(CH['livre'], max(0.0, s * CH['f'] - CH['folga']))
    return lam, CH['amax'] * (1.0 - empurra / CH['livre'])


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    grupo = None
    occs = {}
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        J = {}
        for comp in design.allComponents:
            for col in (comp.joints, comp.asBuiltJoints):
                for i in range(col.count):
                    J[col.item(i).name] = col.item(i)
        if 'Garra' not in J:
            avisar(ui, 'Abra a aba criada pelo TagAndGo_v4_SIMULAR e rode de novo.')
            return
        for o in root.allOccurrences:
            occs.setdefault(o.component.name, []).append(o)
        contato0 = design.isContactAnalysisEnabled
        design.isContactAnalysisEnabled = False

        def mov(n):
            m = J[n].jointMotion
            r = adsk.fusion.RevoluteJointMotion.cast(m)
            return r, (None if r else adsk.fusion.SliderJointMotion.cast(m))

        def ler(n):
            r, s = mov(n)
            return math.degrees(r.rotationValue) if r else s.slideValue * 10.0

        def por(n, v):
            if n not in J:
                return
            try:
                if getattr(J[n], 'isLocked', False):
                    J[n].isLocked = False
            except Exception:
                pass
            r, s = mov(n)
            try:
                (r.rotationLimits if r else s.slideLimits).isRestValueEnabled = False
                if r:
                    r.rotationValue = math.radians(v)
                else:
                    s.slideValue = v / 10.0
            except Exception:
                pass

        def ver(nome, sim):
            for o in occs.get(nome, []):
                try:
                    o.isLightBulbOn = sim
                except Exception:
                    pass

        for c in design.allComponents:
            if c.name in D['transparentes']:
                try:
                    c.opacity = 0.35
                except Exception:
                    pass
        grupo = root.customGraphicsGroups.add()
        hud = []

        def tela(s, px, py, tam, rgb, negrito=False):
            t = grupo.addText(s, 'Arial', 1.0, adsk.core.Matrix3D.create())
            t.color = adsk.fusion.CustomGraphicsSolidColorEffect.create(cor(*rgb))
            try:
                t.isBold = negrito
            except Exception:
                pass
            t.viewPlacement = adsk.fusion.CustomGraphicsViewPlacement.create(
                adsk.core.Point3D.create(0, 0, 0), adsk.fusion.ViewCorners.upperLeftViewCorner, adsk.core.Point2D.create(px, py))
            t.viewScale = adsk.fusion.CustomGraphicsViewScale.create(tam, adsk.core.Point3D.create(0, 0, 0))
            try:
                t.billBoarding = adsk.fusion.CustomGraphicsBillBoard.create(adsk.core.Point3D.create(0, 0, 0))
            except Exception:
                pass
            hud.append(t)

        def escreve(k, n, e):
            for t in hud:
                t.deleteMe()
            del hud[:]
            x0 = 340
            tela('Tag&Go v4  |  montagem passo a passo  (%d de %d)' % (k, n), x0, 34, 16, (200, 200, 210))
            tela(e['t'], x0, 70, 28, (255, 255, 255), True)
            for i, s in enumerate(e['l']):
                tela(s, x0, 106 + i * 26, 19, (225, 225, 230))

        vp = app.activeViewport

        def camera(alvo, olho):
            c = vp.camera
            c.isSmoothTransition = False
            c.target = adsk.core.Point3D.create(alvo[0] / 10.0, alvo[1] / 10.0, alvo[2] / 10.0)
            c.eye = adsk.core.Point3D.create(olho[0] / 10.0, olho[1] / 10.0, olho[2] / 10.0)
            c.upVector = adsk.core.Vector3D.create(0, 0, 1)
            vp.camera = c

        # começo: tudo separado e escondido, menos o que a 1a etapa mostra
        for n in D['oculto']:
            ver(n, False)
        for n, v in D['inicio'].items():
            por(n, v)
        lam, alv = lamina_e_alavanca(D['inicio'].get('Garra', 60))
        por('Lamina da chave', lam)
        por('Alavanca da chave', alv)
        adsk.doEvents()
        cam_atual = None
        total = len(D['etapas'])
        for k, e in enumerate(D['etapas'], 1):
            escreve(k, total, e)
            for n in e['m']:
                ver(n, True)
            ini = {n: ler(n) for n in e['j'] if n in J}
            alvo = D['cameras'][e['cam']]
            cam_ini = cam_atual or alvo
            nq = max(1, int(e['d'] * FPS * globals().get('VELOCIDADE', 1.0)))
            t0 = time.perf_counter()
            for i in range(1, nq + 1):
                t = i / nq
                em = suave(min(1.0, max(0.0, (t - 0.15) / 0.65)))
                ec = suave(min(1.0, t * 2.5))
                camera([cam_ini[0][q] + (alvo[0][q] - cam_ini[0][q]) * ec for q in range(3)],
                       [cam_ini[1][q] + (alvo[1][q] - cam_ini[1][q]) * ec for q in range(3)])
                for n, v in e['j'].items():
                    if n in ini:
                        por(n, ini[n] + (v - ini[n]) * em)
                if 'Garra' in e['j']:
                    lam, alv = lamina_e_alavanca(ler('Garra'))
                    por('Lamina da chave', lam)
                    por('Alavanca da chave', alv)
                adsk.doEvents()
                vp.refresh()
                espera = t0 + i / FPS - time.perf_counter()
                if espera > 0:
                    time.sleep(espera)
            cam_atual = alvo
            if globals().get('CAPTURA'):
                vp.saveAsImageFile('%s/montagem_%02d.png' % (CAPTURA, k), 1280, 720)
        print('montagem: %d etapas' % total)
    except Exception:
        avisar(ui, 'Erro:\n' + traceback.format_exc())
    finally:
        try:
            if grupo:
                grupo.deleteMe()
            for lst in occs.values():
                for o in lst:
                    o.isLightBulbOn = True
            design.isContactAnalysisEnabled = contato0
            adsk.doEvents()
        except Exception:
            pass
'''


def markdown(nomes, fios, caminho):
    """Mesmo roteiro, em texto, para ler na bancada."""
    E, _, _ = etapas(nomes, fios)
    md = ['# Montagem passo a passo (v4)', '',
          'Os mesmos passos da animação `TagAndGo_v4_MONTAGEM_PASSO_A_PASSO` no Fusion (rode antes o `TagAndGo_v4_SIMULAR`; '
          'Shift+S > Run). Peças em PLA: base, corpo (com a lâmina), tampa, garra, eixo, 2 linguetas e 2 braços. '
          'Ligações completas em [`LIGACOES.md`](../1-produto/PT-500_controle_e_energia/LIGACOES.md).', '']
    for k, e in enumerate(E, 1):
        md.append(f'{k}. **{e["t"]}.** ' + ' '.join(s for s in e['l'] if s))
    open(caminho, 'w', encoding='utf-8').write('\n'.join(md) + '\n')
