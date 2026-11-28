"""
Simulador do ESP32 (plano, seção 8).

Faz as mesmas consultas que o firmware: a cada 1 s, um POST /api/esp/<tag_id>/sync
com a chave no cabeçalho X-Tag-Key. Quando o servidor manda "liberar", finge mover
o servo e confirma o comando na consulta seguinte.

Uso (com o servidor rodando, de dentro da pasta servidor):
    python simular_esp32.py TAG-01              pino presente, confirma comandos sozinho
    python simular_esp32.py TAG-01 --sem-pino   começa com a peça retirada

Enquanto roda:
    Enter    tira ou põe o pino (simula a peça sendo retirada ou presa)
    Ctrl+C   desliga o simulador (em 5 s a etiqueta fica offline)

Só usa a biblioteca padrão do Python: não precisa instalar nada.
"""

import argparse
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime

import config

INTERVALO_S = 1.0   # igual ao INTERVALO_MS do firmware
TIMEOUT_S = 3.0     # igual ao TIMEOUT_MS do firmware

# O pino pode ser trocado pela outra thread (a que espera o Enter), por isso fica num dicionário
estado_local = {"pino_presente": True}


def hora():
    return datetime.now().strftime("%H:%M:%S")


def enviar_sync(url, chave, corpo):
    """
    Faz o request HTTP e devolve (codigo_http, corpo_da_resposta_em_dicionario).
    É o mesmo pedido que o ESP32 vai fazer com o HTTPClient.
    """
    pedido = urllib.request.Request(
        url,
        data=json.dumps(corpo).encode("utf-8"),   # o corpo vai como texto JSON
        headers={
            "Content-Type": "application/json",
            "X-Tag-Key": chave,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(pedido, timeout=TIMEOUT_S) as resposta:
            return resposta.status, json.load(resposta)
    except urllib.error.HTTPError as erro:
        # Respostas 4xx e 5xx chegam como exceção no urllib; o corpo ainda tem o JSON do erro
        try:
            return erro.code, json.load(erro)
        except ValueError:
            return erro.code, {}


def esperar_enter():
    """Roda em paralelo: a cada Enter, inverte o pino."""
    for _ in sys.stdin:
        estado_local["pino_presente"] = not estado_local["pino_presente"]
        situacao = "PRESO" if estado_local["pino_presente"] else "RETIRADO"
        print(f"{hora()}  [chave] pino {situacao}")


def main():
    parser = argparse.ArgumentParser(description="Simula o ESP32 de uma etiqueta.")
    parser.add_argument("tag_id", help="ex.: TAG-01")
    parser.add_argument("--sem-pino", action="store_true", help="começa com a peça retirada")
    # 127.0.0.1 em vez de "localhost": no Windows, "localhost" tenta primeiro o IPv6 (::1),
    # que o Flask não escuta, e cada consulta atrasa 1 a 2 s até cair no IPv4.
    parser.add_argument("--servidor", default="http://127.0.0.1:5000",
                        help="endereço do servidor (padrão: http://127.0.0.1:5000)")
    args = parser.parse_args()

    chave = config.CHAVES_ETIQUETAS.get(args.tag_id)
    if chave is None:
        print(f"{args.tag_id} não tem chave no config.py.")
        sys.exit(1)

    url = f"{args.servidor}/api/esp/{args.tag_id}/sync"
    estado_local["pino_presente"] = not args.sem_pino
    ultimo_comando_executado = None   # como no ESP32 recém-ligado
    inicio = time.monotonic()

    print(f"Simulando {args.tag_id} em {url}")
    print("Enter: tira/põe o pino.  Ctrl+C: desliga.\n")
    threading.Thread(target=esperar_enter, daemon=True).start()

    ultimo_estado = None
    sem_resposta = False

    while True:
        comeco_ciclo = time.monotonic()

        corpo = {
            "pino_presente": estado_local["pino_presente"],
            "ultimo_comando_executado": ultimo_comando_executado,
            "rssi": -55,                                   # sinal fictício
            "uptime_s": int(time.monotonic() - inicio),
        }

        try:
            codigo, resposta = enviar_sync(url, chave, corpo)
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            # Igual ao firmware: sem servidor, continua tentando e NUNCA libera sozinho
            if not sem_resposta:
                print(f"{hora()}  sem resposta do servidor, tentando de novo...")
                sem_resposta = True
            time.sleep(INTERVALO_S)
            continue

        if sem_resposta:
            print(f"{hora()}  servidor respondeu de novo")
            sem_resposta = False

        if codigo != 200:
            # 401 (chave errada) ou 404 (etiqueta não existe): erro de configuração
            print(f"{hora()}  erro {codigo}: {resposta.get('mensagem', resposta)}")
            sys.exit(1)

        # Só mostra quando o estado muda, para o terminal não encher de linhas iguais
        if resposta["estado"] != ultimo_estado:
            print(f"{hora()}  estado: {resposta['estado']}")
            ultimo_estado = resposta["estado"]

        comando = resposta.get("comando")
        if comando and comando["id"] != ultimo_comando_executado:
            if comando["acao"] == "liberar":
                print(f"{hora()}  [servo] comando {comando['id']}: liberando a trava")
                # Guarda o id: ele vai como confirmação na PRÓXIMA consulta
                ultimo_comando_executado = comando["id"]
            # Ações desconhecidas são ignoradas, como o plano pede ao ESP32

        # Espera o resto do intervalo de 1 s
        tempo_gasto = time.monotonic() - comeco_ciclo
        time.sleep(max(0.0, INTERVALO_S - tempo_gasto))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSimulador desligado.")
