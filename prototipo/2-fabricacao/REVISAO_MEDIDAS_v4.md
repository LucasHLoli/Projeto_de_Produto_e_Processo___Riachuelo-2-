# Revisão das medidas das peças compradas (02/12/2026)

Sem as peças na mão, as medidas vieram de fichas, desenhos e fotos com escala (o passo de 2,54 mm dos pinos serve de régua). Tipo de fonte: **F** fabricante, **L** loja, **C** comunidade, **E** estimativa por foto. O projeto foi refeito para aceitar a faixa provável de cada peça, e não só o valor nominal. A pesquisa anterior está em [`0-gestao/medidas-reais.md`](../0-gestao/medidas-reais.md).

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

## O que isso mudou no projeto

- **Chave:** a placa deitada com o gancho apertando de cima não funcionaria, porque a alavanca só anda de lado. Agora o gancho desce numa lâmina de PLA impressa com o corpo e bate numa rampa que empurra a lâmina para o lado. Em seguida desliza num patamar reto, e a lâmina deita a alavanca. A posição da lâmina é a mesma com pano fino, grosso ou sem pano. Ela flexiona até 1,6%.
- **Semáforo:** passo dos LEDs de 12,5 para 11,5 e furos de 9,5 para 10. Placa apoiada pela faixa dos LEDs, com calhas e presilhas.
- **Expansor:** o suporte de 66,5 × 60 trocado por ganchos e presilhas para 50 a 51 de largura.
- **Cabos:** a v4 contava com plugues em L. Agora cabe cabo comum de plugue reto, de 20 a 30 cm, e a sobra fica enrolada embaixo da prateleira. Por isso a caixa cresceu de 174,5 para 206,5.
- **Sem parafusos:** a base estala no corpo por 4 presilhas, e o eixo da garra é de PLA (V4-7). O M3 × 40 continua servindo no mesmo furo.
