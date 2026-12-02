# Ligações do protótipo (v4)

Tudo sem solda, com os jumpers fêmea-fêmea do pedido e o cabo do próprio servo.
O expansor tem, para cada GPIO, uma coluna de 3 pinos: **S** (sinal), **V** (tensão) e **G** (terra).

## Antes de ligar

1. **Jumper de tensão do expansor em 5 V.** É o V que alimenta o servo.
2. **O power bank liga na entrada do expansor (micro-USB)**, e não no ESP32. O expansor alimenta o ESP32 e o 5 V do servo.
3. **A fileira de cada pino:** confira na serigrafia do expansor qual é S, V e G. Em geral a ordem, de fora para dentro, é S, V, G. Com o USB do ESP32 virado para os conectores do expansor, os GPIO 13, 12, 27, 26, 25 e 33 ficam na fileira de trás.

## Tabela

| Peça | Fio da peça | Vai em | Observação |
|---|---|---|---|
| Servo MG90S | laranja | S do GPIO 13 | o conector do servo já encaixa nas 3 vias |
| Servo MG90S | vermelho | V do GPIO 13 | 5 V |
| Servo MG90S | marrom | G do GPIO 13 | |
| Chave fim de curso | OUT | S do GPIO 27 | |
| Chave fim de curso | GND | G do GPIO 27 | |
| Chave fim de curso | VCC | **não ligar** | O V está em 5 V, e o ESP32 queima com 5 V no pino. A chave liga o OUT ao GND quando apertada (ativa em LOW, pull-up de 10 k na placa). O firmware usa o pull-up interno. |
| Semáforo | R | S do GPIO 26 | |
| Semáforo | Y | S do GPIO 33 | |
| Semáforo | G | S do GPIO 25 | |
| Semáforo | GND | G do GPIO 25 | qualquer G serve; o G do 25 fica ao lado do S do 25 |
| Capacitor 1000 µF | + (perna longa) | V do GPIO 12 | Segura o pico de corrente do servo. A faixa branca é o −. A perna (~0,5 mm) fica frouxa no jumper fêmea: dobre a ponta em U antes de encaixar. |
| Capacitor 1000 µF | − (lado da faixa) | G do GPIO 12 | |
| Power bank | USB-A (a de trás) | micro-USB do expansor | Cabo comum de plugues retos, 20 a 30 cm. A rota tem ~13 cm com as capas; a sobra fica enrolada na frente da zona dos plugues. Cabo de 1 m não cabe. |
| Receptor Qi | micro-USB | USB-C do meio do power bank, pelo adaptador reto micro-USB fêmea → USB-C macho | Folha no rebaixo do fundo da base; o rabicho passa pela canaleta (precisa de ~43 mm; com rabicho de 20 mm, use extensão micro-USB curta). A USB-C do PB102BK aceita carga (5 V / 3 A). |

Os pinos são os mesmos do plano de software (`prototipo/3-software/plano-desenvolvimento.md`).

## Onde cada fio passa (maquete)

- **Semáforo:** fica em pé contra a parede da frente, com a cabeça (pinos) para o lado dos plugues; os LEDs aparecem pelos 3 furos da parede. Os 4 jumpers saem para a zona dos plugues, sobem e cruzam por cima do ESP32 até a fileira de trás.
- **Chave:** fica deitada no pedestal atrás do gancho, com a microchave virada para a lâmina. Quando a garra fecha, o gancho empurra a lâmina, que deita a alavanca na microchave. Os pinos ficam para trás; os 2 jumpers sobem pelo corredor junto da parede de trás.
- **Cabo do servo:** o servo fica deitado no berço; o cabo sai pela ponta do servo, sobe, corre junto da parede de trás e desce no GPIO 13. Sobram ~30 mm.
- **Capacitor:** fica deitado na prateleira, na frente da zona dos plugues. Prenda com uma gota de cola quente ou fita dupla face.
- **Alimentação:** cabo USB-A → micro-USB reto. Sai do power bank, sobe pelo furo da prateleira e entra no micro-USB do expansor; a sobra fica enrolada embaixo da prateleira.

Os fios estão modelados em `4-ferramentas/montagem_v4.py` e conferidos em `2-fabricacao/AUDITORIA_CABOS_v4.md` (comprimento, conectores, colisão com o braço, a lingueta e a tampa fechando). Todos os jumpers de 20 cm sobram; o cabo do servo é o mais justo (sobram ~30 mm).

## Primeiro teste

Grave `firmware/teste_bancada/teste_bancada.ino` (nesta pasta), abra o Monitor Serial a 115200 e siga a ordem:

1. Os LEDs piscam vermelho, amarelo e verde.
2. Ao apertar a chave, aparece "chave: apertada". Se aparecer ao contrário, troque `NIVEL_APERTADA`. Se não mudar nada, o módulo liga a chave ao VCC: ligue o VCC no 3,3 V do expansor (nunca no V, que está em 5 V).
3. **Versão A (v4):** fechar a garra trava sozinho (65°, LED vermelho). Digitar `l` libera (115°, LED verde).
4. **Versão B:** prender o braço dos ímãs com o servo em 90° (repouso, ímãs longe). Digitar `l` gira para 0° e leva os ímãs para baixo da etiqueta. Se forem para o lado errado, trocar `ANG_SOLTA` para 180.

**Atenção (versão A) para o Pedro:** depois de liberar, o servo deve **ficar** em 115° até a garra abrir e fechar de novo. Se ele voltar para 65° sozinho, ele trava a garra outra vez. Isso difere do passo 4 do plano de software, que manda voltar a 0°.
