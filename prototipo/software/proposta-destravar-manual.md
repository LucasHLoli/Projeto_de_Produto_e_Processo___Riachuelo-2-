# Proposta: destravar manualmente pelo painel (plano v0.2)

De: Matheus (Pessoa A) · Para: Pedro (Pessoa B) · 29/11/2026

O painel ganhou um botão **Destravar**, que solta a peça sem pagamento (útil na demonstração e se algo travar). Ele chama uma rota que **ainda não existe no servidor**. Enquanto ela não existir, o botão só mostra o aviso "O servidor ainda não tem a rota de destravar".

O código abaixo foi testado numa cópia do servidor, com o simulador: o servo se moveu, a etiqueta foi para `liberada` e **nenhum pagamento foi gravado**.

## 1. Mudança no contrato (seção 4)

**4.3, nova linha na tabela de rotas:**

| Método e rota | Corpo enviado | Resposta de sucesso | Erros |
|---|---|---|---|
| `POST /api/etiquetas/<tag_id>/liberar` | `{}` | `200` + Etiqueta | `404 etiqueta_nao_encontrada`, `409 etiqueta_offline`, `409 sem_peca`, `409 ja_liberando` |

Mesmas condições do pagamento, na mesma ordem: offline → `etiqueta_offline`; `livre` → `sem_peca`; `paga` ou `liberada` → `ja_liberando`. Não exige produto associado.

**Tipos de evento:** acrescentar `liberacao_manual`.

**4.5, tabela de estados, nova linha:**

| De | Para | O que provoca | Evento |
|---|---|---|---|
| `travada` | `paga` | `POST .../liberar` aceito. Cria um comando `liberar` pendente, **sem** registrar pagamento | `liberacao_manual`, `comando_enviado` |

A partir daí é igual ao pagamento: o ESP32 confirma, a etiqueta vai para `liberada`. **O firmware não muda.**

Efeito colateral: se alguém abrir a página do cliente nesse meio-tempo, verá "Esta peça já foi paga" (o estado é `paga`). Aceitável para o protótipo.

## 2. `db.py`

**a) `mudar_estado` ganha o parâmetro `evento`**, para usar a transição `travada → paga` com outro evento:

```python
def mudar_estado(conexao, tag_id, novo_estado, detalhe="", reset=False, evento=None):
```

e, logo depois do `raise ValueError(...)`:

```python
    # Mesma transição, outro motivo (ex.: travada -> paga pela liberação manual)
    if evento and not reset:
        tipo_evento = evento
```

**b) Função nova** (pode ficar antes de `trocar_produto`):

```python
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
```

## 3. `app.py`

**a)** Em `STATUS_DOS_ERROS`, acrescentar:

```python
    "ja_liberando": 409,
```

**b)** Rota nova (pode ficar antes da rota `/produto`):

```python
@app.route("/api/etiquetas/<tag_id>/liberar", methods=["POST"])
def liberar_etiqueta(tag_id):
    # Liberação manual pelo painel, sem pagamento (plano v0.2)
    return db.liberar_manual(tag_id)
```

## 4. Testes feitos

| Situação | Resultado |
|---|---|
| `travada` e online → Destravar | Evento `liberacao_manual` + `comando_enviado`; simulador moveu o servo; estado `liberada`; 0 pagamentos no banco |
| Chamar de novo com `liberada` | `409 ja_liberando` |
| Simulador desligado | `409 etiqueta_offline` |
| Servidor sem a rota nova | Painel mostra o aviso de que a rota falta, sem quebrar |

Teste pelo PowerShell, sem o painel:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:5000/api/etiquetas/TAG-01/liberar -ContentType "application/json" -Body '{}'
```
