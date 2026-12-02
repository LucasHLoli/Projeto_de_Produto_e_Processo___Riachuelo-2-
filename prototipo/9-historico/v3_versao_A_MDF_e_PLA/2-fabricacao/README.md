# Fabricação do protótipo

Esta pasta guarda o que vai para a impressora e para o laser, com as peças já arrumadas na mesa ou na chapa. As peças avulsas, uma por arquivo, ficam em [`1-produto/`](../1-produto/), na pasta do subsistema a que pertencem.

## O que fabricar

Escolha **uma** carcaça. O mecanismo é o mesmo nas duas.

| | Carcaça P (100% PLA) | Carcaça M (MDF + parafusos M3) |
|---|---|---|
| Mecanismo (PLA) | [`mecanismo_PLA/2_mesas/`](mecanismo_PLA/2_mesas/) | igual |
| Cunhas da dobradiça (2) | Lote 5 de [`mecanismo_PLA/lotes/`](mecanismo_PLA/lotes/) | igual |
| Carcaça | [`carcaca_PLA/`](carcaca_PLA/): 3 mesas, sem laser | [`carcaca_MDF_M3/`](carcaca_MDF_M3/): 3 chapas de MDF 3 mm e as colunas em PLA |
| Parafusos | 4× M3 × 16 | 17× M3 × 10 e 4× M3 × 16 |
| Configuração do Cura | `CONFIG_CURA.txt` de cada pasta | `CONFIG_CURA.txt` e [`carcaca_MDF_M3/LEIA-ME.md`](carcaca_MDF_M3/LEIA-ME.md) |

O mecanismo pode sair de três jeitos:

- **`2_mesas/ESSENCIAL_SO_O_BASICO.stl`:** uma mesa só, com as 19 peças que faltam para montar a carcaça M: garra, base do servo, peças do Lote 2, um suporte da chave (C13a), colunas M3 e 2 cunhas. Ela supõe que o Lote 4 (suportes, batentes e pinos) já foi impresso. É a rota que o grupo está usando para a montagem de 01/12.

- **`2_mesas/`:** todas as peças em 2 mesas da Ender-3 Pro. A `MESA_1` traz a garra e a base do servo, com suporte. A `MESA_2` traz as outras 41 peças, inclusive as 5 colunas M3, que só a carcaça M usa.
- **`lotes/`:** as mesmas peças em 7 lotes menores, com um `O_QUE_CONFERIR.txt` em cada. O Lote 1 testa as folgas antes de gastar filamento, e o Lote 7 traz reservas das peças frágeis. Os lotes são gerados por `4-ferramentas/mesas_impressao.py`.

## Arquivos de apoio

| Arquivo | Para quê |
|---|---|
| [`montagem.md`](montagem.md) | Ordem de impressão, medições antes de imprimir, configuração do Cura por lote e montagem passo a passo. Foi escrito para a caixa de cunhas: para fechar a caixa, siga o LEIA-ME da carcaça escolhida. |
| [`COMO_USAR_A_IMPRESSORA.md`](COMO_USAR_A_IMPRESSORA_v3.md) | Passo a passo da Ender-3 Pro do laboratório |
| [`VERIFICACAO.md`](VERIFICACAO.md) | Resultado dos testes automáticos de `4-ferramentas/verificar.py` |
| [`REVISAO.md`](REVISAO.md) | O que foi corrigido em cada revisão das peças |
| [`carcaca_MDF_M3/passo_a_passo_mdf.html`](carcaca_MDF_M3/passo_a_passo_mdf.html) | Montagem da carcaça M peça a peça, em 3D (abrir no navegador) |
| `carcaca_MDF_M3/MDF_laser/MOLDE_1para1_A4_paredes_longas.pdf` | Molde em escala 1:1 das paredes longas, para imprimir em A4 e conferir o corte ou cortar à mão |
| `mecanismo_PLA/pecas_de_teste/` | Peça avulsa do teste de folga (T1) |
| `renders/` | Imagens das mesas e das carcaças montadas |
| `pacotes_zip/` | Tudo de uma carcaça num ZIP só, para levar ao laboratório. O de M3 é gerado por `4-ferramentas/gerar_carcaca_pla_e_zip.py`. |

## O que a verificação cobre

`verificar.py` confere as folgas, as colisões no movimento da garra e do servo, os lotes de impressão e as peças avulsas. O teste do laser ainda relê a caixa de cunhas, que saiu de uso e está em `9-historico/carcacas_descartadas/MDF_cunhas/`. Cada carcaça vigente é conferida pelo próprio gerador. `carcacas_lisas.py` checa a carcaça M, nas colisões e no DXF. `gerar_carcaca_pla_e_zip.py` só confere se a malha da carcaça P fecha e cabe na mesa. Nenhum teste automático checa as colisões da carcaça P.

## Trabalho de 01/12 sobre a v3 (antes da v4)

- `carcaca_PLA_v2_bambu/`: carcaça P em peça única e arredondada, para a Bambu H2D/H2S.
- `carcaca_PLA/pecas_separadas/`: a carcaça P da Ender, uma peça por arquivo.
- `mecanismo_PLA/2_mesas/ESSENCIAL_DEITADO.stl`: o essencial com as colunas deitadas.
- `mecanismo_PLA/pecas_de_teste/T2_teste_furo_eixo_servo.stl` e `../1-produto/PT-300_liberacao/PT-310_acionamento/A3c_braco_direto_no_eixo.stl`: braço impresso direto no eixo do servo.
- `../1-produto/PT-000_montagem_fusion360/`: montagem da v3 com juntas no Fusion.
- `AUDITORIA_PLA.md`: auditoria de manufatura aditiva das peças da v3.
