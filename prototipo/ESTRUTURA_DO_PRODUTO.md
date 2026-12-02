# Estrutura do produto do protótipo (PT-000, v4)

A v4 substituiu a v3 em 01/12/2026. O princípio continua o da versão A: a garra com dentes prende a roupa, e uma lingueta movida pelo servo trava o gancho da garra. O que mudou foi o projeto das peças. Elas foram redesenhadas para manufatura aditiva (DfAM), com menos peças, montagem por encaixe e o menor volume que o power bank permite. A estrutura anterior está em [`9-historico/v3_versao_A_MDF_e_PLA/ESTRUTURA_DO_PRODUTO_v3.md`](9-historico/v3_versao_A_MDF_e_PLA/ESTRUTURA_DO_PRODUTO_v3.md).

**Revisão de 02/12/2026.** As medidas dos comprados foram refeitas a partir de fichas e de fotos com escala ([`0-gestao/medidas-reais.md`, revisão 4](0-gestao/medidas-reais.md#revisão-4-02122026-fichas-e-fotos-com-escala)). Mudaram o suporte do expansor (a placa tem ~65 × 50,5, não 66,5 × 60), o passo dos LEDs (11,5), o acionamento da chave (a alavanca da YL-99 só anda no plano da placa, então o gancho empurra uma lâmina do corpo) e a zona dos plugues (cabo comum de plugue reto). A carcaça ficou sem parafuso: a base estala no corpo e o eixo da garra é de PLA.

A decomposição segue os critérios usados em aula e na seção 17 do relatório (Rozenfeld et al., 2006, cap. 8):

- **Níveis.** O nível 0 é o protótipo montado, o nível 1 reúne os sistemas, definidos pela função, e o nível 2 reúne os componentes. Na v4 não há subsistema montado à parte: cada peça impressa já entra pronta no protótipo.
- **Código.** PT-XYZ. Ao lado vai o nome do arquivo (V4-1 a V4-7).
- **Quantidade.** É o que se gasta para montar uma unidade do item imediatamente superior.
- **Origem.** F para item fabricado sob desenho da equipe (impressão 3D), C para item comprado. Um conjunto recebe F quando tem ao menos um componente fabricado.
- **Parada.** A decomposição para no item comprado.

## Decisões de projeto (DfAM)

- **Integração.** O corpo absorve tudo o que na v3 eram suportes soltos: a prateleira, as paredes, o berço do servo, o pedestal da chave, as presilhas do expansor e do semáforo e as orelhas da dobradiça. A tampa absorve o bloco dos dentes e o trilho da lingueta. Com isso, as peças impressas caem de 49 para 6. A troca é intencional: perde-se a modularidade, mas ganha-se montagem e alinhamento. Os itens que alinham uns com os outros saem da mesma peça, como o furo do gancho e o trilho da lingueta, ambos na tampa.
- **Servo deitado.** O braço gira num plano vertical e empurra a lingueta direto pelo pino, sem garfo nem haste. A caixa perde ~20 mm de altura. A diferença de altura do braço plástico entre servos (14,0 a 16,7 mm acima da orelha) é absorvida pelo comprimento do pino, por isso não há calço.
- **Sem suporte e sem cola.** Todas as peças imprimem sem suporte: os balanços ficam em até 45°, as pontes são curtas e os furos horizontais são em gota. Nenhuma junta é colada, e a lingueta e o braço, que na v3 eram 5 peças coladas, agora são 2 inteiriças.
- **Montagem guiada.** Os encaixes têm chanfro de entrada de 45°: as nervuras do power bank, as ranhuras das orelhas do servo, a aba da tampa, a boca do garfo da lingueta e as paredes do entalhe do gancho. As presilhas foram dimensionadas para deformar no máximo ~2% do PLA.
- **Cantos arredondados.** As 4 arestas verticais da caixa (base, corpo e tampa) têm raio de 4 mm por fora e de 2 mm por dentro, então a parede fica com 2 mm também no canto. O raio evita machucar a mão e enroscar na roupa, distribui a tensão e reduz o descolamento dos cantos na mesa. As bordas que imprimem encostadas na mesa levam chanfro, e não raio, porque um raio ali criaria balanço nas primeiras camadas. O topo da tampa, que é a borda que o cliente toca, tem chanfro de 1,5 mm; o fundo da base, de 1,0 mm. A aba da tampa acompanha o raio de dentro, e as emendas entre as peças ficam retas para alinhar.
- **Tamanho.** O power bank (149 × 69 × 15 mm) fica embaixo, e o resto vai por cima dele. Na ponta ficam 46 mm para os plugues retos de um cabo comum, com a curva do fio e a sobra enrolada embaixo da prateleira. Na primeira v4 eram 14 mm, e o cabo tinha de ser de 90° nas duas pontas.
- **Chave acionada por lâmina.** O gancho desce, bate numa rampa de 45° de uma lâmina flexível do corpo e a empurra de lado; depois desliza num patamar reto, então a lâmina fica no mesmo lugar com ou sem pano. A lâmina deita a alavanca da chave na microchave e absorve a variação flexionando (1,6%).
- **Sem parafuso.** A base estala no corpo por 4 presilhas que passam pela prateleira, e o eixo da garra é um pino de PLA impresso deitado (~10 MPa no pior puxão; o PLA aguenta ~25). O expansor fica em 2 ganchos fixos e 2 presilhas, que aceitam placa de 50 a 51 de largura.
- **Fora da fronteira:** a base de carga Qi, o servidor Flask e o celular do cliente. O software fica em `3-software/`.

## Árvore

```
PT-000  Protótipo Tag&Go v4
├── PT-100  Estrutura e fechamento ... abrigar, posicionar, impedir o acesso ao mecanismo
├── PT-200  Retenção ................. prender a peça de roupa
├── PT-300  Liberação ................ desfazer a retenção depois do pagamento
├── PT-400  Indicação ................ mostrar o estado: livre, travado, liberado
└── PT-500  Controle e energia ....... decidir, comunicar, sentir e alimentar
```

## Lista estruturada

| Nível | Código | Item | Qtd. | Origem | Arquivo / observação |
|---|---|---|---|---|---|
| 0 | PT-000 | **Protótipo Tag&Go v4** | 1 | F | 206,5 × 76 × 58,4 mm fechado; 68,9 mm com a garra |
| 1 | PT-100 | **Estrutura e fechamento** | 1 | F | |
| 2 | PT-110 | Base (bandeja do power bank e do receptor Qi) | 1 | F | `V4-1_base` |
| 2 | PT-120 | Corpo (prateleira, paredes, berço do servo, pedestal e lâmina da chave, ganchos e presilhas do expansor, calhas e presilhas do semáforo, orelhas da dobradiça) | 1 | F | `V4-2_corpo` |
| 2 | PT-130 | Tampa (bloco dos dentes, trilho da lingueta, presilhas) | 1 | F | `V4-3_tampa` |
| 2 | PT-140 | Presilha da base (estala por cima da prateleira do corpo) | 4 | F | parte do `V4-1_base`; substitui os 4 parafusos M3 × 10 |
| 1 | PT-200 | **Retenção** | 1 | F | |
| 2 | PT-210 | Garra com dentes e gancho | 1 | F | `V4-4_garra` |
| 2 | PT-220 | Eixo da garra em PLA, Ø3,1 com cabeça | 1 | F | `V4-7_eixo`; gira na garra e entra apertado na 2ª orelha (o M3 × 40 também serve) |
| 2 | PT-230 | Lingueta | 1 | F | `V4-5_lingueta` |
| 1 | PT-300 | **Liberação** | 1 | F | |
| 2 | PT-310 | Microsservo MG90S | 1 | C | braço plástico de uma ponta cortado a 7 mm do eixo |
| 2 | PT-320 | Braço da biela com pino | 1 | F | `V4-6_braco`, preso com o parafuso pequeno do servo |
| 1 | PT-400 | **Indicação** | 1 | C | |
| 2 | PT-410 | Módulo semáforo LED 8 mm | 1 | C | em calhas e 2 presilhas do corpo; LEDs a 11,5 nos furos de Ø10 |
| 1 | PT-500 | **Controle e energia** | 1 | C | |
| 2 | PT-510 | ESP32 DevKit V1, 30 pinos, com o firmware | 1 | C | `PT-500_controle_e_energia/firmware` |
| 2 | PT-520 | Expansor do ESP32 | 1 | C | 2 ganchos fixos e 2 presilhas do corpo |
| 2 | PT-530 | Módulo chave fim de curso YL-99 | 1 | C | pino no furo M3 e 2 presilhas; acionada pela lâmina do corpo |
| 2 | PT-540 | Capacitor eletrolítico 1000 µF 16 V | 1 | C | |
| 2 | PT-550 | Jumper fêmea-fêmea 20 cm | 8 | C | 2 da chave, 4 do semáforo e 2 do capacitor |
| 2 | PT-560 | Power bank ELG PB102BK 10.200 mAh | 1 | C | entre nervuras com 0,5 de folga |
| 2 | PT-570 | Receptor Qi | 1 | C | no rebaixo do fundo da base |
| 2 | PT-580 | Cabo USB-A → micro-USB comum, plugues retos, 20 a 30 cm | 1 | C | **compra nova**; cabo de 1 m não cabe |
| 2 | PT-590 | Adaptador reto micro-USB fêmea para USB-C macho (Qi → entrada do power bank) | 1 | C | **compra nova**; a USB-C do PB102BK aceita carga (5 V / 3 A) |

## v3 → v4

| | v3 (carcaça 100% PLA) | v4 (01/12) | v4 revisada (02/12) |
|---|---|---|---|
| Peças impressas | 49 (+ 2 cunhas) | 6 (+ 1 lingueta e 1 braço de reserva) | 7 (+ 1 lingueta e 1 braço de reserva) |
| Parafusos | 4 (tampa) | 5 (4 da base, 1 do eixo da garra) | 0 (só o pequeno que vem com o servo) |
| Juntas coladas | 3 | 0 | 0 |
| Caixa | ~230 × 92 × 80 mm (~1.690 cm³) | 174,5 × 76 × 58 mm (768 cm³) | 206,5 × 76 × 58,4 mm (917 cm³) |
| PLA (volume das peças) | 531 cm³ | 194 cm³ | 220 cm³ |
| Mesas de impressão | 5 | 4 | 4 na Ender ou 1 na Bambu (256 × 256) |
| Suporte de impressão | 1 mesa com suporte | nenhuma | nenhuma |

## Pendências

- **Medidas por foto:** expansor, chave YL-99, semáforo e receptor Qi vieram de fotos com escala ou de peças parecidas. O projeto tem folga para a faixa provável de cada um ([`0-gestao/medidas-reais.md`, revisão 4](0-gestao/medidas-reais.md#revisão-4-02122026-fichas-e-fotos-com-escala)). Conferir na montagem.
- **Chave:** se não clicar com a garra fechada, dobrar de leve a alavanca na direção da lâmina.
- **Braço plástico do servo:** medir a altura dele acima da orelha no servo comprado. O projeto aceita de 14,0 a 16,7 mm.
- **Rabicho do Qi:** o caminho até o adaptador tem ~43 mm. Com rabicho de 20 mm, usar uma extensão micro-USB curta.
- **Pinos do expansor:** a montagem supõe a fileira dos GPIO 13, 12, 27, 26, 25 e 33 atrás. Conferir na serigrafia.
- **Primeira impressão:** imprimir antes a `MESA_4`, com as peças pequenas. Ela confere as folgas da lingueta e do pino antes das peças grandes.
