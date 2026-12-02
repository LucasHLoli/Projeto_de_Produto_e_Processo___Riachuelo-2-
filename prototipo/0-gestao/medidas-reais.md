# Medidas reais das peças compradas

Pesquisa feita em 28/11/2026, partindo da aba "Medidas x projeto" de `prototipo/pedido-materiais-PRO3474-grupo4-v2.xlsx`. Todas as medidas em mm.

Tipo de fonte em cada número:

- **[F]** fabricante (site, datasheet ou imagem oficial da marca)
- **[L]** anúncio de loja
- **[C]** comunidade (medição publicada por usuário, footprint KiCad, biblioteca OpenSCAD)
- **[E]** estimativa nossa, tirada de foto ou desenho com escala. Serve para rascunho, não para furar.

Quando as fontes discordam, todos os valores aparecem. "não encontrado" quer dizer que nenhuma fonte trouxe o número.

## Resumo para o CAD

| Peça | Medida externa (C × L × A) | Furos de fixação | Conectores e o que sai para fora | Confiança |
|---|---|---|---|---|
| ESP32 DevKit V1 30 pinos USB-C | 51,5 a 51,8 × 28,2 a 28,3; PCB 1,6 | 4 furos Ø2,8 a 3,0; centros a 23,0 × 46,0 [C] | Fileiras a 25,4 [C]; USB-C no centro de uma ponta curta, sai ~1 mm além da borda [C/E]; pinos por baixo ~8,5 [E] | média, medir furos |
| Expansor ESP32 30 pinos (Mamute) | 68,6 × 53,4 [L]; altura 16 com barras [L] | 4 furos Ø3,4; distâncias 50,81 / 52,52 / 27,96 / 48,39 [L] | P4, micro-USB e USB-C na mesma ponta curta [L foto] | boa (desenho de loja do mesmo modelo) |
| Servo SG90 | corpo 22,2 a 22,7 × 11,8 a 12,4; topo do corpo 26,4 a 27; até topo do eixo 29,4 a 31 | orelhas 32,2 a 32,4; furos Ø2,6 a 27,94 entre centros [C] | eixo a ~5,1 da ponta do corpo [C]; base da orelha a 15,6 a 17 do fundo | boa |
| Servo MG90S | corpo 22,5 a 22,9 × 12 a 12,4; topo do corpo 28,4; até topo do eixo 32,5 | orelhas 32,1 a 32,5; furos Ø2,2 a 28,32 entre centros [C] | eixo a ~5,3 da ponta do corpo [C]; base da orelha a 18,3 a 21 do fundo | boa |
| Chave fim de curso YL-99 | 25 × 13,7 × 5,8 [L] | 1 furo (Ø não encontrado) | 3 pinos retos (VCC, GND, OUT) na ponta oposta à chave; haste passa da borda | baixa, medir |
| Semáforo LED 8 mm | 56 × 21 × 11 [F distribuidor] | furos Ø3 [F distribuidor] | 4 pinos retos (GND, R, Y, G) saindo da ponta; LEDs a ~12 a 13 entre centros [E] | média |
| Power bank ELG PB102BK | 149 × 69 × 15 [L Amazon] | não tem | USB-A, USB-C, USB-A na face curta de cima; micro-USB na lateral longa esquerda perto do topo; botão na lateral direita [F imagem] | boa no tamanho, posição só por foto |
| Receptor Qi Comtac 9353 | ~75 × 45, fino (~1) | não tem | rabicho de flex com micro-USB numa ponta curta | baixa, medir |
| Base HyperX ChargePlay | 215,05 × 90,91 × 17,36 [F] | não tem | 2 bobinas a ~47 de cada ponta, no meio da largura, ~121 entre centros [E sobre desenho F] | boa no tamanho, bobinas estimadas |
| Capacitor 1000 µF 16 V | Ø10 × 16 (mais comum) ou Ø10 × 20 | não tem | terminais radiais a 5 entre si | média, medir o comprado |
| Ímã neodímio 15 × 5 | Ø15 × 5, ±0,1 | não tem | não tem | boa |
| Pino de etiqueta antifurto | haste Ø~1,2; comprimento 16 ou 19; cabeça Ø12 a 13 | não tem | não tem | média |

O que ainda precisa de paquímetro antes de imprimir: furos e altura do ESP32 com pinos, altura total do conjunto ESP32 + expansor, haste e furo do YL-99, distância entre LEDs do semáforo, receptor Qi (tamanho, espessura e comprimento do rabicho), capacitor comprado, garra antifurto.

## 1. ESP32 DevKit V1, 30 pinos, ESP-WROOM-32, USB-C, CP2102

Anúncio comprado: https://www.amazon.com.br/dp/B0GZ4G9984 (fabricante "Leixinrui Eletronicos", 15 g). O anúncio não traz medidas. As fotos mostram a placa DOIT de 30 pinos com USB-C no meio de uma ponta curta, botões EN e BOOT um de cada lado do USB, CP2102 e regulador 1117 do mesmo lado do módulo, e 4 furos nos cantos.

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Placa C × L | 51,8 × 28,2 | https://forum.fritzing.org/t/doit-esp32-devkit-v1/6158/9 (usuário noiasca, medido) | C |
| Placa C × L | 51,8 × 28,2 | https://mischianti.org/doit-esp32-dev-kit-v1-high-resolution-pinout-and-specs/ (resposta do autor) | C |
| Placa C × L | 51,45 × 28,33 | https://www.espboards.dev/esp32/esp32doit-devkit-v1/ | C |
| Placa C × L | 51,5 × 28,3 (contorno do silk) | footprint KiCad corrigido https://github.com/syauqibilfaqih/ESP32-DevKit-V1-DOIT (ESP32_30pin.kicad_mod) | C |
| Placa C × L × A | 51,4 × 28,5 × 15 | https://tinkered.ai/components/esp32-devkit-v1 | C |
| Distância entre fileiras de pinos | 25,40 (centro a centro) | footprint KiCad syauqibilfaqih (pinos em x = −11,93 e +13,47) | C |
| Distância entre fileiras de pinos | 25,40 (pinos em x = ±12,7) | https://github.com/davidkleymann/doit-esp32-devkit-kicad | C |
| Passo dos pinos | 2,54; 15 pinos por fileira (35,56 do primeiro ao último) | footprint KiCad syauqibilfaqih | C |
| Primeiro pino até a borda | 8,1 do lado do USB e 7,9 do lado da antena (KiCad); 10,3 e 6,7 (noiasca) | KiCad syauqibilfaqih; fórum Fritzing | C, discordam |
| Furos de fixação | 4 furos Ø3,0; centros 23,0 entre si na largura e 46,0 no comprimento; centro a ~2,5 a 3,0 da borda | footprint KiCad syauqibilfaqih (Edge.Cuts) | C |
| Furos de fixação | Ø2,8; 0,8 da borda do furo até a borda da placa; "43,9 entre os furos de cima e de baixo" (não diz se é entre bordas ou centros) | fórum Fritzing, noiasca | C |
| Módulo ESP-WROOM-32 | 18,00 × 25,50 × 3,10 (±0,10) | datasheet Espressif, https://documentation.espressif.com/esp32-wroom-32_datasheet_en.pdf | F |
| Espessura da PCB | não encontrado (padrão de mercado 1,6) | | |
| USB-C | centrado na ponta curta oposta à antena; o corpo do conector passa ~1 da borda | footprint KiCad (retângulo do USB vai até 1,0 além da borda); fotos do anúncio | C/E |
| Altura do lado de cima (PCB + módulo) | ~4,7 (1,6 + 3,1); o USB-C fica na mesma faixa | soma das linhas acima | E |
| Pinos por baixo | não encontrado no anúncio; barra 2,54 comum deixa ~2,5 de plástico + ~6 de pino abaixo da PCB, ~8,5 no total | valor típico de barra de pinos | E, medir |

Observação: placas "DevKit V1" são clones e os furos variam entre fabricantes (por isso as fontes discordam em 0,5 a 1 mm). As fileiras a 25,4 batem nas duas fontes.

## 2. Placa expansora ESP32 30 pinos com S/V/G, micro-USB, USB-C e P4

Anúncio comprado: https://www.mamuteeletronica.com.br/placa-shield-expansao-de-modulo-esp32-wroom-32-wifi-e-bluetooth-30-pinos-e-usb-micro-tipo-c-22386 . Fabricante indicado: "IMP". O mesmo modelo (foto igual, texto "ESP32 ESP32S 30P Expansion board") tem desenho de cotas na loja Makers Electronics.

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Dimensões | 16 × 54 × 69 (aprox.); 24 g | Mamute (link acima) | L |
| Dimensões | 68,6 × 53,4 | desenho de cotas, https://makerselectronics.com/product/expansion-board-for-esp32-30p-usb-c/ (imagem ESP32-EXP-2-1.jpg) | L (outro vendedor, mesmo modelo) |
| Dimensões | 68 × 53,5 | mesma loja, outra imagem | L |
| Dimensões | 72 × 55 × 10 | listagem citada em busca (vendedor indiano, robu.in) | L, discorda |
| Furos | 4 furos Ø3,4 | desenho Makers Electronics | L |
| Posição dos furos (desenho em vista por baixo, conectores à esquerda) | par do lado dos conectores: 48,39 entre centros; par do lado oposto: 27,96 entre centros; na horizontal 52,52 (par de cima) e 50,81 (par de baixo) | desenho Makers Electronics | L |
| Comparação | o contorno 68,6 × 53,4 e os furos (27,96 / 50,81) batem com o padrão do Arduino Uno. Vale conferir com o desenho oficial do Uno se for usar um suporte padrão | dedução nossa | E |
| Conectores | P4 (DC 6,5 a 16 V), micro-USB e USB-C, todos na mesma ponta curta; o P4 passa da borda da placa | fotos da Mamute e da Makers Electronics | L (foto) |
| Fileiras de soquete fêmea para o ESP32 | não encontrado em número; deve casar com 25,4 do ESP32 | | medir |
| Altura do soquete fêmea | não encontrado (barra fêmea 2,54 comum tem ~8,5) | | E |
| Altura com o ESP32 encaixado | não encontrado. Conta aproximada: PCB 1,6 + soquete 8,5 + PCB do ESP32 1,6 + módulo 3,1 ≈ 15 acima da face de baixo do expansor, mais as pontas de solda por baixo (~2) | soma de valores típicos | E, medir |
| Jumper 5 V / 3,3 V e pinos S/V/G | ao lado das fileiras, pinos machos para cima | fotos | L |

## 3. Micro servo SG90 (TowerPro)

Anúncio comprado: https://www.saravati.com.br/micro-servo-motor-9g-sg90.html (marca "CF Sunbird / Tower Pro", cabo 200, 10 g, "32 largura × 12 profundidade × 32 altura", vem com 3 braços).

Letras do desenho oficial TowerPro (https://www.towerpro.com.tw/product/sg90-7/ e imagem-chave http://torqpro.com/wp-content/uploads/2014/07/小馬達尺寸標示圖B.jpg): A = fundo até o topo do eixo; B = comprimento do corpo; C = fundo até o topo da caixa (sem o eixo); D = largura; E = comprimento com as orelhas; F = fundo até a orelha.

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Corpo C × L | 22,7 × 12,2 (B, D) | TowerPro site | F |
| Corpo C × L | 22,2 × 11,8 | datasheet TowerPro clássico (cópia em https://tams.informatik.uni-hamburg.de/lehre/2023ss/vorlesung/es/doc/sg90.pdf) | F |
| Corpo C × L | 22,62 × 12,38 | biblioteca OpenSCAD com servos medidos, https://github.com/GetBurning/servo_lib (servos/sg90_clone.scad) | C |
| Dimensão geral | 23 × 12,2 × 29 | TowerPro site (linha "Dimension") | F |
| Altura até o topo da caixa (C) | 27 | TowerPro site | F |
| Altura até o topo da caixa | 26,36 (15,56 + 2,46 + 8,34) | servo_lib medido | C |
| Altura até o topo do eixo (A) | 30,3 | TowerPro site | F |
| Altura até o topo do eixo | 31 | datasheet clássico | F |
| Altura até o topo do eixo | 29,44 (eixo sobe 3,08 acima da caixa) | servo_lib medido | C |
| Altura (loja) | 32 | Saravati | L |
| Orelhas de ponta a ponta (E) | 32,3 / 32,2 / 32,38 | TowerPro site / datasheet clássico / servo_lib | F / F / C |
| Fundo até a orelha (F) | 17 (site) ou 16 (datasheet clássico) | TowerPro | F, discordam |
| Fundo até a face de baixo da orelha | 15,56 | servo_lib | C |
| Espessura da orelha | 2,46 | servo_lib | C |
| Espessura da orelha | 2,5 | https://microservomotor.com/common-specifications-and-parameters/micro-servo-mounting-pattern.htm (site de conteúdo, confiável pouco) | C |
| Furos das orelhas | Ø2,6, centros a ±13,97 do meio do corpo (27,94 entre centros) | servo_lib medido | C |
| Furos das orelhas | "cerca de 27,5 a 28 entre centros"; parafuso autoatarraxante ST2,2 | https://kapycad.com/en/academy/standards/motor-mounts | C |
| Furos | são ranhuras abertas para fora (U), não furos fechados | desenho TowerPro | F |
| Posição do eixo | centro do eixo a 6,19 do meio do corpo, isto é ~5,1 da ponta mais próxima do corpo | servo_lib medido | C |
| Eixo estriado | Ø4,0 (servo_lib), 20 dentes | servo_lib | C |
| Eixo estriado | Ø~4,8 com dentes, 21 dentes "na maioria" | kapycad; https://www.kpower.com/insight_driver/7062.html | C, discordam no nº de dentes |
| Braço simples | furos Ø1,4 a cada 2, do 5 ao 17 a partir do centro do eixo; espessura da chapa 2; altura do cubo 5; cubo Ø6 | https://kernelcad.com/standards/servo-horn/ (de FreeCAD library) | C |
| Comprimento total do braço simples | não encontrado (pelo item acima, ~19 a 20 do centro do eixo até a ponta) | | E |
| Saída do cabo | pela face curta do lado do eixo, junto do fundo | desenho-chave TowerPro | F |
| Altura da saída do cabo | não encontrado | | medir |
| Cabo | 200 (Saravati); conector fêmea 3 vias 2,54 | Saravati | L |

## 4. Micro servo MG90S (TowerPro)

Anúncio comprado: https://www.makerhero.com/produto/micro-servo-mg90s-towerpro/ ("35,5 × 32,5 × 12", cabo ~175, 13,4 g, vem com 3 braços).

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Corpo C × L | 22,8 × 12,4 (B, D) | https://www.towerpro.com.tw/product/mg90s-3/ | F |
| Corpo C × L | 22,5 × 12 | datasheet TowerPro (cópia em https://www.electronicoscaldas.com/datasheet/MG90S_Tower-Pro.pdf) | F |
| Corpo C × L | 22,92 × 12,38 | https://github.com/GetBurning/servo_lib (servos/mg90s_clone.scad) | C |
| Dimensão geral | 22,8 × 12,2 × 28,5 | TowerPro site | F |
| Altura até o topo da caixa (C) | 28,4 | TowerPro site | F |
| Altura até o topo da caixa | 28,46 (18,31 + 2,53 + 7,62) | servo_lib | C |
| Altura até o topo do eixo (A) | 32,5 | TowerPro site | F |
| Altura até o topo do eixo | 32,46 (eixo sobe 4,0) | servo_lib | C |
| Altura com braço | 35,5 | datasheet TowerPro e MakerHero | F / L |
| Orelhas (E) | 32,1 / 32,5 / 32,38 | TowerPro site / datasheet / servo_lib | F / F / C |
| Fundo até a orelha (F) | 18,5 (site); 21 (datasheet antigo, cota até a orelha) | TowerPro | F, discordam |
| Fundo até a face de baixo da orelha | 18,31 | servo_lib | C |
| Espessura da orelha | 2,53 | servo_lib | C |
| Furos das orelhas | Ø2,2, centros a ±14,16 do meio do corpo (28,32 entre centros) | servo_lib | C |
| Posição do eixo | 6,19 do meio do corpo, ~5,3 da ponta mais próxima | servo_lib | C |
| Eixo estriado | metálico, Ø4,7, 20 dentes; furo roscado no topo (foto oficial MG90S-b.jpg) | servo_lib; TowerPro | C / F |
| Braço simples | não encontrado específico do MG90S | | medir |
| Saída do cabo | igual ao SG90 (face curta, lado do eixo, junto do fundo) | desenho TowerPro | F |
| Cabo | ~175 | MakerHero | L |

## 5. Módulo chave fim de curso com LED, 3 pinos

Anúncio comprado: https://curtocircuito.com.br/modulo-chave-fim-de-curso.html . A foto mostra a placa azul "YL-99": micro chave preta "2A 125V AC" com haste metálica na ponta, LED SMD, dois resistores, 1 furo de fixação no meio da placa e 3 pinos machos retos (VCC, GND, OUT) saindo na ponta oposta à chave, paralelos à placa.

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Dimensões | 25 × 13,7 × 5,8; 3 g; 3 a 12 V | Curto Circuito | L |
| Dimensões | 32 × 10 × 10 (aprox.), 2 furos | https://docs.cirkitdesigner.com/component/2c0228c7-c5f8-40ec-a836-ebf4c49a9722/yl-99-limit-switch-and-led | C, pouco confiável |
| Dimensões | 27 × 10 × 10, furo Ø2 | https://docs.cirkitdesigner.com/component/c17e9b65-9483-473d-8619-9befa424461c/yl-99-limit-switch | C, pouco confiável |
| Furo de fixação | 1 furo, perto do centro (foto da Curto); diâmetro não encontrado | foto | L |
| Comprimento e altura da haste | não encontrado | | medir |
| Posição da chave | na ponta oposta aos pinos, ocupando toda a largura da placa | foto | L |
| Pinos | 3 pinos 2,54 retos, apontando para fora na ponta curta, no plano da placa | foto | L |

A medida 25 × 13,7 bate com a planilha anterior e cabe no espaço reservado. Haste e furo ficam para medir.

## 6. Módulo semáforo LED 8 mm

Anúncio comprado: https://www.makerhero.com/produto/modulo-semaforo-led/ (LED 8 mm difuso, 5 V ou 3,3 V, pinos GND, R, Y, G; sem medidas). A foto mostra placa em "T": faixa dos LEDs e, na ponta, uma cabeça mais larga com 2 furos e os 4 pinos retos apontando para fora no plano da placa.

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Dimensões | 56 × 21 × 11 | datasheet AZ-Delivery, https://cdn.shopify.com/s/files/1/1509/1638/files/LED_Ampel_Modul_Datenblatt_AZ-Delivery_Vertriebs_GmbH.pdf | F (distribuidor que vende como produto próprio) |
| Dimensões | 56 × 21 × 11 | https://www.berrybase.de/en/led-traffic-light-module-with-3x-8mm-led-red-yellow-green-5v | L |
| PCB | 56 × 13 (faixa dos LEDs) | https://protosupplies.com/product/traffic-light-led-module/ | L |
| Furos | Ø3 (2 furos na cabeça do T, um de cada lado dos pinos) | AZ-Delivery; Berrybase; foto MakerHero | F / L |
| LED | Ø8 | MakerHero, AZ-Delivery | L / F |
| Distância entre centros dos LEDs | não encontrado; ~12 a 13 pela foto da MakerHero | foto | E, medir |
| Altura do LED acima da placa | não encontrado; o total de 11 inclui LED + placa | | medir |
| Pinos | 4 pinos 2,54 retos na ponta, ordem GND, R, Y, G | MakerHero | L |

## 7. Power bank ELG PB102BK 10.200 mAh

Anúncio comprado: https://www.magazineluiza.com.br/carregador-portatil-power-bank-elgpb102bk-10200mah-original-display-digital-pd20w-quick-charge-225w/p/fg519ed5gd/te/accp/ (a página bloqueia leitura automática; as medidas vieram do anúncio do mesmo modelo na Amazon).

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| C × L × A | 149 × 69 × 15 ("14,9C x 6,9L x 1,5 espessura cm") | https://www.amazon.com.br/dp/B0DJ3LHDG4 (modelo PB102BK, ANATEL 05169-19-11044) | L |
| Peso | ~280 g com embalagem (versão branca PB102WH) | https://www.kabum.com.br/produto/992904/ | L |
| Face curta de cima | USB-A (saída 1), USB-C (entrada/saída), USB-A (saída 2), da esquerda para a direita, USB-C no meio | imagens oficiais ELG no anúncio Amazon | F (imagem) |
| Micro-USB (só entrada) | na lateral longa esquerda, perto do topo | imagem oficial ELG ("Entrada Micro USB") | F (imagem) |
| Botão (liga o visor) | na lateral longa direita, a ~1/4 do comprimento a partir do topo | imagem oficial ELG | F (imagem), posição exata não encontrada |
| Visor | na face da frente, perto do topo, numa janela escura que ocupa ~1/3 do comprimento | imagem oficial ELG | F (imagem) |
| Distâncias das portas às bordas | não encontrado | | medir |
| Entradas e saídas | entrada micro-USB e USB-C 5 V/3 A, 9 V/2 A, 12 V/1,5 A; saída USB-C PD 20 W; USB-A QC 22,5 W | https://www.terabyteshop.com.br/produto/36002/ | L |

## 8. Receptor Qi Comtac 9353, micro-USB

Anúncio comprado: https://www.kabum.com.br/produto/177521/receptor-de-carregador-sem-fio-padrao-qi-comtac-conector-micro-usb-para-smartphone-antigo-9353 . Página da marca: https://comtacmg.com/produto/receptor-de-carregador-sem-fio/ (código 21149353, DC 5 V 1 A, "ultra fino"). Nenhuma das duas traz medidas. A foto mostra uma folha retangular preta com um rabicho de circuito flexível (não é cabo redondo) saindo de uma ponta curta, terminando no plugue micro-USB.

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Folha | 45 × 75 | planilha anterior ("ficha da Atera"); não consegui reabrir essa fonte | L, não reconfirmado |
| Folha | ~62 × 45 × 1,1 (receptor genérico do mesmo tipo) | https://www.cnx-software.com/2014/10/27/add-wireless-charging-to-almost-any-smartphone-or-tablet/ | C, outro fabricante |
| Folha | 70 × 45, 4 g (receptor Exbom parecido) | https://www.kabum.com.br/produto/526384/ | L, outro fabricante |
| Espessura | não encontrado ("ultra fino") | Comtac | |
| Comprimento do rabicho | não encontrado (a planilha anterior cita 3 cm, sem fonte) | | medir |
| Plugue | micro-USB macho; tamanho do plugue não encontrado | | medir |

## 9. Base de carga sem fio HyperX ChargePlay Base

Anúncio comprado: https://www.amazon.com.br/dp/B07ZFXTGS6

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| C × L × A | 215,05 × 90,91 × 17,36 | imagem de cotas oficial HyperX no anúncio Amazon (https://m.media-amazon.com/images/I/51mAZ75fvDL._AC_SL1428_.jpg) | F |
| C × L × A | 215,04 × 90,91 × 17,36; 135 g | https://memoryexpress.com/Products/MX00120812 | L |
| C × L × A | 21,5 × 9,09 × 1,74 cm; 254 g | Amazon (ficha) | L |
| Formato | estádio (pontas em meio círculo de raio ~45); calha central elevada de ~19 de largura, que é o ponto mais alto (17,36) | imagem de cotas | F / E |
| Altura da placa fora da calha | ~8,5 | medido sobre a imagem de cotas | E |
| Centros das bobinas | 2 bobinas, cada uma no meio de uma metade, no eixo da largura (a ~45,5 de cada borda longa) | anéis tracejados da imagem oficial | F (imagem) |
| Centro da bobina até a ponta curta | ~47 (esquerda 47,2; direita 47,0) | medido em pixels na imagem oficial (escala 5,47 px/mm) | E |
| Distância entre centros das bobinas | ~121 | idem | E |
| Diâmetro do anel marcado | ~42 (é o alvo desenhado na superfície, não o tamanho real da bobina) | idem | E |
| Potência | até 10 W por lado, 15 W no total; fonte 24 W; cabo USB-C 1,8 m | Memory Express; https://www.ldlc.com/en/product/PB00278056.html | L |

## 10. Capacitor eletrolítico 1000 µF 16 V

A MakerHero não informa o tamanho. Valores de peças de catálogo com essa especificação:

| Peça | Tamanho | Fonte | Tipo |
|---|---|---|---|
| Panasonic ECA-1CM102 | Ø10 × 16, terminais a 5 | https://octopart.com/part/panasonic/ECA1CM102 | F (via distribuidor) |
| Nichicon UVR1C102MPD | Ø10 × 16, terminais a 5 | https://www.arrow.com/en/products/uvr1c102mpd/nichicon | F (via distribuidor) |
| Nichicon UHV1C102MPD | Ø10 × 16 | https://www.arrow.com/en/products/uhv1c102mpd/nichicon | F (via distribuidor) |
| Panasonic EEU-FM1C102 (105 °C) | Ø10 × 20 | https://www.arrow.com/en/products/eeu-fm1c102/panasonic.html | F (via distribuidor) |

Para o CAD: reservar Ø10,5 × 21 (cobre os dois casos) e medir o que chegou. O terminal sai uns 15 a 20 a mais, a cortar.

## 11. Extras

### Ímã de neodímio disco 15 × 5 N50

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Ø × altura | 15 × 5, tolerância ±0,1 | https://enesmagnets.pl/en/permanent-magnets/neodymium-sintered/cylindrical-magnets/d15-x-5-n38-neodymium-magnet-ndfeb.html (N38) | F |
| Força | ~4,75 kg (N38, contra aço polido, sem folga). Valor de N50 15 × 5 não encontrado; deve ser um pouco maior | Enes Magnets | F |
| Força | 4,34 kg (Eclipse N35, 15 × 5) | https://uk.rs-online.com/web/p/neodymium-magnets/8734981 | F (via distribuidor) |
| Revestimento | Ni-Cu-Ni, magnetização axial | Enes Magnets | F |

Para encaixe impresso: furo Ø15,2 a 15,3 com 5,2 de fundo.

### Etiqueta antifurto rígida (garra e pino)

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Diâmetro da haste do pino | ~1,2 ("padrão da indústria"; ranhuras circulares) | patente US9053623B2, https://patents.google.com/patent/US9053623 ; patente CA 2403400, https://brevets-patents.ic.gc.ca/opic-cipo/cpd/eng/patent/2403400/summary.html | C (patente) |
| Comprimento da haste | 16 (mais comum); 19 também existe | https://www.vitag.com.au/products/metal-pin-grooved/ ; listagem chinesa citada em busca | L |
| Cabeça do pino | Ø12 (metal liso), Ø15 (metal abaulado), Ø20 (plástico), Ø13 (listagem chinesa) | https://www.vitag.com.au/products/metal-pin-grooved/ ; https://www.vitag.com.au/products/metal-pin-smooth | L |
| Pino "16 × 11" | 16 de comprimento, 11 provavelmente da cabeça | https://cablematic.com/en/products/pin-anti-theft-eas-rf-82mhz-16x11mm-100-units-XX092/ | L |
| Garra de esferas (ball clutch) | três esferas; graus "Standard, Super, Hyper" | resultados de busca de fornecedores | L |
| Diâmetro e altura da garra (insert) | não encontrado | | medir uma etiqueta real |
| Etiqueta tipo "lápis" | não encontrado | | medir |

## O que mudou em relação à planilha "Medidas x projeto"

- ESP32: a planilha estimava 53 × 28 pela foto. As fontes dão 51,5 a 51,8 × 28,2 a 28,3, com fileiras a 25,4 (agora confirmado por dois footprints KiCad).
- Expansor: a planilha tinha só 16 × 54 × 69. Agora há desenho com 68,6 × 53,4, 4 furos Ø3,4 e as distâncias entre furos.
- SG90 e MG90S: somei furos (27,94 e 28,32 entre centros), espessura da orelha (~2,5), altura da orelha e posição do eixo, de servos medidos (servo_lib).
- Semáforo: a planilha dizia "não informa". Há 56 × 21 × 11 e furos Ø3 no datasheet AZ-Delivery. Falta a distância entre LEDs.
- Power bank: confirmado 149 × 69 × 15 e a posição das portas pela imagem oficial.
- HyperX: confirmado 215 × 91 × 17,4 pela imagem oficial, com bobinas a ~47 de cada ponta.
- Receptor Qi: o 45 × 75 da planilha não foi reconfirmado; tratar como a medir.

## Revisão 2 (28/11/2026)

Segunda passada só nos pontos fracos. Mesmos tipos de fonte: F, L, C, E. O veredito compara com o valor que está no CAD.

### 1. Etiqueta tipo lápis (pencil tag)

Formato (fotos oficiais Intelbras e Vitag): corpo achatado com uma "cabeça" cilíndrica numa ponta, em L. A cabeça tem uma face plana com o furo do pino e, do lado oposto, uma cúpula. A "espessura" das fichas é a altura dessa cabeça, no eixo do pino.

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| C × L × A | 46 × 13 × 18,5 (±0,5), AM 58 kHz, "força de travamento padrão" | Intelbras TAG 1002, https://backend.intelbras.com/sites/default/files/2024-09/datasheet-tag-1002-pt.pdf | F |
| C × L × A | 56 × 16 × 18,5 (±0,5), "lock strength standard" | Dahua T069, https://www.dahuasecurity.com/ea/products/All-Products/Security-Screening/EAS/AM-Tags/ISC-ETA5-T069 | F |
| C × L × A | 45,5 × 12,7 × 17,2 (±0,5) | Dahua T010C, https://www.dahuasecurity.com/products/All-Products/Security-Screening--ESL--EAS/EAS/AM-Tags/ISC-ETA5-T010C | F |
| C × L | 53 × 15; 8,8 g; "exige detacher Superlock forte" | Vitag, https://www.vitag.com.au/wp-content/uploads/2017/05/Pencil-Tag-Brochure-v171122.pdf | F (marca própria) |
| C × L | 61 × 15 (versão "Super Pencil") | https://www.vitag.com.au/wp-content/uploads/2017/06/Super-Pencil-Tag-Brochure-v0921.pdf | F |
| Face do pino × face do ímã | o pino entra pela face plana da cabeça (furo visível); a cúpula fica no lado oposto. Que o ímã encosta na cúpula: não encontrado em fonte, só pelas fotos e pelo uso comum | fotos Intelbras e Vitag acima | E |
| Centro da garra até a ponta | ~6,5 a 8 (metade da largura, porque a cabeça é um cilindro do diâmetro do corpo) | fotos acima | E |
| Ø do furo da garra, parede, altura do corpo achatado | não encontrado | | medir |

Veredito: **contradito**. 60 × 18 × 15 não bate com nenhuma ficha. Faixa real: 46 a 56 × 13 a 16 × 17,2 a 18,5. Garra a ~7 da ponta, não a 12.

### 2. Pino

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Ø da haste | 1,2 ("padrão desde o início da indústria") | https://patents.google.com/patent/US9053623 | C (patente) |
| Comprimento | 16 ou 19 | https://china.org.ru/product/62266773911 ; https://www.vitag.com.au/products/pin-19mm-grooved-metal-dome-head/ | L |
| Comprimento 21 | não encontrado | | |
| Cabeça | plana Ø12 (pino de 16); metal abaulada 15 (pino de 19); Ø13 | https://www.vitag.com.au/products/metal-pin-grooved/ ; Vitag 19 mm acima; china.org.ru acima | L |
| Altura da cabeça | não encontrado (só "low-profile") | Vitag | |

Veredito: haste Ø1,2 × 16 **confirmado**; cabeça Ø12,5 dentro da faixa 12 a 13; altura 3,5 **sem fonte**.

### 3. Ímã contra detacher

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Detacher "Standard" | 4.500 GS | Dahua ISC-ED0006, https://www.dahuasecurity.com/products/security-screening-&-esl-&-eas/eas/detacher/isc-ed0006 | F |
| Detachers comuns | 5.000 (ED0009); ≥5.500 (ED0008) | https://www.dahuasecurity.com/products/security-screening-&-esl-&-eas/eas/detacher/isc-ed0009 ; .../isc-ed0008 | F |
| Detacher "Super" | 9.500 GS (ED0005); 11.000 (ED-0919) | https://www.dahuasecurity.com/tr/Products/All-Products/Security-Screening/EAS/Accessories/ISC-ED0005 | F |
| Detacher "golf" de loja | 12.000 GS | https://www.newegg.com/p/2YG-06X4-00001 | L |
| Br do N50 | 1,40 a 1,46 T | https://www.supermagnete.ch/eng/physical-magnet-data | F |
| Fórmula no eixo | B(z) = Br/2 · [(z+L)/√((z+L)²+R²) − z/√(z²+R²)] | https://kjmagnetics.com/blog/surface-fields-101 ; https://www.kjmagnetics.com/fieldcalculator.asp | F |
| 1 ímã 15 × 5 N50, no eixo | 0 mm: 3.900 a 4.000 G; 1 mm: 3.450 a 3.570; 3 mm: 2.500 a 2.600 | conta nossa com a fórmula | E |
| 2 empilhados (15 × 10) | 0 mm: 5.600 a 5.800; 1 mm: 4.860 a 5.030; 3 mm: 3.460 a 3.590 | conta nossa | E |
| 3 empilhados (15 × 15), Br 1,42 | 1 mm: ~5.500; 3 mm: ~3.900 | conta nossa | E |

Conclusão: 2 × N50 15 × 5 com ~1 mm de folga dá ~4.900 G na face da etiqueta. Isso empata com um detacher "Standard" (4.500 a 5.500), mas a garra fica alguns mm para dentro da cúpula, e o campo do nosso ímã pequeno cai mais rápido que o de um detacher grande. Para etiqueta lápis que pede "Superlock" (9.500 a 12.000) **não basta**. Talvez abra uma etiqueta padrão; uma lápis "super", provavelmente não. Testar com a etiqueta real antes de fechar o CAD. Não achei teste publicado com ímãs empilhados.

### 4. Chave fim de curso YL-99

Não há desenho do YL-99. A micro chave preta segue o padrão 12,8 × 5,8; usei a ficha Würth desse padrão.

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Corpo da micro chave | 12,8 × 5,8 × 6,5 (±0,15) | Würth WS-MITV 463092691402, https://www.we-online.com/catalog/datasheet/463092691402.pdf | F (mesmo padrão, outra marca) |
| Furos da micro chave | Ø2,0 a 2,2; 6,5 entre centros (leitura do desenho) | idem | F, conferir |
| Haste dessa versão | ~12,8 (haste curta); a do YL-99 parece mais longa | idem; foto Curto Circuito | F / E |
| Força | 80 g máx.; retorno 5 g mín. | idem | F |
| Curso | posição livre ≤10, aciona em 6,8 ±1,2 (≈3 de curso), sobrecurso ≥0,55 | idem | F |
| Haste de 19 e furo da placa | não encontrado | | medir |

Veredito: placa 25 × 13,7 segue só com a loja; corpo 12,8 × 5,8 × 6,5 **confirmado** (mesmo padrão); haste ~19 **desconhecida**.

### 5. Receptor Qi Comtac 9353

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Medidas | não traz (só "ultra fino", 5 V 1 A, 300 g com embalagem) | https://www.kabum.com.br/produto/177521/ | L |
| Parecido (Exbom) | 70 × 45, 4 g | https://www.kabum.com.br/produto/526384/ | L, outra marca |
| Rabicho (Adafruit 40 mm) | 40 | https://www.adafruit.com/products/2115 | L, outra marca |

Veredito: **desconhecido**. 75 × 45 × ~1 continua sem fonte.

### 6. Semáforo LED

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| C × L × A | 56 × 21 × 11; furos Ø3 | https://www.berrybase.de/en/led-traffic-light-module-with-3x-8mm-led-red-yellow-green-5v | L |
| PCB | 56 × 13 | https://protosupplies.com/product/traffic-light-led-module/ | L |
| Outras lojas | 57 × 22 × 11 (EasyElec); 55 × 21 × 14 (Fluxworkshop) | https://easyelecmodule.com/product/led-traffic-light-module/ ; https://fluxworkshop.com/collections/modules-leds/products/3pcs-traffic-light-black-comp | L |
| Furos | Ø3, 15 entre centros (placa 53 × 18 nessa loja) | Core Electronics, https://core-electronics.com.au/traffic-light-module.html (só no resumo da busca; a página bloqueou a leitura) | L, não lido |
| Distância entre LEDs | não encontrado | | medir |

Veredito: 56 × 21 × 11 e Ø3 **confirmados**; espaço entre furos (15?) e entre LEDs ainda a medir.

### 7. SG90

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Tabela de loja | A 34,5; B 22,8; C 26,7; D 12,6; E 32,5; F 16 (sem legenda) | https://www.wiltronics.com.au/?p=9257 | L |
| Altura | "22,2 × 11,8 × 31", 31 inclui o braço (segundo resumo de busca) | https://www.brain.rcast.u-tokyo.ac.jp/aad/wp-content/uploads/2024/12/SG90_a.pdf | L |
| Braço simples | nada novo (seguem os dados kernelcad: chapa 2, cubo 5, furos até 17) | | |

Conta: se A = 34,5 for a altura com braço e F = 16 a orelha, o topo do braço fica ~18,5 acima da base da orelha. Com o TowerPro (eixo 30,3; orelha 15,6 a 17), dá ~13 a 15 até o topo do eixo, mais ~1 a 2 do braço. Veredito: **17 é apertado**; reservar 19.

### 8. Power bank ELG PB102BK

| Item | Valor | Fonte | Tipo |
|---|---|---|---|
| Medidas | não trazem: KaBuM (PB102WH, 301 g com embalagem), Pichau | https://www.kabum.com.br/produto/992904/ ; https://www.pichau.com.br/power-bank-elg-com-display-indicador-10200mah-tipo-c-usb-a-preto-pb102bk | L |
| Amazon | não abriu (erro 503) nesta passada | https://www.amazon.com.br/dp/B0DJ3LHDG4 | |

Veredito: 149 × 69 × 15 segue com uma fonte só (Amazon, primeira passada). Portas: nada novo.

### O que muda no CAD

- Etiqueta: trocar 60 × 18 × 15 por ~56 × 16 × 18,5 (cobre Dahua e Intelbras) e pôr a garra a ~7 da ponta. A altura sobe 3,5.
- Ímã: 2 × 15 × 5 está no limite. Deixar o ninho fundo para 3 ímãs ou baixar o PLA para 0,4 a 0,6, e testar com a etiqueta comprada.
- Servo: reservar 19 acima da base da orelha, não 17.
- Micro chave: corpo 12,8 × 5,8 × 6,5, furos Ø2 a 6,5; ~3 de curso até acionar.
- Ainda medir: haste do YL-99, receptor Qi, LEDs e furos do semáforo, altura da cabeça do pino, furo da garra.

## Revisão 3 (29/11/2026, fotos das lojas)

- **YL-99 (Curto Circuito):** a micro chave fica atravessada na ponta da placa, soldada pelas pernas na face dos componentes. A alavanca se move no sentido do comprimento da placa, para longe dos pinos. Estimativa: os 25 mm da loja são placa (~18,5 mm) + corpo da chave (6,5 mm). Com os componentes virados para quem olha e a alavanca para cima, a ponta solta fica à esquerda. A alavanca tem ~13 a 14 mm (estimativa pela foto). O desenho anterior, com a chave no sentido do comprimento da placa, estava errado.
- **Semáforo (MakerHero):** a placa é em T: uma cabeça com os 4 pinos e 2 furos, um pescoço estreito e a faixa dos LEDs. Falta medir.

## Revisão 4 (02/12/2026, fichas e fotos com escala)

Sem as peças na mão, cada medida veio de ficha, desenho ou foto com escala (o passo de 2,54 mm dos pinos como régua). Mesmos tipos de fonte: F, L, C, E. A v4 foi refeita para aceitar a faixa provável de cada peça.

### Resumo: medida usada, faixa aceita e como o projeto aguenta a variação

| Peça | Medida usada | Faixa aceita pelo projeto | Fonte | Como o projeto aguenta a variação |
|---|---|---|---|---|
| Expansor ESP32 30P | 65,1 × 50,5, com aba de 32 × 2,8 na ponta oposta aos conectores | 64,5–66 × 50–51 | E: 3 fotos ([Mamute](https://www.mamuteeletronica.com.br/placa-shield-expansao-de-modulo-esp32-wroom-32-wifi-e-bluetooth-30-pinos-e-usb-micro-tipo-c-22386), [Handsontec](https://web.archive.org/web/20231001120445/https://handsontec.com/dataspecs/module/ESP/ESP32%20Expansion%2030P.pdf)) | 2 ganchos fixos na frente e 2 presilhas de 1,6 mm atrás: sobra lábio de 0,4 a 1,5 de cada lado. O desenho de 68,6 × 53,4 que circula é do Arduino Uno |
| ESP32 DevKit V1 | 51,5 × 28,3; antena passa 1 a 4 mm da aba | — | C (2 footprints KiCad) | 4 mm livres depois da aba |
| Chave YL-99 | placa 18 × 14; microchave 13 × 7 × 5,8 atravessada na ponta; alavanca de 12,9 que anda **no plano da placa**; ativa em LOW (pull-up de 10 k) | placa 17,5–19; alavanca ±0,5 | L/E: [ProtoSupplies](https://protosupplies.com/product/collision-switch-module/), [Curto Circuito](https://curtocircuito.com.br/modulo-chave-fim-de-curso.html) | A lâmina deita a alavanca até a microchave e flexiona o que sobrar. Se não clicar, dobre a alavanca de leve na direção da lâmina |
| Semáforo LED 8 mm | placa em T de 56 × 21,2 (faixa de 35,7 × 13,3); LEDs a 11,5, o 1º a 6,2 da ponta; resistores na placa | LED de 9,4 a 12,4 de altura; passo ±0,5 | F [AZ-Delivery](https://cdn.shopify.com/s/files/1/1509/1638/files/LED_Ampel_Modul_Datenblatt_AZ-Delivery_Vertriebs_GmbH.pdf); E foto ProtoSupplies | Furo de Ø10 para LED de Ø8. O LED mais alto passa 1 mm para fora da parede |
| Power bank ELG PB102BK | 149 × 69 × 15; USB-A, USB-C e USB-A na face curta (centros a 15, 34,5 e 54); botão a 20–37 da face das portas | ±0,5 | F [manual ELG](https://elg.com.br/wp-content/uploads/2026/07/PB102BK_user_manual_V02.pdf); E render | Bolso de 150 × 70. Abertura do botão de 15 a 42, nas duas laterais |
| Receptor Qi Comtac 9353 | ~75 × 45 × 1,1; rabicho de 20 a 60 | 62–75 × 45 | L/C de receptores parecidos (sem medida da Comtac) | Bolso de 76 × 46 × 1,5. O caminho até o adaptador tem 43 mm; com rabicho de 20, use uma extensão micro-USB curta |
| Servo MG90S | sem mudança | — | F/C | — |
| Plugues USB retos (cabo comum) | capa USB-A de até 30 × 17 × 9; micro-USB de até 27 × 12 × 8 | — | não há norma pública da capa; envelope folgado | Zona de plugues de 46 mm e furo de 19,5 × 22 na prateleira |

### O que muda no CAD

- **Chave:** a placa deitada com o gancho apertando de cima não funcionaria, porque a alavanca só anda de lado. Agora o gancho desce numa lâmina de PLA impressa com o corpo e bate numa rampa que empurra a lâmina para o lado. Em seguida desliza num patamar reto, e a lâmina deita a alavanca. A posição da lâmina é a mesma com pano fino, grosso ou sem pano. Ela flexiona até 1,6%.
- **Semáforo:** passo dos LEDs de 12,5 para 11,5 e furos de 9,5 para 10. Placa apoiada pela faixa dos LEDs, com calhas e presilhas.
- **Expansor:** o suporte de 66,5 × 60 trocado por ganchos e presilhas para 50 a 51 de largura.
- **Cabos:** a v4 contava com plugues em L. Agora cabe cabo comum de plugue reto, de 20 a 30 cm, e a sobra fica enrolada embaixo da prateleira. Por isso a caixa cresceu de 174,5 para 206,5.
- **Sem parafusos:** a base estala no corpo por 4 presilhas, e o eixo da garra é de PLA (V4-7). O M3 × 40 continua servindo no mesmo furo.

### Detalhe da pesquisa

Medidas em mm. Tags: **F** fabricante/datasheet/desenho, **L** anúncio de loja, **C** comunidade, **E** estimativa minha a partir de foto (a referência de escala aparece em cada linha).

Como fiz as medidas **E** de foto: escala tirada do passo de 2,54 mm das barras de pinos (ou de uma medida F conhecida), conferida em duas direções. Erro esperado: ±0,5 a 1 mm.

---

### 1. Placa expansora ESP32 30 pinos (Mamute, "ESP32 ESP32S 30P Expansion board")

**Achado principal:** o desenho "68,6 × 53,4 / furos 52,52 / 50,81 / 48,39 / 27,96 / Ø3,4" tem os números do **Arduino Uno** (68,6 × 53,4 é o tamanho do Uno). Medindo as fotos da própria placa pelo passo de 2,54 dos pinos, ela dá **~65 × 50,5**, cerca de 95% do desenho em todas as cotas. Três fotos independentes concordam: o desenho da Handsontec, a vista de cima da Handsontec e a foto de cima da Mamute. O próprio texto da Handsontec diz "65 × 55". Um modelo de caixa no Cults3D diz que a placa tem "51 de largura".

Origem dos eixos abaixo: **X** a partir da borda curta dos conectores (X = 0), crescendo para a borda oposta. **Y** a partir da borda longa do lado do USB-C (Y = 0) até a borda do lado do P4.

| Dimensão | Valor(es) | Fonte | Tag |
|---|---|---|---|
| C × L | 68,6 × 53,4; 4 furos Ø3,4; furos 52,52 / 50,81 / 48,39 / 27,96 | desenho no datasheet Handsontec MDU1156 (pág. 2), https://web.archive.org/web/20231001120445/https://handsontec.com/dataspecs/module/ESP/ESP32%20Expansion%2030P.pdf ; mesmo desenho em https://makerselectronics.com/product/expansion-board-for-esp32-30p-usb-c/ | L (números do Uno, ver acima) |
| C × L | "Board dimension 65 × 55"; "Mounting dimension 60 × 50"; "M3 screw holes" | texto do mesmo datasheet Handsontec (pág. 1) | L |
| C × L × A | 69 × 54 × 16; 24 g; P4 6,5 a 16 V | https://www.mamuteeletronica.com.br/placa-shield-expansao-de-modulo-esp32-wroom-32-wifi-e-bluetooth-30-pinos-e-usb-micro-tipo-c-22386 | L |
| C × L × A | 72 × 55 × 10 ("ESP32-V1 Shield 30P"; talvez outra placa) | robu.in, só no resumo da busca: https://robu.in/?p=1794189 | L, não lido |
| Largura | "51 de largura" (caixa para expansora ESP32 30 pinos) | https://cults3d.com/en/3d-model/tool/box-for-esp32-30-pin-expansion-module (só no resumo da busca; a página bloqueou) | C, não lido |
| Tamanho do Uno, para comparar | 68,6 × 53,4 | https://en.wikipedia.org/wiki/Arduino_Uno | C |
| **Largura da PCB** | 50,2 / 50,4 / 50,8 | fotos: vista de cima Handsontec; foto do desenho Handsontec; foto de cima Mamute (escala: passo 2,54 e soquete de 15 vias) | E |
| **Comprimento da PCB** | com a aba: 64,6 / 65,6 / 65,1. Sem a aba (borda principal): 61,4 / 62,7 / 62,5 | mesmas 3 fotos | E |
| Aba na borda oposta aos conectores | aba de ~31 a 34 de largura, saliente 2,6 a 3,2, de Y ≈ 13,6 a 46,7; leva os 2 furos desse lado | fotos Mamute e Handsontec | E |
| Espessura da PCB | não encontrado (a foto lateral bate com 1,6) | foto lateral Mamute | E |
| Furos, diâmetro | Ø3,0 a 3,2 furado, anel de cobre ~3,6 (desenho diz 3,4) | fotos | E |
| Furo C (lado conectores, lado USB-C) | X 14,5, Y 2,3 (desenho Handsontec: X 14,0, a 2,5 da borda) | foto Mamute / foto Handsontec | E |
| Furo D (lado conectores, lado P4) | X 13,5, Y ≈ 48,9 (a ~2,1 da borda do P4) (Handsontec: X 14,9, a 1,7) | idem | E |
| Furo A (aba, lado USB-C) | X 62,7, Y 16,8 (Handsontec: X 63,7, Y 16,7) | idem | E |
| Furo B (aba, lado P4) | X 63,0, a ~7,8 da borda do P4 (Handsontec: 7,6) | idem | E |
| Distâncias entre furos | C–D 46,6; A–B 26,3; A–C 48,2; B–D 49,5 | foto Mamute | E |
| Borda dos conectores | P4, micro-USB e USB-C na mesma borda curta (X = 0) | fotos Mamute e Handsontec | L (foto) |
| Centro do USB-C | Y 12,5 a 14,4 | fotos Handsontec / Mamute | E |
| Centro do micro-USB | Y 32,5 a 33,0 | idem | E |
| Centro do P4 | Y 43,4 a 44,2 (a ~6,5 a 7 da borda do P4) | idem | E |
| Quanto cada conector passa da borda | P4 ~2 a 2,6; micro-USB ~1; USB-C ~0,5 a 1 | fotos | E |
| Corpo do P4 (DC-005) | 9 L × 11 A × 14 a 14,3 C | https://jlcpcb.com/partdetail/C16214 ; https://jlcpcb.com/partdetail/DC-005-2.0/C521451 ; https://jlcpcb.com/partdetail/DC-005-5A-2.0/C381116 | L (ficha do componente) |
| Largura do P4 medida na foto | 8,8 (confere com 9) | foto Mamute | E |
| USB-C (receptáculo 16 pinos comum) | 8,94 × 7,35; altura não confirmada (~3,2 é o usual) | https://hqonline.com/product-detail/usb-connectors-hro-type-c-31-m-12-2500242159 | L |
| Micro-USB | largura ~7,4 pela foto; altura não encontrada | foto Mamute | E |
| Soquetes fêmea do ESP32 | 2 fileiras de 15; distância entre fileiras 25,4 (medi 25,4 a 25,6); centradas na largura (Y ≈ 12,4 e 37,8) | 3 fotos | E |
| Posição dos soquetes no comprimento | corpo de X ≈ 22,8 a 61,2; pino do lado 3V3/VIN em X ≈ 24,1 a 25,2; pino EN/D23 em X ≈ 59,7 a 60,8 | fotos Mamute e Handsontec | E |
| Altura do soquete | não encontrado (barra fêmea comum: 8,5) | | E |
| Sentido do ESP32 | antena para a borda oposta aos conectores; USB do ESP32 para o lado do P4/USB. Deduzido da serigrafia: EN e D23 ficam na ponta da aba | serigrafia nas fotos + pinagem DevKit V1 | E |
| Onde o ESP32 fica | ponta do USB do DevKit em X ≈ 14 a 17; ponta da antena em X ≈ 66 a 68,6. **A antena passa 1 a 4 mm além da aba** (e 4 a 6 além da borda principal) | soma com o DevKit 51,5 (pino até a borda: 8,1/7,9 KiCad ou 10,3/6,7 fórum, já em medidas-reais.md) | E |
| Pinos S/V/G | 2 blocos de 3 × 13 pinos machos 2,54 retos para cima. S fica por fora, G junto do soquete. Fileiras a ~4,0 / 6,6 / 9,0 de cada borda longa. No comprimento, alinhados com as posições do soquete (dúvida de ±1 passo) | foto do desenho Handsontec | E |
| Outros pinos | bloco 2 × 4 I2C (D22, D21, VCC, GND) ao lado do P4; bloco 2 × 4 (5V, 3,3V, GND) e jumper 1 × 3 perto do USB-C | fotos | L (foto) |
| Altura da placa sozinha | 16 (Mamute). Conta: pontas de solda ~2,5 a 3 + PCB 1,6 + P4 11 ≈ 15,6 | Mamute; conta | L / E |
| Altura com o ESP32 encaixado | PCB do ESP32 a ~11 acima da face de cima da expansora (soquete 8,5 + plástico da barra do ESP32 2,5). Topo do módulo/USB a ~15,7 acima dessa face, ~17,3 acima da face de baixo, **~20 contando as pontas de solda** | conta com valores típicos | E |

**Recomendação para o CAD:** projetar para **65,1 × 50,5** (borda principal 62,3; aba de ~32 de largura, saliente ~2,8). Faixa plausível: 64,5 a 66 × 50 a 51; 68,6 × 53,4 só se o desenho do Uno estiver certo, e as fotos dizem que não. Bolso de 66 × 51,5. Furos de fixação em rasgo de ±1,5, pelas coordenadas acima. Folga de 4 mm na ponta da aba para a antena do ESP32. Saída do P4 de 3 mm além da borda. Altura útil de 21 acima do fundo da placa (com ESP32) e 3 de vão por baixo para as pontas de solda.

---

### 2. Chave fim de curso YL-99

| Dimensão | Valor(es) | Fonte | Tag |
|---|---|---|---|
| Módulo | 25 × 13,7 × 5,8; 3 g | https://curtocircuito.com.br/modulo-chave-fim-de-curso.html | L |
| PCB | 19 × 14; com a chave (sem a alavanca) 25 × 14 | https://protosupplies.com/product/collision-switch-module/ | L |
| PCB | 17,6 × 14,0 | foto de trás ProtoSupplies (escala: passo 2,54 dos pinos) | E |
| Comprimento total sem a alavanca | 24,9 | mesma foto | E |
| Furo | 1 furo M3 | ProtoSupplies | L |
| Furo | Ø3,2 a 3,4; centro a 2,6 a 3,5 da borda longa do lado do VCC; a 10,4 a 10,8 da ponta da chave (6,8 a 7,2 da ponta dos pinos) | fotos ProtoSupplies (trás e frente) | E |
| Microchave: corpo | 13,1 × 6,4 (padrão 12,8 × 5,8 × 6,5) | foto ProtoSupplies; ficha Würth 463092691402, já em medidas-reais.md | E / F (outra marca) |
| Microchave: orientação | atravessada na ponta da placa: o lado de 12,8 a 13 cruza a largura de 14; corpo de 6,4 a 7,3 para fora da ponta da PCB; pernas C, NO e NC soldadas na ponta | fotos ProtoSupplies | E |
| Furos da microchave | Ø~2,3, a 6,6 entre centros, com eixo perpendicular à placa | foto | E |
| Alavanca | metálica, articulada na ponta do "C"; comprimento ~12,9; a ponta passa ~1,3 além da lateral da chave (lado do VCC) | foto de trás ProtoSupplies | E |
| Alavanca solta | ponta a ~3,5 acima da face da chave; ângulo livre ~15° | idem | E |
| Comprimento total com a alavanca solta | ~28,4 (sem os pinos) | idem | E |
| Curso | "2,5 mm típico" | ProtoSupplies | L |
| Sentido do movimento | no plano da placa, ao longo do comprimento (empurra em direção aos pinos) | fotos | E |
| Altura | 5,8 (= espessura da chave). As pernas ficam no plano da face de cima, então a chave deve sair ~1 abaixo da face de baixo da PCB (não confirmado). Plástico da barra de pinos ~2,5 acima da PCB | Curto; foto; valor típico | L / E |
| Pinos | 3 pinos 2,54 **em 90°**, paralelos à placa, saindo pela ponta oposta à chave; centrados na largura; ~6,9 além da borda. Ordem: OUT (lado do C), GND, VCC (lado da ponta da alavanca) | fotos ProtoSupplies | L (foto) / E |
| Circuito | OUT preso em HIGH por um resistor de 10 k para o VCC; o C da chave vai ao GND (trilha visível atrás); ao apertar, C–NO leva OUT a GND e o LED acende. **Ativo em LOW** | ProtoSupplies; foto de trás | L / E |

**Recomendação para o CAD:** PCB de **18 × 14** (faixa 17,5 a 19), chave de 13 × 6,5 × 5,8 para fora da ponta, total de 25 sem a alavanca e ~28,5 com ela solta. Furo M3 a ~3 da borda do lado do VCC e a ~10,5 da ponta da chave. Vão de 7 para os pinos em 90° e 1,5 abaixo da placa para a chave. Pressionar a alavanca uns 2,5 a 3 mm.

---

### 3. Módulo semáforo LED 8 mm

| Dimensão | Valor(es) | Fonte | Tag |
|---|---|---|---|
| C × L × A | 56 × 21 × 11; furos Ø3; LED 8; 4 mA a 3,3 V, 9 mA a 5 V | https://cdn.shopify.com/s/files/1/1509/1638/files/LED_Ampel_Modul_Datenblatt_AZ-Delivery_Vertriebs_GmbH.pdf | F (distribuidor) |
| Faixa dos LEDs | 56 × 13 (PCB) | https://protosupplies.com/product/traffic-light-led-module/ | L |
| Outras lojas | 57 × 22 × 11; 55 × 21 × 14; furos 15 entre centros | já em medidas-reais.md (EasyElec, Fluxworkshop, Core Electronics) | L |
| Faixa dos LEDs | 35,7 × 13,3 | foto de cima ProtoSupplies (escala: total 56; conferida pela faixa 13 e pela cabeça 21) | E |
| Pescoço | ~11,7 de comprimento × ~5,7 de largura | idem | E |
| Cabeça do T | 8,6 (no comprimento) × 21,2 | idem | E |
| Distância entre centros dos LEDs | ~11,5 (11,3 a 11,7 pelos resistores; 11,4 a 12,2 pela cúpula) | idem | E |
| Posição dos LEDs | centros a ~6,2 / 17,7 / 29,2 da ponta livre da faixa; centrados na largura | idem | E |
| Furos | Ø3 (F); ~15,7 entre centros (E) ou 15 (L, Core, não lido); centros a ~50,5 da ponta livre, a 2,4 a 3,1 das bordas da cabeça, entre o pescoço e a barra de pinos | AZ; foto ProtoSupplies | F / E |
| Altura do LED acima da PCB | não encontrado. Pela altura total: 9,4 (11 − 1,6) a 12,4 (14 − 1,6) | AZ / Fluxworkshop | E |
| Resistores na placa | sim: R 330 Ω, Y 220 Ω, G 470 Ω (SMD, ao lado de cada LED); LEDs ativos em HIGH, GND comum | ProtoSupplies | L |
| Pinos | 4 pinos **em 90°**, no plano da placa, saindo pela ponta da cabeça; ordem GND, R, Y, G | fotos AZ e ProtoSupplies | F / L (foto) |

**Recomendação para o CAD:** furos dos LEDs Ø8,4 a **11,5 entre centros** (±0,5; abrir em rasgo curto se for travar os três), o primeiro a 6,2 da ponta. Furos de fixação Ø3 a **15,5 entre centros** (faixa 15 a 15,7). Reservar 12,5 de altura acima da PCB e 2 por baixo.

---

### 4. Power bank ELG PB102BK

| Dimensão | Valor(es) | Fonte | Tag |
|---|---|---|---|
| C × L × A | **69 × 15 × 149** ("CxLxA"); **226,5 g** | manual oficial ELG, https://elg.com.br/wp-content/uploads/2026/07/PB102BK_user_manual_V02.pdf | F |
| C × L × A | 14,9 × 6,9 × 1,5 cm | https://www.amazon.com.br/dp/B0DJ3LHDG4 | L |
| Face curta de cima | 3 portas. Vista de frente para essa face: USB-A 1, USB-C, USB-A 2. Vista com o visor para você: USB 2, USB-C, USB 1 | imagens ELG (Amazon) e manual | F (imagem) |
| Posição das portas na face de 69 | USB-A 1 com centro a ~15 de uma borda; USB-C centrado (~34,5); USB-A 2 a ~15 da outra borda; ~19,5 entre centros (USB-A para USB-C) | imagem ELG https://m.media-amazon.com/images/I/51jMNCcnWYL._AC_SL1000_.jpg (escala: largura 69) | E |
| Altura das portas na face de 15 | mais ou menos no meio da espessura (±1,5) | mesma imagem | E |
| Aberturas na foto | USB-A ~10,5 de largura; USB-C ~7,6 | mesma imagem | E |
| Micro-USB (só entrada) | na lateral longa à esquerda (visor para você, portas para cima), perto da ponta das portas, ~10 a 15 dela | detalhe na imagem ELG https://m.media-amazon.com/images/I/51QEC0o7FlL._AC_SL1001_.jpg ; desenho do manual | F (imagem) / E na distância |
| Botão do visor | lateral longa à direita; centro a ~20 a 37 da face das portas (desenho do manual: ~19% do comprimento ≈ 28) | renders ELG; manual | E |
| Visor | na frente, junto da ponta das portas | imagens ELG | F (imagem) |

**Recomendação para o CAD:** berço de **149,5 × 69,5 × 15,5** (faixa real 148,5 a 149,5 × 68,5 a 69,5 × 14,5 a 15,5). Janela única na face curta de ~50 × 9, centrada, cobre as 3 portas. Recorte de ~12 × 7 na lateral esquerda a 8 a 18 da ponta, para o micro-USB. Rasgo de 20 a 40 da ponta na lateral direita para o botão.

---

### 5. Receptor Qi Comtac 9353

| Dimensão | Valor(es) | Fonte | Tag |
|---|---|---|---|
| Folha, espessura, rabicho, plugue do Comtac | **não encontrado** (página da marca e KaBuM sem medidas) | https://comtacmg.com/produto/receptor-de-carregador-sem-fio/ ; https://www.kabum.com.br/produto/177521/ | |
| Genérico Exbom | 70 × 45; 4 g | https://www.kabum.com.br/produto/526384/ | L, outra marca |
| Genérico | ~62 × 45 × 1,1 | https://www.cnx-software.com/2014/10/27/add-wireless-charging-to-almost-any-smartphone-or-tablet/ | C, outra marca |
| Rabicho | versões de 20, 40 e 60 mm, plugue "forward" ou "reverse" | https://www.adafruit.com/products/2115 ; títulos das páginas da Core Electronics | L, outra marca |

**Recomendação para o CAD:** bolso de 76 × 46 × 1,5 (cobre 62 a 75 × 45). Rabicho de 20 a 60 (projetar para 40, com folga). Plugue micro-USB: não achei medida.

---

### 6. Servo MG90S, lacunas

| Dimensão | Valor(es) | Fonte | Tag |
|---|---|---|---|
| Altura e posição da saída do cabo | não encontrado nesta rodada | | |
| Braço simples (Ø do cubo, altura do cubo, espessura, comprimento) | não encontrado específico do MG90S. Do SG90: chapa 2, cubo Ø6 × 5, furos até 17 do centro | já em medidas-reais.md | C |
| Ø do eixo estriado | 4,7, 20 dentes | já em medidas-reais.md (servo_lib) | C |

**Recomendação para o CAD:** manter o que já está em medidas-reais.md e reservar 20 de raio de giro do braço.

---

### Pedidos extras

- **Portas do PB102BK na face curta:** ver item 4 (15 / 34,5 / 15 das bordas; ~19,5 entre centros). Tudo **E** sobre render oficial.
- **Tamanho do sobremolde de plugue USB-A reto e micro-USB reto:** **não encontrado**. Não consegui abrir a norma USB-IF nem achar desenho confiável, e não quis chutar número.
