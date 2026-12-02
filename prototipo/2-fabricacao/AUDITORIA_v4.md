# Auditoria completa da v4

Gerado por `4-ferramentas/auditoria_v4.py`. Medidas em mm. Tolerância de colisão: 0,05 mm³.

## 1. Peças impressas (como saem na mesa)

| Situação | Peça: tamanho, malha, parede mínima (1% mais fino), apoio na mesa |
|---|---|
| OK | V4-1_base: 206.5 × 76.0 × 23.0; malha fechada; parede 1.00 (3 de 1128 pontos abaixo de 0,8); apoio 15131 mm² |
| OK | V4-2_corpo: 210.5 × 76.0 × 51.9; malha fechada; parede 1.56 (2 de 1073 pontos abaixo de 0,8); apoio 14901 mm² |
| **ATENÇÃO** | V4-3_tampa: 206.5 × 76.0 × 18.4; malha fechada; parede 0.72 (21 de 1500 pontos abaixo de 0,8); apoio 13330 mm² |
| OK | V4-4_garra: 82.5 × 28.4 × 30.3; malha fechada; parede 2.28 (1 de 1500 pontos abaixo de 0,8); apoio 2082 mm² |
| OK | V4-5_lingueta: 27.0 × 6.2 × 6.2; malha fechada; parede 1.28 (0 de 1500 pontos abaixo de 0,8); apoio 141 mm² |
| **ATENÇÃO** | V4-6_braco: 10.0 × 14.0 × 13.4; malha fechada; parede 0.37 (30 de 1497 pontos abaixo de 0,8); apoio 36 mm² |
| OK | V4-7_eixo: 42.5 × 6.0 × 4.3; malha fechada; parede 2.00 (0 de 1500 pontos abaixo de 0,8); apoio 78 mm² |

## 2. Peças compradas: medida do modelo x medida de referência

| Situação | Item: modelo → referência |
|---|---|
| OK | Power bank ELG PB102BK / carcaça: modelo 149 × 69 × 15 → ref. 149 × 69 × 15 [F manual ELG]; bolso com 0,5 de folga |
| OK | ESP32 + expansor / ESP32 (placa): modelo 51.5 × 28.3 × 1.6 → ref. 51,5–51,8 × 28,2–28,3 × 1,6 [C, 2 footprints] |
| OK | ESP32 + expansor / placa expansora: modelo 65.1 × 50.5 × 1.6 → ref. ~65 × 50,5 com a aba [E, 3 fotos pelo passo dos pinos]; o desenho de 68,6 × 53,4 é do Arduino Uno. Suporte aceita 50–51 de largura |
| OK | Servo MG90S / orelhas: modelo 32.5 × 12.4 × 2.5 → ref. orelhas 32,1–32,5, esp. 2,5, larg. 12–12,4 [F/C] |
| OK | Chave fim de curso YL-99 / placa: modelo 18 × 14 × 1.6 → ref. placa 17,6–19 × 14 [L/E ProtoSupplies] |
| OK | Chave fim de curso YL-99 / microchave: modelo 13 × 7 × 5.8 → ref. microchave 13 × 6,5–7,3 × 5,8, atravessada na ponta; alavanca anda no plano da placa [E foto] |
| OK | Semáforo LED / placa: modelo 56 × 21.2 × 1.6 → ref. placa em T 56 × 21,2; faixa 35,7 × 13,3; LEDs a 11,5 [F AZ / E foto] |
| OK | Receptor Qi + adaptador / folha e bobina: modelo 75 × 45 × 1.1 → ref. 62–75 × 45 × ~1,1 de receptores parecidos [L/C]; Comtac sem medida (bolso 76 × 46 × 1,5) (estimativa) |
| OK | Capacitor 1000 µF 16 V / corpo 1000 µF: modelo 20 × 10 × 10 → ref. Ø10 × 16 ou Ø10 × 20 [F catálogo]; modelado o maior |

Medidas que vêm de foto ou de peça parecida, e como o projeto aguenta a variação:

- **Expansor:** 64,5–66 × 50–51. Ganchos fixos na frente e presilhas de 1,6 mm de lábio atrás: sobra lábio de 0,4 a 1,5 em cada lado.
- **Chave YL-99:** posição da alavanca ±0,5. A lâmina deita a alavanca na microchave e absorve a diferença flexionando; se não clicar, dobre a alavanca de leve na direção da lâmina.
- **Semáforo:** LEDs de 9,4 a 12,4 de altura e passo de 11,5 ±0,5. Furos de Ø10 para LED de Ø8; o LED alto passa 1 mm para fora.
- **Receptor Qi:** bolso de 76 × 46 × 1,5 cobre 62–75 × 45 × 1,1. Rabicho precisa de ~43 mm (com 20 mm, use extensão).
- **Power bank:** bolso de 150 × 70 (0,5 de folga); abertura do botão de 15 a 42 da face das portas, nas duas laterais.
- **Plugues USB retos:** sem norma; zona de 46 mm para capa de até 30 mm mais a curva do fio.

## 3. Graus de liberdade (como na peça real e no Fusion)

| Peça | Movimento | Faixa | Quem limita na peça real | No Fusion |
|---|---|---|---|---|
| V4-6 braço + braço plástico | gira no eixo do servo (y) | -25° a +25° | o próprio servo (firmware) | junta Servo, com cadeado (servo ligado segura) |
| V4-5 lingueta | desliza em x no trilho da tampa | 0 a 4.65 | pino do braço no garfo + batente do trilho | junta Lingueta, ligada ao servo por Motion Link |
| V4-4 garra | gira no eixo de PLA V4-7 (y) | 0° a 60° | lingueta no entalhe (travada); tampa (fechada) | junta Garra 0–60° + contato com a lingueta |
| lâmina da chave (parte do corpo) | flexiona em y | 0 a 5.5 | rampa e patamar do came, empurrados pelo gancho | junta Lâmina, movida pelo script |
| alavanca da chave | gira no plano da placa (eixo z) | ~3 mm de curso | lâmina | junta Alavanca, movida pelo script |
| base, corpo, tampa, comprados, fios | nenhum | — | presilhas (base, tampa, expansor, chave, semáforo), nervuras | grupo rígido, base fixa |

## 4. Colisão no curso inteiro (inclui fios, conectores e parafusos)

| Situação | Teste |
|---|---|
| OK | servo de -25° a +25° (passo 2,5°): braço e lingueta contra 64 itens parados, incluindo fios |
| OK | garra de 0° a 60° (passo 2°) contra tudo que é parado, com a lingueta recuada |
| OK | garra fechada empurra a lâmina, que deita a alavanca da chave; abrindo 6.5° o gancho sai da lâmina e a chave solta |
| OK | travada: a garra bate na lingueta a 1.75° (gancho sobe ~2 mm e para) |

## 5. Folgas mínimas na posição travada

| Situação | Par: folga |
|---|---|
| OK | garra × tampa: 0.63 mm (mínimo recomendado 0.4) |
| OK | lingueta × tampa (trilho): 0.21 mm (mínimo recomendado 0.15) |
| OK | braço × tampa: 0.51 mm (mínimo recomendado 0.4) |
| OK | braço × chave: 18.98 mm (mínimo recomendado 0.4) |
| OK | ESP32 × tampa: 6.35 mm (mínimo recomendado 0.5) |

## 6. Encaixes por presilha e parafusos

Deformação ao estalar: ε = 1,5 · desvio · espessura / comprimento livre². Presilha impressa em pé flexiona atravessando as camadas, então o limite usado é 2,5% (o PLA maciço aguenta ~4%).

| Situação | Item |
|---|---|
| OK | presilhas do expansor soltas do assento (material no vão: 0.00 mm³) |
| OK | presilha expansor, atrás (2): braço 0.9, livre 9.8, desvio 1.60 → 2.3% |
| OK | presilha base no corpo (4): braço 1.2, livre 18.0, desvio 1.00 → 0.6% |
| OK | presilha chave (2): braço 1.2, livre 15.1, desvio 0.35 → 0.3% |
| OK | presilha semáforo (2): braço 1.6, livre 21.8, desvio 0.55 → 0.3% |
| OK | presilha tampa (4), contato no fim do lábio: braço 1.0, livre 5.8, desvio 0.50 → 2.2% |
| OK | presilha lâmina da chave: braço 0.8, livre 20.2, desvio 5.50 → 1.6% |
| OK | eixo da garra de PLA (Ø3.1): no puxão de ~300 N o eixo leva no máximo 150 N em 2 cortes → 9.9 MPa (PLA impresso deitado aguenta ~25 MPa). Entra apertado na orelha de trás (furo 2,9) e gira folgado na garra (3,5) |
| OK | sem parafusos na carcaça: base presa por 4 presilhas que estalam por cima da prateleira; só sobra o parafuso que vem com o servo (braço) |

Pontos finos que sobram, conferidos um a um:

- **V4-6 braço:** só nas 2 pontinhas do canal do braço plástico, na ponta do braço (o braço plástico cortado a 7 mm passa da ponta). Não segura nada: o braço é preso pelo parafuso no cubo. Fechar o canal na ponta faria o braço bater na tampa.
- **V4-3 tampa:** lábios das presilhas (0,5 mm, feitos para flexionar) e as bordas chanfradas do trilho da lingueta.
- **V4-7 eixo:** Ø3,1 maciço (3 paredes de 0,4 já enchem).

O power bank apoia no fundo da base (contato de apoio, 0 mm, é o esperado); nas laterais as nervuras deixam 0,3 mm.

**Resultado: há pontos de atenção (ver acima).**
