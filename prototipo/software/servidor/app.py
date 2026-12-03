"""
Servidor Flask do protótipo (back-end).

Este arquivo só sabe de HTTP: lê o que chegou no pedido, chama uma função do
db.py e transforma o resultado em resposta. As regras e o SQL ficam no db.py.

Rodar:          python app.py
Banco do zero:  python app.py --reset
"""

import io
import sys
from pathlib import Path

import qrcode
from flask import Flask, redirect, render_template, request, send_file, url_for

import config
import db

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Erros: código HTTP + {"erro": ..., "mensagem": ...} (seção 4.1)
# ---------------------------------------------------------------------------

# Código de erro do contrato -> código HTTP
STATUS_DOS_ERROS = {
    "etiqueta_nao_encontrada": 404,
    "produto_nao_encontrado": 404,
    "etiqueta_offline": 409,
    "sem_peca": 409,
    "sem_produto": 409,
    "ja_paga": 409,
    "etiqueta_em_uso": 409,
    "ja_liberando": 409,
    "telefone_invalido": 400,
    "leitura_nao_encontrada": 404,
}


def erro(status, codigo, mensagem):
    return {"erro": codigo, "mensagem": mensagem}, status


@app.errorhandler(db.ErroRegra)
def tratar_erro_regra(e):
    """
    Qualquer ErroRegra levantado pelo db.py, em qualquer rota, cai aqui.
    Assim as rotas não precisam de try/except: só chamam o db.py.
    """
    return erro(STATUS_DOS_ERROS.get(e.codigo, 409), e.codigo, e.mensagem)


# ---------------------------------------------------------------------------
# 4.1 Rotas de página
# ---------------------------------------------------------------------------

@app.route("/")
def inicio():
    return redirect(url_for("painel"))


def template_existe(nome):
    return (Path(app.root_path) / "templates" / nome).exists()


@app.route("/painel")
def painel():
    # Usa o painel.html da Pessoa A assim que ele existir, sem precisar mudar este arquivo.
    # Até lá, usa o painel de teste (que só existe no computador do Pedro, fora do git).
    for nome in ("painel.html", "painel_teste.html"):
        if template_existe(nome):
            return render_template(nome)
    return "Painel em construção (falta templates/painel.html)"


@app.route("/pagar/<tag_id>")
def pagar(tag_id):
    # Usa o pagar.html da Pessoa A assim que ele existir, sem precisar mudar este arquivo
    if template_existe("pagar.html"):
        return render_template("pagar.html", tag_id=tag_id)
    return f"Página de pagamento da etiqueta {tag_id} (em construção: falta templates/pagar.html)"


@app.route("/qr/<tag_id>")
def qr(tag_id):
    # 1. Só gera QR para etiqueta que existe
    if db.buscar_etiqueta(tag_id) is None:
        return erro(404, "etiqueta_nao_encontrada", "Etiqueta não encontrada.")

    # 2. O endereço que o celular vai abrir ao ler o QR
    endereco = config.URL_BASE + "/pagar/" + tag_id

    # 3. Gera a imagem. border=4 é a margem branca que os leitores precisam (plano, seção 9)
    imagem = qrcode.make(endereco, box_size=10, border=4)

    # 4. Salva a imagem num "arquivo" na memória e devolve como PNG
    memoria = io.BytesIO()
    imagem.save(memoria, format="PNG")
    memoria.seek(0)  # volta para o começo, senão o Flask lê a partir do fim e envia nada
    return send_file(memoria, mimetype="image/png")


# ---------------------------------------------------------------------------
# 4.3 Rotas usadas pela página e pelo painel
# ---------------------------------------------------------------------------

@app.route("/api/etiquetas/<tag_id>", methods=["GET"])
def ver_etiqueta(tag_id):
    etiqueta = db.buscar_etiqueta(tag_id)
    if etiqueta is None:
        return erro(404, "etiqueta_nao_encontrada", "Etiqueta não encontrada.")
    return etiqueta


@app.route("/api/etiquetas", methods=["GET"])
def listar_etiquetas():
    return db.listar_etiquetas()


@app.route("/api/etiquetas/<tag_id>/pagamentos", methods=["POST"])
def registrar_pagamento(tag_id):
    corpo = request.get_json(silent=True) or {}
    metodo = corpo.get("metodo")

    # Conferência de formato: não precisa do banco, fica aqui na rota
    if metodo not in ("pix", "cartao"):
        return erro(400, "metodo_invalido", "Escolha Pix ou cartão.")

    # As regras (offline, sem peça, sem produto, já paga) ficam no db.py
    return db.registrar_pagamento(tag_id, metodo), 201


@app.route("/api/etiquetas/<tag_id>/leituras", methods=["POST"])
def registrar_leitura(tag_id):
    return db.registrar_leitura(tag_id), 201


@app.route("/api/etiquetas/<tag_id>/leituras/<int:leitura_id>/telefone", methods=["PUT"])
def salvar_telefone(tag_id, leitura_id):
    corpo = request.get_json(silent=True) or {}
    return db.salvar_telefone(tag_id, leitura_id, corpo.get("telefone"))


@app.route("/api/etiquetas/<tag_id>/resetar", methods=["POST"])
def resetar_etiqueta(tag_id):
    return db.resetar_etiqueta(tag_id)


@app.route("/api/etiquetas/<tag_id>/liberar", methods=["POST"])
def liberar_etiqueta(tag_id):
    # Liberação manual pelo painel, sem pagamento (plano v0.2)
    return db.liberar_manual(tag_id)


@app.route("/api/etiquetas/<tag_id>/produto", methods=["PUT"])
def trocar_produto(tag_id):
    corpo = request.get_json(silent=True) or {}
    return db.trocar_produto(tag_id, corpo.get("sku"))


@app.route("/api/produtos", methods=["GET"])
def listar_produtos():
    return db.listar_produtos()


@app.route("/api/eventos", methods=["GET"])
def listar_eventos():
    # Parâmetros de consulta: ?tag_id=TAG-01&limite=50 (chegam como texto)
    tag_id = request.args.get("tag_id")                        # None se não vier
    limite = request.args.get("limite", default=50, type=int)  # texto -> número
    return db.listar_eventos(tag_id, limite)


# ---------------------------------------------------------------------------
# 4.4 Rota usada pelo ESP32
# ---------------------------------------------------------------------------

@app.route("/api/esp/<tag_id>/sync", methods=["POST"])
def sincronizar(tag_id):
    chave = config.CHAVES_ETIQUETAS.get(tag_id)
    if chave is None:
        return erro(404, "etiqueta_nao_encontrada", "Etiqueta não encontrada.")

    # A chave vem no cabeçalho X-Tag-Key (seção 6 do notebook)
    if request.headers.get("X-Tag-Key") != chave:
        return erro(401, "chave_invalida", "Chave da etiqueta inválida.")

    corpo = request.get_json(silent=True) or {}
    return db.sincronizar(
        tag_id,
        pino_presente=corpo.get("pino_presente"),
        ultimo_comando_executado=corpo.get("ultimo_comando_executado"),
        rssi=corpo.get("rssi"),
        uptime_s=corpo.get("uptime_s"),
    )


if __name__ == "__main__":
    if "--reset" in sys.argv:
        db.apagar_banco()
        print("Banco apagado. Recarregando os dados de exemplo.")
    db.inicializar()
    app.run(host="0.0.0.0", port=5000, threaded=True)
