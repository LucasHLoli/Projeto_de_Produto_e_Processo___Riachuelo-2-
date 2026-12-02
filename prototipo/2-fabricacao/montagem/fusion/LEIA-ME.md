# v4 no Fusion 360 com movimento

O `TagAndGo_v4_montagem.step` da pasta de cima é a montagem para medir e conferir interferência. Esta pasta traz a mesma montagem **com as peças se mexendo como na realidade**.

## Como abrir

1. No Fusion, aperte **Shift+S**, escolha **TagAndGo_v4_SIMULAR** e clique em **Run**. Os scripts já ficam instalados neste computador pelo `4-ferramentas/fusion_v4.py`. Em outro computador, clique no **+** e escolha a pasta `TagAndGo_v4_SIMULAR`.
2. Ele monta as 28 peças nos grupos do STEP (impressas, comprados, fiação, fixadores) e cria:
   - Servo (giro): 0 = -25 graus (TRAVADO) ... 50 = +25 graus (LIBERADO)
   - Lingueta: 0 = dentro do entalhe ... 4.65 mm = recuada
   - Garra: 0 = fechada ... 60 graus = aberta (so para cima)
   - Alavanca da chave: 0 = deitada pela lamina (chave apertada) ... 12 graus = solta
   - Lamina da chave: 0 = livre ... 15 graus = empurrada pelo gancho (garra fechada)
   - Corpo: 0 = preso na base pelas 4 presilhas ... 80 mm = fora
   - Tampa: 0 = presilhas travadas ... 45 mm = fora (abra a garra antes)
   - Power bank: 0 = entre as nervuras ... 40 mm = fora
   - ESP32 + expansor: 0 = nos ganchos e presilhas ... 25 mm = fora (na real sai inclinado para tras)
   - Semaforo: 0 = presilhas travadas ... 25 mm = fora
   - Chave: 0 = no pedestal ... 15 mm = fora
   - Servo: 0 = orelhas no berco ... 30 mm = fora (leva o braco junto)
   - Motion Link: girar o servo leva a lingueta junto (o pino do braço empurra o garfo);
   - contato real entre garra e lingueta: com o servo travado, ao arrastar a garra ela para na lingueta.
3. **Mexer:** clique com o botão direito na junta (pasta *Joints*, dentro de cada grupo) e escolha **Drive Joints**, ou arraste a peça.
   - Juntas com **cadeado** (servo e todas as travas: corpo, tampa, power bank, ESP32, semáforo, chave e servo no berço) começam **fechadas**, como na peça montada. Para mexer: botão direito > **Unlock**, mexa, e **Lock** de novo.
   - Com tudo fechado e o servo travado, ao arrastar a garra ela para na lingueta (contato real).
   - Para desmontar na mão: destrave e puxe na ordem contrária da montagem (garra aberta, servo liberado, tampa, corpo, peças do corpo, power bank).
   - **Girar o servo sem mexer em cadeado:** Shift+S > **TagAndGo_v4_LIBERAR** (servo vai para +25°, lingueta recua) ou **TagAndGo_v4_TRAVAR** (volta para -25°). É o mesmo que o comando `l` / `t` do firmware.
4. **Uso completo (~50 s):** Shift+S > **TagAndGo_v4_CICLO_COMPLETO** > Run. Com textos na tela, LEDs acesos, tecido, QR da tampa e celular do cliente: etiqueta ligada, cadastro da peça no painel, vendedor fecha a garra na roupa, chave apertada e servo trava (vermelho), alguém tenta puxar a garra (ela para na lingueta), cliente lê o QR e paga (amarelo), servo libera (verde), cliente abre a garra e leva a roupa (verde piscando). Os estados e LEDs seguem o plano de software (`3-software/plano-desenvolvimento.md`). Tecido, celular, QR e luzes são só desenho e somem no fim.
   - Versão curta, só o mecanismo: **TagAndGo_v4_ANIMAR**.
5. **Montagem passo a passo (peça a peça e jumper a jumper, ~2 min):** Shift+S > **TagAndGo_v4_MONTAGEM_PASSO_A_PASSO** > Run. Começa só com a base e monta tudo com a instrução de cada etapa na tela. O mesmo roteiro em texto está em `2-fabricacao/MONTAGEM_PASSO_A_PASSO.md`. Versão rápida, sem fios: **TagAndGo_v4_MONTAR**.

O contato só segura quando a peça anda aos poucos (arrastando). Um salto grande digitado de uma vez atravessa, porque o Fusion teleporta a peça.

## Conferência do movimento (mesma geometria, fora do Fusion)

- OK    | servo de -25° a +25°: braço e lingueta contra todas as peças paradas
- OK    | garra de 0° a 60° com a lingueta recuada
- OK    | travada: a garra bate na lingueta a 2° e não abre
- OK    | alavanca da chave solta (12°, no plano da placa) não bate em nada; a lâmina livre fica a 1.2 mm dela
- OK    | Power bank sai da base para cima (depois de tirar o adaptador do Qi da USB-C): livre em 40 mm
- OK    | Semaforo sai das presilhas para cima: só os lábios das presilhas / nervuras encostam (até 1.7 mm de aperto, eles flexionam) nos primeiros 22.2 mm, depois sai livre
- OK    | Chave sai das presilhas para cima: só os lábios das presilhas / nervuras encostam (até 1.7 mm de aperto, eles flexionam) nos primeiros 2.5 mm, depois sai livre
- OK    | Servo sai do berco para cima (com o braco): só os lábios das presilhas / nervuras encostam (até 1.7 mm de aperto, eles flexionam) nos primeiros 11.0 mm, depois sai livre
- OK    | Corpo sai da base (soltando as 4 presilhas da base): só os lábios das presilhas / nervuras encostam (até 1.7 mm de aperto, eles flexionam) nos primeiros 4.2 mm, depois sai livre
- OK    | ESP32 + expansor sai como na mão: solta as presilhas de trás, levanta a borda de trás girando na da frente (12°), puxa 2,5 mm para trás (sai de baixo dos ganchos) e sobe livre; jumpers desligados antes
- OK    | Tampa (com a lingueta, servo liberado) sai para cima: só os lábios das 4 presilhas encostam nos primeiros 8.2 mm (eles flexionam), depois sai livre; a garra fica por cima da tampa: abra a garra (ou tire o eixo de PLA) antes
- OK    | Com a garra fechada e o servo TRAVADO a tampa não sai: a lingueta está no entalhe do gancho (bate 7266 mm³)

**Tudo certo.**

Gerado por `4-ferramentas/fusion_v4.py` a partir de `montagem_v4.conjunto()`.
