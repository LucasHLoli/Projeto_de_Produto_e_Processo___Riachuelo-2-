"""
Banco de dados do protótipo (SQLite).

Este arquivo só sabe de banco: não conhece rotas, requests nem códigos HTTP.
O app.py chama as funções daqui e transforma o resultado em resposta HTTP.

Quando uma regra do contrato impede a operação (etiqueta offline, já paga...),
as funções levantam ErroRegra com o código do contrato. O app.py captura o erro
e escolhe o código HTTP.

Seções do plano usadas aqui: 4.2 (objetos), 4.3 (erros), 4.5 (estados) e 6 (tabelas).
"""

import sqlite3
import time
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

import config

# O banco fica sempre ao lado deste arquivo, de onde quer que o servidor seja rodado
CAMINHO_BANCO = Path(__file__).parent / "tagandgo.db"


class ErroRegra(Exception):
    """Uma regra do contrato impediu a operação. O código é o do contrato (ex.: "ja_paga")."""

    def __init__(self, codigo, mensagem):
        super().__init__(mensagem)
        self.codigo = codigo
        self.mensagem = mensagem


# ---------------------------------------------------------------------------
# Conexão e transações
# ---------------------------------------------------------------------------

def conectar():
    # isolation_level=None: nós mesmos abrimos e fechamos as transações (BEGIN / COMMIT)
    conexao = sqlite3.connect(CAMINHO_BANCO, isolation_level=None, timeout=5)
    conexao.row_factory = sqlite3.Row            # cada linha pode virar um dicionário
    conexao.execute("PRAGMA foreign_keys = ON")  # liga a checagem das chaves estrangeiras
    return conexao


@contextmanager
def leitura():
    """Abre uma conexão só para ler e garante que ela seja fechada."""
    conexao = conectar()
    try:
        yield conexao
    finally:
        conexao.close()


@contextmanager
def transacao():
    """
    Abre uma conexão para ESCREVER. Ou grava tudo (COMMIT) ou nada (ROLLBACK).

    BEGIN IMMEDIATE reserva o banco para escrita logo no começo. Se dois pedidos
    chegarem juntos (ex.: clique duplo em "Pagar"), o segundo espera o primeiro
    terminar e só então lê o estado. Assim ele vê "paga" e recebe "ja_paga".
    """
    conexao = conectar()
    comecou = False
    try:
        conexao.execute("BEGIN IMMEDIATE")
        comecou = True
        yield conexao
        conexao.execute("COMMIT")
    except BaseException:
        if comecou:
            conexao.execute("ROLLBACK")
        raise
    finally:
        conexao.close()


# ---------------------------------------------------------------------------
# Criação do banco e dados de exemplo
# ---------------------------------------------------------------------------

def criar_tabelas():
    with transacao() as conexao:
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS produtos (
                sku            TEXT PRIMARY KEY,
                nome           TEXT NOT NULL,
                preco_centavos INTEGER NOT NULL CHECK (preco_centavos >= 0),
                tamanho        TEXT,
                cor            TEXT,
                imagem_url     TEXT
            )
        """)
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS etiquetas (
                tag_id         TEXT PRIMARY KEY,
                sku            TEXT REFERENCES produtos(sku),
                estado         TEXT NOT NULL DEFAULT 'livre'
                               CHECK (estado IN ('livre', 'travada', 'paga', 'liberada')),
                pino_presente  INTEGER NOT NULL DEFAULT 0 CHECK (pino_presente IN (0, 1)),
                ultimo_contato TEXT,
                rssi           INTEGER,
                uptime_s       INTEGER
            )
        """)
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS pagamentos (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                tag_id         TEXT NOT NULL REFERENCES etiquetas(tag_id),
                sku            TEXT NOT NULL REFERENCES produtos(sku),
                metodo         TEXT NOT NULL CHECK (metodo IN ('pix', 'cartao')),
                valor_centavos INTEGER NOT NULL,
                criado_em      TEXT NOT NULL
            )
        """)
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS comandos (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                tag_id       TEXT NOT NULL REFERENCES etiquetas(tag_id),
                acao         TEXT NOT NULL,
                status       TEXT NOT NULL DEFAULT 'pendente'
                             CHECK (status IN ('pendente', 'executado', 'cancelado')),
                criado_em    TEXT NOT NULL,
                executado_em TEXT
            )
        """)
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS eventos (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                tag_id    TEXT NOT NULL REFERENCES etiquetas(tag_id),
                tipo      TEXT NOT NULL,
                detalhe   TEXT NOT NULL DEFAULT '',
                criado_em TEXT NOT NULL
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS leituras (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                tag_id    TEXT NOT NULL REFERENCES etiquetas(tag_id),
                sku       TEXT REFERENCES produtos(sku),
                telefone  TEXT,
                criado_em TEXT NOT NULL
            )
        """)

        # Os ids de comando nunca voltam a 1, nem depois do --reset (plano, pendência 13.2).
        # A contagem do AUTOINCREMENT fica na tabela interna sqlite_sequence. Num banco novo,
        # ela ainda não tem a linha 'comandos': escrevemos o horário atual em segundos como
        # ponto de partida. O primeiro comando fica com algo como 1795897001, e um ESP32 que
        # lembre um id de antes do reset nunca recebe um id igual ao que já executou.
        conexao.execute(
            "INSERT INTO sqlite_sequence (name, seq) "
            "SELECT 'comandos', ? "
            "WHERE NOT EXISTS (SELECT 1 FROM sqlite_sequence WHERE name = 'comandos')",
            (int(time.time()),),
        )


PRODUTOS_EXEMPLO = [
    ("CAM-001", "Camisa de linho manga curta", 12990, "M", "Azul", "/static/produtos/CAM-001.jpg"),
    ("CAL-001", "Calça jeans reta", 18990, "40", "Azul-escuro", "/static/produtos/CAL-001.jpg"),
    ("CIN-001", "Cinto de couro", 7990, "U", "Marrom", "/static/produtos/CIN-001.jpg"),
]


def carregar_exemplos():
    """Carrega 3 produtos e a TAG-01 (com o primeiro produto), só se o banco estiver vazio."""
    with transacao() as conexao:
        quantidade = conexao.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
        if quantidade > 0:
            return
        conexao.executemany(
            "INSERT INTO produtos (sku, nome, preco_centavos, tamanho, cor, imagem_url) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            PRODUTOS_EXEMPLO,
        )
        conexao.execute(
            "INSERT INTO etiquetas (tag_id, sku, estado, pino_presente) VALUES (?, ?, 'livre', 0)",
            ("TAG-01", "CAM-001"),
        )


def inicializar():
    """Chamar uma vez quando o servidor liga."""
    criar_tabelas()
    carregar_exemplos()


def apagar_banco():
    """Usado pelo `python app.py --reset`."""
    CAMINHO_BANCO.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# Ajudantes
# ---------------------------------------------------------------------------

def agora():
    """Data e hora atual em ISO 8601 com fuso, ex.: 2026-11-28T16:03:22-03:00."""
    return datetime.now().astimezone().isoformat(timespec="seconds")


def formatar_reais(centavos):
    """12990 -> "R$ 129,90" (só para o texto dos eventos; a página formata sozinha)."""
    texto = f"{centavos / 100:,.2f}"                     # "1,299.90"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return "R$ " + texto


def esta_online(ultimo_contato):
    if ultimo_contato is None:
        return False
    diferenca = datetime.now().astimezone() - datetime.fromisoformat(ultimo_contato)
    return diferenca <= timedelta(seconds=config.LIMITE_ONLINE_S)


def montar_produto(linha):
    return dict(linha) if linha is not None else None


def montar_etiqueta(conexao, linha):
    """Transforma uma linha da tabela etiquetas no objeto Etiqueta do contrato (seção 4.2)."""
    produto = None
    if linha["sku"] is not None:
        produto = montar_produto(
            conexao.execute("SELECT * FROM produtos WHERE sku = ?", (linha["sku"],)).fetchone()
        )
    return {
        "tag_id": linha["tag_id"],
        "estado": linha["estado"],
        "online": esta_online(linha["ultimo_contato"]),
        "pino_presente": bool(linha["pino_presente"]),
        "ultimo_contato": linha["ultimo_contato"],
        "produto": produto,
    }


def ler_etiqueta(conexao, tag_id):
    linha = conexao.execute("SELECT * FROM etiquetas WHERE tag_id = ?", (tag_id,)).fetchone()
    if linha is None:
        raise ErroRegra("etiqueta_nao_encontrada", "Etiqueta não encontrada.")
    return linha


def registrar_evento(conexao, tag_id, tipo, detalhe=""):
    conexao.execute(
        "INSERT INTO eventos (tag_id, tipo, detalhe, criado_em) VALUES (?, ?, ?, ?)",
        (tag_id, tipo, detalhe, agora()),
    )


def cancelar_comandos_pendentes(conexao, tag_id):
    conexao.execute(
        "UPDATE comandos SET status = 'cancelado' WHERE tag_id = ? AND status = 'pendente'",
        (tag_id,),
    )


def comando_pendente(conexao, tag_id):
    return conexao.execute(
        "SELECT id, acao FROM comandos WHERE tag_id = ? AND status = 'pendente' "
        "ORDER BY id DESC LIMIT 1",
        (tag_id,),
    ).fetchone()


# ---------------------------------------------------------------------------
# A ÚNICA função que muda o estado de uma etiqueta (plano, seção 6)
# ---------------------------------------------------------------------------

# Tabela da seção 4.5: (estado atual, novo estado) -> evento registrado
TRANSICOES = {
    ("livre", "travada"): "pino_inserido",
    ("travada", "paga"): "pagamento",
    ("paga", "liberada"): "liberada",
    ("liberada", "livre"): "pino_removido",
    ("travada", "livre"): "remocao_sem_pagamento",
    ("paga", "livre"): "pino_removido",
}


def mudar_estado(conexao, tag_id, novo_estado, detalhe="", reset=False, evento=None):
    """
    Aplica a tabela da seção 4.5 e grava o evento.

    - reset=True: permitido a partir de qualquer estado, e o evento é "reset".
    - evento: troca o nome do evento de uma transição permitida
      (ex.: travada -> paga pela liberação manual grava "liberacao_manual").
    - Quando a etiqueta vai para "livre" (ou é resetada), os comandos pendentes
      são cancelados. Sem isso, um "liberar" antigo poderia abrir a etiqueta
      depois que outra peça fosse presa (plano, pendência 13.1).
    """
    atual = ler_etiqueta(conexao, tag_id)["estado"]

    if reset:
        tipo_evento = "reset"
    elif atual == novo_estado:
        return  # nada muda
    elif (atual, novo_estado) in TRANSICOES:
        tipo_evento = TRANSICOES[(atual, novo_estado)]
    else:
        # Erro de programação: nenhuma rota deveria pedir esta mudança
        raise ValueError(f"Transição não permitida: {atual} -> {novo_estado}")

    # Mesma transição, outro motivo (ex.: travada -> paga pela liberação manual)
    if evento and not reset:
        tipo_evento = evento

    if reset or novo_estado == "livre":
        cancelar_comandos_pendentes(conexao, tag_id)

    conexao.execute("UPDATE etiquetas SET estado = ? WHERE tag_id = ?", (novo_estado, tag_id))
    registrar_evento(conexao, tag_id, tipo_evento, detalhe)


# ---------------------------------------------------------------------------
# Consultas (usadas pelas rotas GET)
# ---------------------------------------------------------------------------

def listar_produtos():
    with leitura() as conexao:
        linhas = conexao.execute("SELECT * FROM produtos ORDER BY sku").fetchall()
        return [montar_produto(linha) for linha in linhas]


def buscar_etiqueta(tag_id):
    """Devolve o objeto Etiqueta, ou None se ela não existir."""
    with leitura() as conexao:
        linha = conexao.execute("SELECT * FROM etiquetas WHERE tag_id = ?", (tag_id,)).fetchone()
        if linha is None:
            return None
        return montar_etiqueta(conexao, linha)


def listar_etiquetas():
    with leitura() as conexao:
        linhas = conexao.execute("SELECT * FROM etiquetas ORDER BY tag_id").fetchall()
        return [montar_etiqueta(conexao, linha) for linha in linhas]


def listar_eventos(tag_id=None, limite=50):
    """Do mais novo ao mais velho. Sem tag_id, traz os eventos de todas as etiquetas."""
    with leitura() as conexao:
        if tag_id:
            linhas = conexao.execute(
                "SELECT * FROM eventos WHERE tag_id = ? ORDER BY id DESC LIMIT ?",
                (tag_id, limite),
            ).fetchall()
        else:
            linhas = conexao.execute(
                "SELECT * FROM eventos ORDER BY id DESC LIMIT ?", (limite,)
            ).fetchall()
        return [dict(linha) for linha in linhas]


# ---------------------------------------------------------------------------
# Operações (usadas pelas rotas POST e PUT)
# ---------------------------------------------------------------------------

def registrar_pagamento(tag_id, metodo):
    """
    Registra o pagamento e cria o comando "liberar".
    As condições são verificadas na ordem da seção 4.3; vale o primeiro erro.
    """
    with transacao() as conexao:
        etiqueta = ler_etiqueta(conexao, tag_id)

        if not esta_online(etiqueta["ultimo_contato"]):
            raise ErroRegra("etiqueta_offline", "Etiqueta sem conexão. Procure um atendente.")
        if etiqueta["estado"] == "livre":
            raise ErroRegra("sem_peca", "Esta etiqueta não está presa a nenhuma peça.")
        if etiqueta["sku"] is None:
            raise ErroRegra("sem_produto", "Esta etiqueta não tem produto associado.")
        if etiqueta["estado"] in ("paga", "liberada"):
            raise ErroRegra("ja_paga", "Esta peça já foi paga.")

        # O valor é copiado do produto AGORA: se o preço mudar depois, o comprovante não muda
        produto = conexao.execute(
            "SELECT * FROM produtos WHERE sku = ?", (etiqueta["sku"],)
        ).fetchone()
        valor = produto["preco_centavos"]
        criado_em = agora()

        cursor = conexao.execute(
            "INSERT INTO pagamentos (tag_id, sku, metodo, valor_centavos, criado_em) "
            "VALUES (?, ?, ?, ?, ?)",
            (tag_id, etiqueta["sku"], metodo, valor, criado_em),
        )
        pagamento_id = cursor.lastrowid

        mudar_estado(conexao, tag_id, "paga", f"{metodo}, {formatar_reais(valor)}")

        cursor = conexao.execute(
            "INSERT INTO comandos (tag_id, acao, criado_em) VALUES (?, 'liberar', ?)",
            (tag_id, criado_em),
        )
        registrar_evento(conexao, tag_id, "comando_enviado", f"comando {cursor.lastrowid}")

        return {
            "pagamento_id": pagamento_id,
            "tag_id": tag_id,
            "metodo": metodo,
            "valor_centavos": valor,
            "criado_em": criado_em,
            "estado_etiqueta": "paga",
        }


def resetar_etiqueta(tag_id):
    """Cancela comandos pendentes e volta para "travada" (pino presente) ou "livre"."""
    with transacao() as conexao:
        etiqueta = ler_etiqueta(conexao, tag_id)
        novo_estado = "travada" if etiqueta["pino_presente"] else "livre"
        mudar_estado(conexao, tag_id, novo_estado, reset=True)
        return montar_etiqueta(conexao, ler_etiqueta(conexao, tag_id))


def liberar_manual(tag_id):
    """
    Liberação manual pelo painel: cria o comando "liberar" SEM registrar pagamento.
    Usa a mesma transição travada -> paga, então o ESP32 e a confirmação
    (paga -> liberada) funcionam exatamente como num pagamento.
    """
    with transacao() as conexao:
        etiqueta = ler_etiqueta(conexao, tag_id)

        if not esta_online(etiqueta["ultimo_contato"]):
            raise ErroRegra("etiqueta_offline", "Etiqueta sem conexão. Não dá para destravar agora.")
        if etiqueta["estado"] == "livre":
            raise ErroRegra("sem_peca", "Esta etiqueta não está presa a nenhuma peça.")
        if etiqueta["estado"] in ("paga", "liberada"):
            raise ErroRegra("ja_liberando", "A etiqueta já está liberando ou já foi liberada.")

        mudar_estado(conexao, tag_id, "paga", "pelo painel, sem pagamento", evento="liberacao_manual")

        cursor = conexao.execute(
            "INSERT INTO comandos (tag_id, acao, criado_em) VALUES (?, 'liberar', ?)",
            (tag_id, agora()),
        )
        registrar_evento(conexao, tag_id, "comando_enviado", f"comando {cursor.lastrowid}")
        return montar_etiqueta(conexao, ler_etiqueta(conexao, tag_id))


def registrar_leitura(tag_id):
    """Grava que a página da etiqueta foi aberta, com o produto daquele momento."""
    with transacao() as conexao:
        etiqueta = ler_etiqueta(conexao, tag_id)
        cursor = conexao.execute(
            "INSERT INTO leituras (tag_id, sku, criado_em) VALUES (?, ?, ?)",
            (tag_id, etiqueta["sku"], agora()),
        )
        return {"leitura_id": cursor.lastrowid}


def salvar_telefone(tag_id, leitura_id, telefone):
    """Guarda só os dígitos (DDD + número) na leitura já registrada."""
    digitos = "".join(c for c in str(telefone or "") if c in "0123456789")
    if len(digitos) not in (10, 11):
        raise ErroRegra("telefone_invalido", "Informe o número com DDD.")
    with transacao() as conexao:
        cursor = conexao.execute(
            "UPDATE leituras SET telefone = ? WHERE id = ? AND tag_id = ?",
            (digitos, leitura_id, tag_id),
        )
        if cursor.rowcount == 0:
            raise ErroRegra("leitura_nao_encontrada", "Leitura não encontrada.")
        return {"leitura_id": leitura_id}


def trocar_produto(tag_id, sku):
    with transacao() as conexao:
        etiqueta = ler_etiqueta(conexao, tag_id)

        produto = conexao.execute("SELECT * FROM produtos WHERE sku = ?", (sku,)).fetchone()
        if produto is None:
            raise ErroRegra("produto_nao_encontrado", "Produto não encontrado.")
        if etiqueta["estado"] == "paga":
            raise ErroRegra("etiqueta_em_uso", "A etiqueta está liberando uma peça paga.")

        conexao.execute("UPDATE etiquetas SET sku = ? WHERE tag_id = ?", (sku, tag_id))
        registrar_evento(conexao, tag_id, "produto_trocado", sku)
        return montar_etiqueta(conexao, ler_etiqueta(conexao, tag_id))


def sincronizar(tag_id, pino_presente, ultimo_comando_executado, rssi=None, uptime_s=None):
    """
    Consulta do ESP32 (seção 4.4). Ordem:
    1. guarda o contato (hora, sinal, tempo ligado, pino);
    2. aceita a confirmação do comando pendente (paga -> liberada);
    3. aplica o que a chave mostra (pino entrou ou saiu);
    4. responde o estado e o comando pendente, que é reenviado até ser confirmado.
    """
    with transacao() as conexao:
        ler_etiqueta(conexao, tag_id)  # erro se não existir

        # 1. Contato
        conexao.execute(
            "UPDATE etiquetas SET ultimo_contato = ?, rssi = ?, uptime_s = ? WHERE tag_id = ?",
            (agora(), rssi, uptime_s, tag_id),
        )
        if pino_presente is not None:
            conexao.execute(
                "UPDATE etiquetas SET pino_presente = ? WHERE tag_id = ?",
                (1 if pino_presente else 0, tag_id),
            )

        # 2. Confirmação: só vale para o comando que ainda está pendente.
        #    Confirmações repetidas não encontram nada pendente e são ignoradas.
        pendente = comando_pendente(conexao, tag_id)
        if pendente is not None and ultimo_comando_executado == pendente["id"]:
            conexao.execute(
                "UPDATE comandos SET status = 'executado', executado_em = ? WHERE id = ?",
                (agora(), pendente["id"]),
            )
            if ler_etiqueta(conexao, tag_id)["estado"] == "paga":
                mudar_estado(conexao, tag_id, "liberada")

        # 3. O que a chave mostra
        estado = ler_etiqueta(conexao, tag_id)["estado"]
        if pino_presente is True and estado == "livre":
            mudar_estado(conexao, tag_id, "travada")
        elif pino_presente is False and estado != "livre":
            mudar_estado(conexao, tag_id, "livre")

        # 4. Resposta
        estado = ler_etiqueta(conexao, tag_id)["estado"]
        pendente = comando_pendente(conexao, tag_id)
        comando = {"id": pendente["id"], "acao": pendente["acao"]} if pendente else None
        return {"estado": estado, "comando": comando}
