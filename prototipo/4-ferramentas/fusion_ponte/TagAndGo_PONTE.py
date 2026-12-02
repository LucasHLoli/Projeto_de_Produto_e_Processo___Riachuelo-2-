"""TagAndGo_PONTE - add-in do Fusion 360 para testar os scripts do protótipo de fora do Fusion.

Fica vigiando a pasta %LOCALAPPDATA%\\Temp\\opencode\\fusion_ponte. Cada arquivo cmd_*.py que aparecer lá
é executado DENTRO do Fusion (com app, ui e adsk prontos) e a saída vai para um .out ao lado.
Só lê arquivos dessa pasta local. Para desligar: Shift+S > Add-Ins > TagAndGo_PONTE > Stop.
"""
import adsk.core, adsk.fusion, traceback, threading, os, io, sys, time

PASTA = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Temp', 'opencode', 'fusion_ponte')
EVENTO = 'TagAndGoPonteEvento'
_app = None
_evento = None
_handlers = []
_parar = threading.Event()


class _Executar(adsk.core.CustomEventHandler):
    def notify(self, args):
        caminho = args.additionalInfo
        saida = caminho[:-3] + '.out'
        buf, antigo = io.StringIO(), sys.stdout
        sys.stdout = buf
        try:
            codigo = open(caminho, encoding='utf-8').read()
            ns = {'adsk': adsk, 'app': _app, 'ui': _app.userInterface, '__name__': 'ponte', '__file__': caminho}
            exec(compile(codigo, caminho, 'exec'), ns)
            print('\n#OK')
        except Exception:
            print(traceback.format_exc())
            print('#ERRO')
        finally:
            sys.stdout = antigo
            try:
                os.remove(caminho)
            except Exception:
                pass
            with open(saida, 'w', encoding='utf-8') as f:
                f.write(buf.getvalue())


def _vigiar():
    while not _parar.wait(0.4):
        try:
            for nome in sorted(os.listdir(PASTA)):
                if nome.startswith('cmd_') and nome.endswith('.py') and not nome.endswith('.run.py'):
                    p = os.path.join(PASTA, nome)
                    novo = p[:-3] + '.run.py'
                    os.replace(p, novo)
                    _app.fireCustomEvent(EVENTO, novo)
        except Exception:
            pass


def run(context):
    global _app, _evento
    _app = adsk.core.Application.get()
    os.makedirs(PASTA, exist_ok=True)
    try:
        _app.unregisterCustomEvent(EVENTO)
    except Exception:
        pass
    _evento = _app.registerCustomEvent(EVENTO)
    h = _Executar()
    _evento.add(h)
    _handlers.append(h)
    _parar.clear()
    threading.Thread(target=_vigiar, daemon=True).start()
    with open(os.path.join(PASTA, 'ponte_ligada.txt'), 'w') as f:
        f.write(time.ctime())


def stop(context):
    _parar.set()
    try:
        _evento.remove(_handlers[0])
        _app.unregisterCustomEvent(EVENTO)
    except Exception:
        pass
    try:
        os.remove(os.path.join(PASTA, 'ponte_ligada.txt'))
    except Exception:
        pass
