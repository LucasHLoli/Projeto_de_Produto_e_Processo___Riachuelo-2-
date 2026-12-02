# Fabricação e montagem do protótipo (v4)

São 7 peças em PLA, distribuídas em 4 mesas da Ender-3 Pro, todas **sem suporte e sem parafuso na carcaça**. A caixa fechada mede 206,5 × 76 × 58,4 mm (68,9 com a garra). As medidas dos comprados e a folga de cada encaixe estão em [`0-gestao/medidas-reais.md`, revisão 4](../0-gestao/medidas-reais.md#revisão-4-02122026-fichas-e-fotos-com-escala). A versão anterior (v3) está em [`9-historico/v3_versao_A_MDF_e_PLA/`](../9-historico/v3_versao_A_MDF_e_PLA/).

## O que imprimir

| Mesa | Peças | Arquivo |
|---|---|---|
| 1ª: **MESA_4** | garra, 2 linguetas e 2 braços (1 de cada é reserva) | [`mesas/MESA_4_garra_lingueta_braco.stl`](mesas/MESA_4_garra_lingueta_braco.stl) |
| 2ª: MESA_1 | base (com as 4 presilhas que prendem o corpo) | [`mesas/MESA_1_base.stl`](mesas/MESA_1_base.stl) |
| 3ª: MESA_2 | corpo (210,5 mm: cabe na mesa, sem saia larga) | [`mesas/MESA_2_corpo.stl`](mesas/MESA_2_corpo.stl) |
| 4ª: MESA_3 | tampa (de cabeça para baixo) e eixo da garra | [`mesas/MESA_3_tampa.stl`](mesas/MESA_3_tampa.stl) |

A configuração do Cura de cada mesa está em [`mesas/CONFIG_CURA.txt`](mesas/CONFIG_CURA.txt). Comece pelas peças pequenas: se o pino do braço não entrar no garfo da lingueta, ajuste a "Expansão horizontal" do Cura antes de gastar filamento nas peças grandes. O passo a passo da impressora está em [`COMO_USAR_A_IMPRESSORA.md`](COMO_USAR_A_IMPRESSORA.md).

## O que comprar além do pedido v2

- 1 cabo **USB-A → micro-USB comum, de plugues retos, curto (20 a 30 cm)**. Cabo de 1 m não cabe dentro da caixa.
- 1 adaptador **reto** micro-USB fêmea → USB-C macho, para o receptor Qi carregar o power bank pela USB-C (ela aceita carga: 5 V / 3 A, pela ficha da ELG).
- Papel adesivo para o QR de pagamento (31 × 31 mm), impresso a partir da rota `/qr/TAG-01` do servidor.
- Opcional: 1 parafuso M3 × 40, para usar no lugar do eixo de PLA.
- Os 4 parafusos M3 × 10 do pedido não são mais usados.

## Montagem

1. **Base.**
   1. Deite o receptor Qi no rebaixo do fundo e passe o rabicho pela canaleta até a zona dos plugues.
   2. Encaixe o power bank entre as nervuras, com as portas para a zona dos plugues.
   3. Ligue o cabo USB na USB-A do lado de trás, e o rabicho do Qi, com o adaptador reto, na USB-C do meio.
   4. Enrole a sobra do cabo USB em 2 ou 3 voltas na frente da zona dos plugues.
2. **Expansor.** Encaixe o ESP32 no expansor, com o USB do ESP32 para o lado dos conectores. Entre com a borda da frente (lado do USB-C) inclinada por baixo dos 2 ganchos, e abaixe a borda de trás até as 2 presilhas estalarem.
3. **Semáforo.** Ponha o módulo em pé contra a parede da frente, com a cabeça (pinos) para o lado dos plugues e os LEDs nos 3 furos. Apoie a borda de baixo da faixa nas calhas e empurre até as 2 presilhas estalarem por cima.
4. **Chave.** Deite a placa no pedestal atrás da lâmina, com a microchave virada para a lâmina e o furo da placa no pino. Empurre até as 2 presilhas estalarem.
5. **Servo.**
   1. Corte o braço plástico de uma ponta a **7 mm** do centro do eixo.
   2. Ligue o servo e mande para **90°**.
   3. Encaixe o braço plástico com a ponta **para cima**.
   4. Ponha o braço impresso (V4-6) por cima, com o pino apontando para longe do servo, e prenda com o parafuso pequeno do servo.
   5. Desça o servo no berço, com o eixo voltado para a frente. As orelhas entram nas 2 ranhuras chanfradas e ficam presas pelas nervuras.
6. **Fios.** Ligue os jumpers e o capacitor como em [`LIGACOES.md`](../1-produto/PT-500_controle_e_energia/LIGACOES.md). Os fios correm por cima dos conectores do expansor, longe do braço do servo e da lâmina.
7. **Corpo na base.**
   1. Passe o plugue micro-USB pelo furo da prateleira.
   2. Desça o corpo na base até as 4 presilhas da base estalarem por cima da prateleira.
   3. Ligue o cabo no micro-USB do expansor.
8. **Teste de bancada.** Grave o firmware de `teste_bancada` e confira os LEDs, a chave e o sentido do servo (`t` e `l`). Se `t` levar o pino para o lado errado, troque 65 e 115 no firmware. Para testar a chave, empurre a lâmina com o dedo: ela deita a alavanca e aparece "chave: apertada".
9. **Tampa.**
   1. Deixe o servo em **115°** (liberado).
   2. Vire a tampa e deslize a lingueta no trilho, com a ponta virada para o furo do gancho, até o batente do fim.
   3. Desça a tampa sobre o corpo. O chanfro do garfo da lingueta centraliza no pino do braço, e as 4 presilhas estalam nas janelas das paredes.
   4. Cole o adesivo do QR entre os 4 cantos marcados no topo da tampa.
10. **Garra.** Encaixe a garra entre as 2 orelhas da dobradiça. Empurre o eixo de PLA (V4-7) pela orelha da frente e pela garra até ele entrar apertado na orelha de trás, com a cabeça na frente.
11. **Teste final.**
    1. Feche a garra e segure. O gancho empurra a lâmina, a chave clica, e meio segundo depois o servo trava (LED vermelho).
    2. Puxe a garra: ela não abre.
    3. Digite `l`: o servo libera (LED verde) e a garra abre.
    4. Se a chave não clicar com a garra fechada, dobre de leve a alavanca da chave na direção da lâmina.

Para abrir a tampa, empurre as 4 presilhas pelas janelas das paredes com uma chave de fenda fina. A garra precisa estar aberta e o servo liberado. Para separar o corpo da base, tire a tampa e empurre o topo das 4 presilhas da base para o lado da parede.

## Uso

1. Estique a roupa sobre a tampa, do lado da dobradiça da linha com seta. O tecido entra por trás, porque a garra fica perto da frente. Se o tecido cobrir o furo do gancho, a garra não fecha até o fim e a etiqueta não trava (o LED não fica vermelho).
2. Feche a garra e segure por um instante. A chave aperta, e meio segundo depois o servo trava (LED vermelho).
3. O cliente lê o QR da tampa e paga. O servo libera (LED verde), o cliente abre a garra e tira a roupa.
4. Para carregar, ponha a etiqueta sobre a base Qi. O botão do power bank fica na abertura de uma das paredes longas da base (as duas têm abertura).

## Arquivos

| Arquivo | Para quê |
|---|---|
| [`stl_bambu/`](stl_bambu/) | **as 7 peças soltas para a Bambu** (também em `TagAndGo_v4_STL.zip`) e a mesa única `MESA_BAMBU_tudo.3mf`, com quantidade e configuração do Bambu Studio |
| `mesas/` | as 4 mesas e a configuração do Cura |
| [`CHECKLIST_v4.md`](CHECKLIST_v4.md) | conferência: o que mudou, impressão, montagem, uso, eletrônica, mecânica e cabos |
| [`montagem/`](montagem/) | animação 3D da montagem e do uso (`animacao_v4.html`, abre no navegador), montagem de conjunto em STEP para o Fusion, com comprados realistas, fiação e cabos retos, e o relatório de interferências |
| [`montagem/fusion/`](montagem/fusion/) | mesma montagem com movimento no Fusion. Scripts `TagAndGo_v4_SIMULAR` e `TagAndGo_v4_CICLO_COMPLETO` (uso inteiro, do cadastro à retirada da roupa, com a carcaça transparente), além de `ANIMAR`, `MONTAR`, `LIBERAR` e `TRAVAR`, gerados por `4-ferramentas/fusion_v4.py` |
| [`VERIFICACAO_v4.md`](VERIFICACAO_v4.md) | resultado de `4-ferramentas/verificar_v4.py`: peças sem suporte, montagem sem colisão, mecanismo, chave e folgas |
| [`AUDITORIA_v4.md`](AUDITORIA_v4.md) e [`AUDITORIA_CABOS_v4.md`](AUDITORIA_CABOS_v4.md) | parede mínima, comprados x referência, curso inteiro, folgas e presilhas; comprimento, rota e conectores de cada fio |
| `renders/` | imagens das peças na mesa, da montagem explodida e do corte do mecanismo |
| [`COMO_USAR_A_IMPRESSORA.md`](COMO_USAR_A_IMPRESSORA.md) | passo a passo da Ender-3 Pro do laboratório |
