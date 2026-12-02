# Conferência da v4 (revisão de 02/12/2026)

Todas as verificações de `4-ferramentas/` passaram depois das mudanças abaixo:
- `verificar_v4.py`: 16 itens, 120 pares e mecanismo, com "Tudo certo".
- `auditoria_v4.py`: só os 2 avisos de parede fina já explicados.
- `auditoria_cabos_v4.py`: só falta o LIGACOES dizer "reto", e isso já foi corrigido.
- `montagem_v4.py`: nenhuma interferência inesperada.
- `fusion_v4.py`: movimento e caminhos de montagem OK.

As medidas dos comprados e as fontes estão em [`0-gestao/medidas-reais.md`, revisão 4](../0-gestao/medidas-reais.md#revisão-4-02122026-fichas-e-fotos-com-escala).

## 1. O que mudou

| O quê | Antes | Agora | Por quê |
|---|---|---|---|
| Chave YL-99 | deitada, gancho apertando de cima | lâmina de PLA no corpo: o gancho empurra a lâmina de lado e ela deita a alavanca | a alavanca da YL-99 só anda no plano da placa |
| Expansor | suporte para 66,5 × 60 | 2 ganchos + 2 presilhas para 50 a 51 de largura | a placa real tem ~65 × 50,5 (o desenho de 68,6 × 53,4 era do Uno) |
| Semáforo | LEDs a 12,5, furos de 9,5 | LEDs a 11,5, furos de 10, placa em T apoiada pela faixa | passo real 11,5 |
| Cabos | plugues em L, zona de 14 mm | cabo comum de plugue reto, zona de 46 mm, sobra enrolada | cabo comum não cabia; caixa foi de 174,5 para 206,5 |
| Base no corpo | 4 parafusos M3 × 10 | 4 presilhas da base que estalam na prateleira | menos peça comprada |
| Eixo da garra | M3 × 40 | eixo de PLA V4-7 (o M3 × 40 também serve) | menos peça comprada; aguenta ~2,5× o puxão forte |
| Power bank | folga 0,3, botão a 11–25 | folga 0,5, botão a 15–42 nas 2 laterais | manual ELG e foto oficial |
| Receptor Qi | bolso 75,5 × 45,5 × 1 | 76 × 46 × 1,5, perto da ponta dos plugues | cobre receptores de 62–75 × 45 |
| Presilhas da tampa e do expansor | 3–4% e 20% de deformação | 2,2% e 2,3% | o PLA impresso trinca acima de ~2,5% |

## 2. Impressão

Estão todas em [`stl_bambu/`](stl_bambu/) (Bambu, com o zip e a mesa única) e [`mesas/`](mesas/) (Ender, com o Cura). Nenhuma peça precisa de suporte, todas saem como uma peça só e com a malha fechada.

## 3. Montagem e uso na prática

- O tecido entra por trás e fica do lado da dobradiça da linha marcada na tampa. Se cobrir o furo do gancho, o gancho não desce e a etiqueta não trava (LED não fica vermelho).
- Com tecido de até ~1,5 mm, a garra fecha. A chave aciona igual sem pano, com pano fino ou grosso, porque o gancho fica no patamar reto da lâmina de -1,5 a +2 mm.
- Feche a garra e segure meio segundo: o firmware espera a chave ficar apertada antes de travar.
- Para abrir a tampa: garra aberta, servo liberado, chave de fenda nas 4 janelas.
- Para soltar o corpo da base: tampa fora, empurre o topo das 4 presilhas da base para a parede.
- Firmware: grave e teste com a tampa aberta. Com a caixa fechada não se alcança o USB do ESP32; se puder, use atualização pelo Wi-Fi.

## 4. Eletrônica

- Pinos iguais no modelo, em `LIGACOES.md`, no firmware de bancada e no plano de software: servo 13, chave 27, LEDs 26, 33 e 25.
- YL-99 confirmada ativa em LOW (pull-up de 10 k na placa): VCC desligado, OUT no S e GND no G.
- Semáforo com resistores na placa (330, 220 e 470 Ω): liga direto no GPIO.
- Perna do capacitor frouxa no jumper: dobre a ponta em U.
- Power bank aceita carga pela USB-C: o Qi entra lá pelo adaptador reto.

## 5. Mecânica

- Puxão com a etiqueta travada: o gancho sobe 1,75° (~2 mm) e para na lingueta. A ponta da lingueta é a parte mais fraca e aguenta ~400 N (conta).
- O eixo de PLA leva ~10 MPa no pior puxão (o PLA aguenta ~25).
- A lâmina flexiona 1,6% e solta a chave quando a garra abre 6,5°.

## 6. Cabos

- Jumpers de 20 cm: todos sobram.
- Cabo do servo: sobram ~30 mm.
- Cabo USB reto: precisa de ~13 cm com as capas. Use um de 20 a 30 cm e enrole a sobra embaixo da prateleira.
- Rabicho do Qi: precisa de ~43 mm. Com 20 mm, use uma extensão micro-USB curta.
- A tampa fechando não prensa nenhum fio.

## 7. Simulação no Fusion

Rode `TagAndGo_v4_SIMULAR` e depois `TagAndGo_v4_CICLO_COMPLETO` (~52 s). A carcaça fica transparente. O ciclo mostra a etiqueta ligada, o cadastro, a roupa presa, a trava, a tentativa de furto, o QR, o pagamento, a liberação, a garra abrindo e a roupa saindo. Lâmina e alavanca da chave acompanham a garra.
