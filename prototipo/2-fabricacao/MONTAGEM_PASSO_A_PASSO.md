# Montagem passo a passo (v4)

Os mesmos passos da animação `TagAndGo_v4_MONTAGEM_PASSO_A_PASSO` no Fusion (rode antes o `TagAndGo_v4_SIMULAR`; Shift+S > Run). Peças em PLA: base, corpo (com a lâmina), tampa, garra, eixo, 2 linguetas e 2 braços. Ligações completas em [`LIGACOES.md`](../1-produto/PT-500_controle_e_energia/LIGACOES.md).

1. **Peças.** 7 peças de PLA (lingueta e braço em dobro, 1 de reserva), ESP32 + expansor, servo MG90S, chave YL-99, semáforo, power bank, receptor Qi + adaptador reto, cabo USB-A -> micro-USB reto curto, capacitor e 8 jumpers F-F.
2. **1.1  Base: receptor Qi.** Deite a folha do receptor Qi no rebaixo do fundo da base (bobina para baixo). Passe o rabicho pela canaleta até a zona dos plugues e encaixe o adaptador reto micro-USB -> USB-C.
3. **1.2  Base: power bank.** Desça o power bank entre as nervuras, com as portas para a zona dos plugues. Encaixe o adaptador do Qi na USB-C do meio. O botão fica numa das aberturas laterais.
4. **2.1  Corpo.** Separe o corpo (com a lâmina da chave, impressa junto). Os passos 2 a 6 são feitos com o corpo fora da base, em cima da mesa.
5. **2.2  Expansor + ESP32.** Encaixe o ESP32 no expansor, com o USB do ESP32 para o lado dos conectores. Entre com a borda da frente (lado do USB-C) inclinada por baixo dos 2 ganchos e abaixe a de trás: as 2 presilhas de trás estalam. Confira o jumper do expansor em 5 V.
6. **3  Semáforo.** Ponha o módulo em pé contra a parede da frente, com a cabeça (pinos) para o lado dos plugues e os 3 LEDs nos furos. Apoie a borda de baixo nas calhas e empurre: as 2 presilhas estalam por cima.
7. **4  Chave YL-99.** Deite a placa no pedestal atrás da lâmina, microchave virada para a lâmina, furo da placa no pino. Empurre: as 2 presilhas estalam. Empurre a lâmina com o dedo: ela deita a alavanca e a chave clica.
8. **5.1  Servo: braço.** Corte o braço plástico de uma ponta a 7 mm do centro. Ligue o servo e mande para 90 graus. Encaixe o braço plástico com a ponta para cima, ponha o braço impresso V4-6 por cima (pino longe do servo) e prenda com o parafuso pequeno do servo.
9. **5.2  Servo no berço.** Desça o servo no berço com o eixo para a frente: as orelhas entram nas 2 ranhuras chanfradas e ficam presas pelas nervuras.
10. **6.0  Capacitor.** Deite o capacitor de 1000 uF na prateleira, na frente da zona dos plugues, e prenda com fita dupla face. Dobre a ponta de cada perna em U (fica firme no jumper).
11. **6  Jumper do servo.** Conector de 3 vias do servo no S-V-G do GPIO 13 (fileira de trás): laranja no S, vermelho no V, marrom no G. O cabo corre junto da parede de trás.
12. **6  Jumper 1: chave OUT.** Jumper F-F do pino OUT da chave ao S do GPIO 27. Sobe pelo corredor da parede de trás.
13. **6  Jumper 2: chave GND.** Jumper F-F do GND da chave ao G do GPIO 27. O VCC da chave fica livre.
14. **6  Jumper 3: semáforo R.** Do pino R do semáforo ao S do GPIO 26 (vermelho). Sai para a zona dos plugues, sobe e cruza por cima do ESP32.
15. **6  Jumper 4: semáforo Y.** Do pino Y ao S do GPIO 33 (amarelo).
16. **6  Jumper 5: semáforo G.** Do pino G ao S do GPIO 25 (verde).
17. **6  Jumper 6: semáforo GND.** Do GND do semáforo ao G do GPIO 25.
18. **6  Jumper 7: capacitor +.** Da perna longa (+) ao V do GPIO 12.
19. **6  Jumper 8: capacitor -.** Da perna do lado da faixa (-) ao G do GPIO 12. Confira: nenhum fio passa pelo braço do servo nem pela lâmina.
20. **7  Corpo na base.** Passe o plugue micro-USB do cabo pelo furo da prateleira e desça o corpo na base: as 4 presilhas da base estalam por cima da prateleira. Ligue o cabo no micro-USB do expansor. A sobra do cabo fica enrolada embaixo da prateleira, na frente da zona dos plugues.
21. **8  Teste de bancada.** Grave o teste_bancada, Monitor Serial a 115200: os LEDs piscam R, Y, G. Empurre a lâmina: "chave: apertada". Digite t (servo a 65°) e l (115°).
22. **8  ...liberado.** Deixe o servo em 115 graus (liberado) para pôr a tampa.
23. **9  Tampa.** Vire a tampa e deslize a lingueta no trilho (ponta para o furo do gancho) até o batente. Desça a tampa: o garfo da lingueta encaixa no pino do braço e as 4 presilhas estalam nas janelas. Cole o adesivo do QR entre os 4 cantos marcados.
24. **10.1  Garra.** Ponha a garra aberta entre as 2 orelhas da dobradiça.
25. **10.2  Eixo de PLA.** Empurre o eixo V4-7 pela orelha da frente e pela garra até entrar apertado na orelha de trás. A cabeça fica do lado da frente.
26. **11.1  Teste: fechar.** Feche a garra e segure: o gancho empurra a lâmina, que deita a alavanca (chave clica).
27. **11.2  Teste: trava.** Meio segundo depois o servo trava (65°): a lingueta entra no entalhe do gancho. LED vermelho.
28. **11.3  Teste: puxão.** Puxe a garra: o gancho sobe ~2 mm e para na lingueta. Não abre.
29. **11.4  Teste: liberar.** Volta a garra. Digite l: o servo vai a 115° e a lingueta recua. LED verde.
30. **11.5  Teste: abrir.** A garra abre livre. Pronto: etiqueta montada.
