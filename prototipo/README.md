# Protótipo Tag&Go (PRO3474, Grupo 4)

Prova de conceito do Tag&Go, **v4**. A garra com dentes prende a roupa, e uma lingueta movida pelo servo trava o gancho da garra. Depois do pagamento, o ESP32 recebe a ordem do servidor e o servo recua a lingueta. A v4 tem a carcaça toda em PLA, em 7 peças impressas sem suporte e montadas por encaixe, sem parafuso. A caixa fechada mede 206,5 × 76 × 58,4 mm.

O protótipo simplifica o produto do relatório (seção 17) e tem estrutura de produto própria, com códigos **PT**. Ela está descrita em [`ESTRUTURA_DO_PRODUTO.md`](ESTRUTURA_DO_PRODUTO.md).

## Pastas

```
prototipo/
├── ESTRUTURA_DO_PRODUTO.md       árvore PT-000, lista estruturada, decisões de DfAM, v3 → v4 e pendências
├── 0-gestao/                     pedido de materiais (v2), cotações e medidas reais das peças compradas
├── 1-produto/                    uma pasta por sistema, com as peças da v4 (STL na orientação de impressão)
│   ├── PT-100_estrutura_e_fechamento/   base, corpo e tampa
│   ├── PT-200_retencao/                 garra e lingueta
│   ├── PT-300_liberacao/                braço do servo
│   ├── PT-400_indicacao/                (só comprados)
│   └── PT-500_controle_e_energia/       ligações e firmware
├── 2-fabricacao/                 mesas da Ender e da Bambu, STL avulsos (zip), montagem passo a passo, animação HTML, STEP e Fusion, verificações e imagens
├── 3-software/                   plano do software e servidor Flask (fora da fronteira do produto)
├── 4-ferramentas/                scripts que geram e conferem as peças; visualizador_v4.html
└── 9-historico/                  versões anteriores (v3 com MDF ou PLA em 2 metades, gerações antigas, outubro)
```

A separação segue a da disciplina entre **produto** e **processo**. Em `1-produto/` está o que cada peça é. Em `2-fabricacao/` está como ela é feita: as peças arrumadas na mesa, a configuração do Cura e a ordem de montagem.

## O que está vigente (02/12/2026)

| Parte | Vigente | Onde |
|---|---|---|
| Peças | v4 revisada (02/12): base, corpo (com a lâmina da chave), tampa, garra, lingueta, braço e eixo | `1-produto/`, `2-fabricacao/mesas/` e `2-fabricacao/stl_bambu/` |
| Ligações e firmware | v4 (servo MG90S, 65° e 115°) | `1-produto/PT-500_controle_e_energia/` |
| Software | Plano v0.1, ainda não implementado | `3-software/` |
| Compras | Pedido v2 + cabo USB-A → micro-USB reto curto + adaptador reto micro-USB → USB-C + papel adesivo (sem parafusos) | `0-gestao/` e `2-fabricacao/README.md` |

## Como regenerar

As peças são geradas por script. Para mudar uma medida, altere o script e rode de novo, em vez de editar o STL. Os caminhos ficam em `4-ferramentas/caminhos.py`.

```
cd prototipo/4-ferramentas
python tagandgo_v4.py     # peças → 1-produto/ e mesas → 2-fabricacao/mesas/
python verificar_v4.py    # testes → 2-fabricacao/VERIFICACAO_v4.md
python renders_v4.py      # imagens → 2-fabricacao/renders/ e visualizador_v4.html
python montagem_v4.py     # montagem de conjunto STEP (Fusion) e interferências → 2-fabricacao/montagem/
python auditoria_v4.py    # parede, comprados x referência, folgas e presilhas → 2-fabricacao/AUDITORIA_v4.md
python auditoria_cabos_v4.py   # comprimento, rota e conectores dos fios → 2-fabricacao/AUDITORIA_CABOS_v4.md
python fusion_v4.py       # scripts do Fusion com movimento → 2-fabricacao/montagem/fusion/ e MONTAGEM_PASSO_A_PASSO.md
python animacao_html.py   # animação de montagem e uso → 2-fabricacao/montagem/animacao_v4.html
python mesa_bambu.py      # mesa única da Bambu → 2-fabricacao/stl_bambu/
```

Dependências: `manifold3d`, `trimesh`, `numpy`, `matplotlib` e, para o STEP, `cadquery-ocp`. Os scripts da v3 (`tagandgo_v2.py`, `tagandgo_v3.py`, `mesas_impressao.py`, `carcacas_lisas.py`, `gerar_carcaca_pla_e_zip.py` e `verificar.py`) continuam funcionando e gravam dentro de `9-historico/v3_versao_A_MDF_e_PLA/`.

## Pendências

As pendências da v4 estão em [`ESTRUTURA_DO_PRODUTO.md`](ESTRUTURA_DO_PRODUTO.md#pendências): as medidas que vieram de foto, o ajuste da chave, a altura do braço plástico do servo e o rabicho do Qi. Além delas:

- `3-software/server.py` ainda é só um esqueleto.
- O repositório não registra resultado de teste de bancada.
