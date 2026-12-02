# Auditoria de cabos e medidas da v4

Gerado por `4-ferramentas/auditoria_cabos_v4.py`. Medidas em mm.

## 1. Comprimento e dobra de cada fio

Comprimento = rota modelada × 1.2 (folga para acomodar). Dobra: raio mínimo recomendado ≈ 3 × diâmetro do fio.

| Situação | Fio: rota → precisa → disponível; curva mais fechada |
|---|---|
| OK | servo -> GPIO 13 (S): rota 126 + conector = 141 (com folga 169) → cabo do servo ~175 [L MakerHero] (sobra 34 mm; se faltar, extensão de servo 3 vias 10 cm); o modelo dobra em quina (1.9), na montagem faça curva de ≥ 3 mm |
| OK | servo -> GPIO 13 (V): rota 128 + conector = 143 (com folga 171) → cabo do servo ~175 [L MakerHero] (sobra 32 mm; se faltar, extensão de servo 3 vias 10 cm); o modelo dobra em quina (1.9), na montagem faça curva de ≥ 3 mm |
| OK | servo -> GPIO 13 (G): rota 131 + conector = 146 (com folga 175) → cabo do servo ~175 [L MakerHero] (sobra 29 mm; se faltar, extensão de servo 3 vias 10 cm); o modelo dobra em quina (1.9), na montagem faça curva de ≥ 3 mm |
| OK | chave OUT -> GPIO 27 S: rota 56 + conector = 85 (com folga 102) → jumper fêmea-fêmea 20 cm; o modelo dobra em quina (1.9), na montagem faça curva de ≥ 4 mm |
| OK | chave GND -> GPIO 27 G: rota 63 + conector = 92 (com folga 110) → jumper fêmea-fêmea 20 cm; o modelo dobra em quina (1.7), na montagem faça curva de ≥ 4 mm |
| OK | semáforo R -> GPIO 26 S: rota 99 + conector = 128 (com folga 153) → jumper fêmea-fêmea 20 cm |
| OK | semáforo Y -> GPIO 33 S: rota 100 + conector = 129 (com folga 155) → jumper fêmea-fêmea 20 cm |
| OK | semáforo G -> GPIO 25 S: rota 95 + conector = 124 (com folga 149) → jumper fêmea-fêmea 20 cm; o modelo dobra em quina (4.1), na montagem faça curva de ≥ 4 mm |
| OK | semáforo GND -> GPIO 25 G: rota 96 + conector = 125 (com folga 150) → jumper fêmea-fêmea 20 cm |
| OK | capacitor + -> GPIO 12 V: rota 89 + conector = 118 (com folga 142) → jumper fêmea-fêmea 20 cm |
| OK | capacitor - -> GPIO 12 G: rota 85 + conector = 114 (com folga 136) → jumper fêmea-fêmea 20 cm |
| OK | cabo USB power bank → expansor, plugues retos: rota 68 + capas 57 = 125; com cabo de 20 a 30 cm sobram 75 a 175 mm, enrolados em 2 a 3 voltas na frente da zona dos plugues (embaixo da prateleira, já modelados). Cabo de 1 m não cabe |
| OK | rabicho do receptor Qi: o caminho do plugue até a folha tem 43 mm; receptores parecidos têm rabicho de 20, 40 ou 60 (sem medida do Comtac 9353). Com 20 mm não alcança: use uma extensão micro-USB curta |

## 2. Conectores Dupont nos pinos do expansor

| Situação | Teste |
|---|---|
| OK | 11 pinos usados, nenhum pino com 2 conectores |
| OK | housings Dupont não se invadem (passo 2,54, housing 2,5) |

## 3. Fios contra as peças

| Situação | Teste |
|---|---|
| OK | fios e cabo USB contra as peças impressas e fixadores (fora os conectores onde eles encaixam) |
| OK | tampa descendo de 40 mm até fechar não prensa nenhum fio (pior 0.00 mm³) |
| OK | fio mais alto em z = 51.2, abaixo do topo do corpo (52.9); o bloco da tampa desce a 44.9 só na faixa da garra, longe dos fios (conferido acima) |

## 4. Pinos do modelo x LIGACOES.md x firmware

| Situação | Ligação |
|---|---|
| OK | servo sinal: GPIO 13 S — modelo sim, LIGACOES sim, firmware sim |
| OK | chave OUT: GPIO 27 S — modelo sim, LIGACOES sim, firmware sim |
| OK | semáforo R: GPIO 26 S — modelo sim, LIGACOES sim, firmware sim |
| OK | semáforo Y: GPIO 33 S — modelo sim, LIGACOES sim, firmware sim |
| OK | semáforo G: GPIO 25 S — modelo sim, LIGACOES sim, firmware sim |
| OK | GND do semáforo: modelo no G do GPIO 25, LIGACOES no G do GPIO 25 (qualquer G serve; o documento deve dizer o mesmo) |
| OK | receptor Qi: liga pelo adaptador reto micro-USB F → USB-C M na USB-C do power bank; LIGACOES.md diz o mesmo |

## 5. Medida de todos os itens (posição montada)

| Grupo | Item | Parte | C × L × A |
|---|---|---|---|
| 1 Peças impressas | V4-1 Base | V4-1_base | 206.5 × 76.0 × 23.0 |
| 1 Peças impressas | V4-2 Corpo | V4-2_corpo | 210.5 × 76.0 × 51.9 |
| 1 Peças impressas | V4-2 Lâmina da chave | lâmina (parte do corpo) | 4.0 × 10.9 × 28.7 |
| 1 Peças impressas | V4-3 Tampa | V4-3_tampa | 206.5 × 76.0 × 18.4 |
| 1 Peças impressas | V4-4 Garra | V4-4_garra | 82.5 × 28.4 × 30.3 |
| 1 Peças impressas | V4-5 Lingueta | V4-5_lingueta | 27.0 × 6.2 × 6.2 |
| 1 Peças impressas | V4-6 Braço | V4-6_braco | 10.8 × 13.4 × 13.5 |
| 1 Peças impressas | V4-7 Eixo da garra | V4-7_eixo | 6.0 × 42.5 × 4.3 |
| 2 Comprados | ESP32 + expansor | placa expansora | 65.1 × 50.5 × 1.6 |
| 2 Comprados | ESP32 + expansor | soquetes do ESP32 | 38.8 × 27.9 × 8.5 |
| 2 Comprados | ESP32 + expansor | barras S-V-G (plástico) | 33.0 × 45.0 × 2.5 |
| 2 Comprados | ESP32 + expansor | barras S-V-G (pinos) | 31.1 × 43.1 × 12.9 |
| 2 Comprados | ESP32 + expansor | conector P4 | 14.3 × 9.0 × 11.0 |
| 2 Comprados | ESP32 + expansor | USB-C do expansor | 7.3 × 8.9 × 3.2 |
| 2 Comprados | ESP32 + expansor | micro-USB do expansor | 6.0 × 7.5 × 2.9 |
| 2 Comprados | ESP32 + expansor | jumper 5V e pinos de alimentação | 5.0 × 7.0 × 8.5 |
| 2 Comprados | ESP32 + expansor | ESP32 (placa) | 51.5 × 28.3 × 1.6 |
| 2 Comprados | ESP32 + expansor | ESP32 (módulo WROOM) | 18.0 × 18.0 × 3.1 |
| 2 Comprados | ESP32 + expansor | ESP32 (USB-C e botões) | 7.5 × 22.0 × 3.2 |
| 2 Comprados | ESP32 + expansor | ESP32 (pinos para os soquetes) | 38.1 × 27.9 × 2.5 |
| 2 Comprados | Servo MG90S | corpo | 23.4 × 32.9 × 12.4 |
| 2 Comprados | Servo MG90S | orelhas | 32.5 × 2.5 × 12.4 |
| 2 Comprados | Servo MG90S | eixo estriado | 4.8 × 0.5 × 4.8 |
| 2 Comprados | Servo MG90S | braço plástico (cortado a 7 mm) | 8.6 × 1.6 × 11.9 |
| 2 Comprados | Servo MG90S | etiqueta | 18.7 × 14.3 × 0.1 |
| 2 Comprados | Chave fim de curso YL-99 | placa | 14.0 × 18.0 × 1.6 |
| 2 Comprados | Chave fim de curso YL-99 | microchave | 13.0 × 7.0 × 5.8 |
| 2 Comprados | Chave fim de curso YL-99 | alavanca (deitada pela lâmina) | 14.1 × 0.3 × 4.0 |
| 2 Comprados | Chave fim de curso YL-99 | pinos OUT-GND-VCC (90°) | 7.6 × 9.4 × 2.5 |
| 2 Comprados | Semáforo LED | placa | 56.0 × 1.6 × 21.2 |
| 2 Comprados | Semáforo LED | LED G | 9.2 × 10.5 × 9.2 |
| 2 Comprados | Semáforo LED | LED Y | 9.2 × 10.5 × 9.2 |
| 2 Comprados | Semáforo LED | LED R | 9.2 × 10.5 × 9.2 |
| 2 Comprados | Semáforo LED | resistores | 24.6 × 0.6 × 3.2 |
| 2 Comprados | Semáforo LED | pinos GND-R-Y-G (90°) | 9.4 × 3.6 × 10.2 |
| 2 Comprados | Power bank ELG PB102BK | carcaça | 149.0 × 69.0 × 15.0 |
| 2 Comprados | Power bank ELG PB102BK | botão | 9.0 × 0.4 × 4.0 |
| 2 Comprados | Receptor Qi + adaptador | folha e bobina | 75.0 × 45.0 × 1.1 |
| 2 Comprados | Receptor Qi + adaptador | bobina | 40.0 × 40.0 × 0.2 |
| 2 Comprados | Receptor Qi + adaptador | rabicho | 35.5 × 1.0 × 8.8 |
| 2 Comprados | Receptor Qi + adaptador | plugue micro-USB do Qi | 12.0 × 10.0 × 5.0 |
| 2 Comprados | Receptor Qi + adaptador | adaptador micro-USB F -> USB-C M reto | 21.5 × 12.0 × 6.5 |
| 2 Comprados | Cabo USB-A / micro-USB reto (20 a 30 cm) | plugue USB-A reto | 41.5 × 17.0 × 9.0 |
| 2 Comprados | Cabo USB-A / micro-USB reto (20 a 30 cm) | plugue micro-USB reto | 32.5 × 12.0 × 8.0 |
| 2 Comprados | Cabo USB-A / micro-USB reto (20 a 30 cm) | cabo | 14.1 × 10.3 × 25.1 |
| 2 Comprados | Cabo USB-A / micro-USB reto (20 a 30 cm) | sobra do cabo enrolada | 25.6 × 25.6 × 7.2 |
| 2 Comprados | Capacitor 1000 µF 16 V | corpo 1000 µF | 20.0 × 10.0 × 10.0 |
| 2 Comprados | Capacitor 1000 µF 16 V | terminais | 4.1 × 5.6 × 0.6 |
| 3 Fiação | servo -> GPIO 13 (S) | fio | 102.1 × 11.0 × 17.1 |
| 3 Fiação | servo -> GPIO 13 (V) | fio | 102.1 × 11.0 × 17.1 |
| 3 Fiação | servo -> GPIO 13 (V) | housing Dupont | 2.5 × 7.5 × 14.5 |
| 3 Fiação | servo -> GPIO 13 (G) | fio | 102.1 × 11.0 × 17.1 |
| 3 Fiação | chave OUT -> GPIO 27 S | fio | 38.0 × 8.7 × 15.8 |
| 3 Fiação | chave OUT -> GPIO 27 S | housing Dupont | 39.1 × 14.0 × 14.5 |
| 3 Fiação | chave GND -> GPIO 27 G | fio | 40.5 × 13.8 × 15.8 |
| 3 Fiação | chave GND -> GPIO 27 G | housing Dupont | 41.6 × 14.0 × 14.5 |
| 3 Fiação | semáforo R -> GPIO 26 S | fio | 45.7 × 53.7 × 19.3 |
| 3 Fiação | semáforo R -> GPIO 26 S | housing Dupont | 42.5 × 54.8 × 14.5 |
| 3 Fiação | semáforo Y -> GPIO 33 S | fio | 50.8 × 53.7 × 16.7 |
| 3 Fiação | semáforo Y -> GPIO 33 S | housing Dupont | 47.6 × 54.8 × 14.5 |
| 3 Fiação | semáforo G -> GPIO 25 S | fio | 48.2 × 53.7 × 14.2 |
| 3 Fiação | semáforo G -> GPIO 25 S | housing Dupont | 45.1 × 54.8 × 14.5 |
| 3 Fiação | semáforo GND -> GPIO 25 G | fio | 48.2 × 48.6 × 21.8 |
| 3 Fiação | semáforo GND -> GPIO 25 G | housing Dupont | 45.1 × 49.7 × 16.7 |
| 3 Fiação | capacitor + -> GPIO 12 V | fio | 30.2 × 55.9 × 28.7 |
| 3 Fiação | capacitor + -> GPIO 12 V | housing Dupont | 44.0 × 57.0 × 22.6 |
| 3 Fiação | capacitor - -> GPIO 12 G | fio | 30.2 × 48.3 × 28.7 |
| 3 Fiação | capacitor - -> GPIO 12 G | housing Dupont | 44.0 × 49.4 × 22.6 |
| 4 Fixadores | Parafusos | parafuso do braço do servo | 4.2 × 1.2 × 4.2 |

**Resultado: tudo certo.**
