# Verificação da v4

Gerado por `prototipo/4-ferramentas/verificar_v4.py`.

## 0. Dimensões

Caixa fechada: 206.5 x 76.0 x 58.4 mm; com a garra: 68.9 mm de altura (917 cm³).
Peças impressas: 7. Volume de PLA: 219 cm³.

## 1. Peças (na orientação de impressão)

OK    | V4-1_base: malha fechada, uma peça só
OK    | V4-1_base: 206.5 x 76.0 x 23.0 mm cabe na mesa 220 x 220
OK    | V4-1_base: 4 trechos voltados para baixo (30 mm²), 0 pontes de 2,6 a 12 mm, 0 acima de 12 mm
OK    | V4-2_corpo: malha fechada, uma peça só
OK    | V4-2_corpo: 210.5 x 76.0 x 51.9 mm cabe na mesa 220 x 220
OK    | V4-2_corpo: 26 trechos voltados para baixo (230 mm²), 0 pontes de 2,6 a 12 mm, 0 acima de 12 mm
OK    | V4-3_tampa: malha fechada, uma peça só
OK    | V4-3_tampa: 206.5 x 76.0 x 18.4 mm cabe na mesa 220 x 220
OK    | V4-3_tampa: 16 trechos voltados para baixo (149 mm²), 5 pontes de 2,6 a 12 mm, 0 acima de 12 mm
      vão   5.0 mm, área    7.4 mm², z 0.4 a 0.4, x 16-21, y 46-52
      vão   5.0 mm, área    7.4 mm², z 0.4 a 0.4, x 16-21, y 20-26
      vão   5.0 mm, área    7.4 mm², z 0.4 a 0.4, x 42-47, y 46-52
      vão   5.0 mm, área    7.4 mm², z 0.4 a 0.4, x 42-47, y 20-26
      vão   3.5 mm, área    8.8 mm², z 0.4 a 0.4, x 140-144, y 34-39
OK    | V4-4_garra: malha fechada, uma peça só
OK    | V4-4_garra: 82.5 x 28.4 x 30.3 mm cabe na mesa 220 x 220
OK    | V4-4_garra: 2 trechos voltados para baixo (96 mm²), 0 pontes de 2,6 a 12 mm, 0 acima de 12 mm
OK    | V4-5_lingueta: malha fechada, uma peça só
OK    | V4-5_lingueta: 27.0 x 6.2 x 6.2 mm cabe na mesa 220 x 220
OK    | V4-5_lingueta: 0 trechos voltados para baixo (0 mm²), 0 pontes de 2,6 a 12 mm, 0 acima de 12 mm
OK    | V4-6_braco: malha fechada, uma peça só
OK    | V4-6_braco: 10.0 x 14.0 x 13.4 mm cabe na mesa 220 x 220
OK    | V4-6_braco: 1 trechos voltados para baixo (67 mm²), 1 pontes de 2,6 a 12 mm, 0 acima de 12 mm
      vão   7.4 mm, área   67.0 mm², z 1.6 a 1.6, x 1-9, y 1-14
OK    | V4-7_eixo: malha fechada, uma peça só
OK    | V4-7_eixo: 42.5 x 6.0 x 4.3 mm cabe na mesa 220 x 220
OK    | V4-7_eixo: 3 trechos voltados para baixo (17 mm²), 0 pontes de 2,6 a 12 mm, 0 acima de 12 mm

## 2. Montagem travada: nenhuma peça entra em outra

INFO  | V4-2_corpo x V4-4_garra: 0.05 mm³ (gancho encostado no patamar da lâmina da chave (contato que aciona a chave))
INFO  | V4-2_corpo x V4-7_eixo: 6.25 mm³ (eixo de PLA (Ø3,1) apertado no furo de 2,9 da orelha de trás)
INFO  | V4-2_corpo x chave: 18.06 mm³ (pino do pedestal no furo M3 da chave e presilhas nas bordas)
INFO  | V4-2_corpo x servo: 3.65 mm³ (nervuras de pressão nas ranhuras das orelhas (0,1 mm por lado))
OK    | 16 itens, 120 pares conferidos

## 3. Mecanismo

OK    | servo de -25° a +25° (braço plástico alto e baixo): braço e lingueta não batem em nada (pior 0.000 mm³)
OK    | folga lingueta-trilho/tampa: 0.20 mm; lingueta-pino: 0.20 mm; braço-tampa: 0.49 mm; braço-chave: 3.00 mm
OK    | curso da lingueta 4.65 mm (entra 2,0 no entalhe e recua 2.65 além da face do gancho)
OK    | garra abre de 0 a 60° com a lingueta recuada sem bater (pior 0.000 mm³)
OK    | folga garra fechada x tampa: 0.60 mm; garra x orelhas do corpo: 0.30 mm
OK    | travada: a garra encosta na lingueta a 1.75° (gancho sobe 2.20 mm e para)
OK    | chave, sem pano (garra 1,5 abaixo): fundo do gancho em z 34.6, dentro do patamar da lâmina (34.1 a 38.6): a lâmina fica empurrada 5.5 mm
OK    | chave, nominal: fundo do gancho em z 36.1, dentro do patamar da lâmina (34.1 a 38.6): a lâmina fica empurrada 5.5 mm
OK    | chave, pano grosso (gancho 2 mm acima): fundo do gancho em z 38.1, dentro do patamar da lâmina (34.1 a 38.6): a lâmina fica empurrada 5.5 mm
OK    | chave: a lâmina anda 4.19 na altura da alavanca e a empurra 2.99 mm, até deitar na microchave (aciona com 2.0 a 3.0; com a peça real 0,5 a mais ou a menos a lâmina absorve flexionando)
OK    | lâmina: 0.8 de espessura, deformação 1.6% com 5.5 mm (limite 2%)
OK    | chave solta quando a garra abre 6.5° (o gancho sai da rampa da lâmina)
OK    | lâmina livre e empurrada não bate na tampa, na lingueta (travada e recuada) nem no servo (pior 0.000 mm³)
OK    | lâmina empurrada deita a alavanca (0,3) na microchave com +0.29 mm de aperto (até 0,35 a lâmina flexiona)

**Tudo certo.**
