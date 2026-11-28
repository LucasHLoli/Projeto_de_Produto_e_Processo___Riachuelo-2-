# Servidor do protótipo: como rodar

Servidor Flask com banco SQLite. Ele entrega as páginas, responde a API do contrato e conversa com a etiqueta (ESP32). O contrato completo está em `../plano-desenvolvimento.md`, seção 4.

Todos os comandos abaixo são para o PowerShell, **de dentro desta pasta** (`prototipo/software/servidor`).

## 1. Instalar (uma vez só)

Precisa do Python 3.11 ou mais novo.

Criar o ambiente virtual:

```powershell
python -m venv .venv
```

Ativar (deve aparecer `(.venv)` no começo da linha; repetir em todo terminal novo):

```powershell
.\.venv\Scripts\Activate.ps1
```

Se o Windows disser que a execução de scripts está desabilitada, rodar uma vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e ativar de novo.

Instalar as bibliotecas:

```powershell
pip install -r requirements.txt
```

Quem usa o `uv` pode trocar os dois comandos por `uv venv` e `uv pip install -r requirements.txt`.

## 2. Ligar o servidor

```powershell
python app.py
```

| Endereço | O que é |
|---|---|
| `http://localhost:5000/` | Redireciona para o painel |
| `http://localhost:5000/painel` | Painel do vendedor (`templates/painel.html`) |
| `http://localhost:5000/pagar/TAG-01` | Página do cliente (`templates/pagar.html`) |
| `http://localhost:5000/qr/TAG-01` | Imagem do QR que leva à página do cliente |
| `http://localhost:5000/api/...` | API do contrato (plano, seção 4.3) |

Enquanto `templates/painel.html` e `templates/pagar.html` não existirem, essas rotas mostram um texto "em construção". Assim que os arquivos forem criados, o servidor passa a usá-los sozinho; não é preciso mexer no `app.py`.

Para apagar o banco e começar do zero (volta para os 3 produtos e a `TAG-01` de exemplo):

```powershell
python app.py --reset
```

O banco é o arquivo `tagandgo.db`, criado nesta pasta. Ele fica fora do git.

## 3. Simular a etiqueta (sem hardware)

Num **segundo terminal**, também com o ambiente ativado:

```powershell
python simular_esp32.py TAG-01
```

Ele faz o mesmo que o ESP32: consulta o servidor a cada 1 s, avisa que a peça está presa e, quando há um pagamento, "libera" a trava e confirma.

| Tecla ou opção | Efeito |
|---|---|
| `--sem-pino` | Começa com a peça retirada (estado `livre`) |
| Enter | Tira ou põe o pino (peça retirada ou presa de novo) |
| Ctrl+C | Desliga a etiqueta: em 5 s ela aparece offline |

Sem o simulador ligado, a etiqueta fica **offline** e o pagamento dá erro `409 etiqueta_offline`. É o comportamento certo.

## 4. Testar a API pelo PowerShell

Num terceiro terminal (o servidor e o simulador ligados):

Ver a etiqueta:

```powershell
Invoke-RestMethod http://localhost:5000/api/etiquetas/TAG-01
```

Pagar:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:5000/api/etiquetas/TAG-01/pagamentos -ContentType "application/json" -Body '{"metodo":"pix"}'
```

Resetar a etiqueta:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:5000/api/etiquetas/TAG-01/resetar -ContentType "application/json" -Body '{}'
```

## 5. Abrir pelo celular

1. Ver o IP do notebook com `ipconfig` (linha "Endereço IPv4" do adaptador **Wi-Fi**).
2. Colocar esse IP no `URL_BASE` do `config.py`, **salvar** e **reiniciar** o servidor (o `config.py` só é lido quando o servidor liga).
3. Celular e notebook no **mesmo Wi-Fi**. No celular, abrir `http://<ip>:5000/pagar/TAG-01` ou ler o QR de `/qr/TAG-01`.

Se o celular não abrir:

| Sintoma | Causa provável |
|---|---|
| Fica carregando e dá `ERR_CONNECTION_TIMED_OUT` | `URL_BASE` errado (QR com IP antigo) ou o Firewall do Windows bloqueando. Liberar só a porta 5000 em redes privadas (PowerShell **como administrador**): `New-NetFirewallRule -DisplayName "Flask prototipo (porta 5000)" -Direction Inbound -Protocol TCP -LocalPort 5000 -Action Allow -Profile Private`. O Wi-Fi precisa estar como rede **Privada** |
| `ERR_TOO_MANY_RETRIES` | Navegador **Edge** do celular. Usar Chrome (Android) ou Safari (iPhone). Ver o plano, seção 9 |
| Nenhuma linha nova aparece no terminal do servidor | O pedido não está chegando: conferir IP, Wi-Fi do celular e firewall |

Teste rápido: se outro aparelho (tablet, outro celular) abre e o seu não, o problema é no seu celular (navegador, VPN, DNS privado).

## 6. Arquivos e donos

| Arquivo | Dono | O que faz |
|---|---|---|
| `app.py` | Pedro | Rotas: lê o pedido, chama o `db.py`, devolve a resposta |
| `db.py` | Pedro | Banco SQLite e regras de estado (plano, seção 4.5) |
| `config.py` | Pedro | IP do notebook, limite de online e chaves das etiquetas |
| `simular_esp32.py` | Pedro | Finge ser a etiqueta |
| `requirements.txt` | Pedro | Bibliotecas: `flask` e `qrcode[pil]` |
| `templates/` | Matheus | `pagar.html` e `painel.html` |
| `static/` | Matheus | CSS, JavaScript e imagens (fotos em `static/produtos/<sku>.jpg`) |

Nas páginas, chamar a API sempre com caminho relativo (`fetch("/api/...")`), nunca com o IP escrito no código (plano, seção 5.1).
