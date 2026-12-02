# Auditoria de manufatura aditiva das peças em PLA

Gerado por `4-ferramentas/auditoria_manufatura_aditiva.py`. Confere cada peça na orientação do arquivo.
Bico 0,4 mm e camada 0,20 mm: parede mínima de 0.8 mm (2 linhas), boa a partir de 1.2 mm.
Pendurado é a área com mais de 45° sem nada embaixo; abaixo de ~30 mm² o fatiador resolve com ponte, sem suporte.
Peças repetidas (x5, x11...) são conferidas pela maior delas.

| Código | Peça | Arquivo | Corpos | Tamanho (mm) | Apoio (mm²) | Rampa > 45° (mm²) | Teto/ponte (mm²) | Parede mín. (mm) | Massa (g) | Ender | Bambu | Situação |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | base do servo e trilho | `A1_base_servo_e_trilho` | 1 | 55.4 × 53.5 × 47.9 | 1090 | 0 | 277 | 1.80 | 13.8 | sim | sim | ok* |
| C14 | pino de aba larga | `C14_pinos_aba_x6` | 6 | 47.4 × 30.4 × 8.8 | 141 | 0 | 0 | 2.00 | 3.5 | sim | sim | OK |
| C2 | batente do power bank | `C2_batentes_x5` | 5 | 19.4 × 66.0 × 2.5 | 183 | 0 | 0 | 2.50 | 2.8 | sim | sim | OK |
| C8 | cunha | `C8_cunhas_x20` | 20 | 120.0 × 39.2 × 5.4 | 96 | 0 | 0 | 3.21 | 12.9 | sim | sim | OK |
| C9 | pino cônico | `C9_pinos_x11` | 11 | 73.0 × 21.0 × 6.9 | 50 | 0 | 0 | 2.00 | 2.7 | sim | sim | OK |
| A4 | garra com dentes | `A4_garra_dentes` | 1 | 28.4 × 108.5 × 28.3 | 2721 | 150 | 45 | 2.69 | 37.8 | sim | sim | ok* |
| A5 | dobradiça | `A5_dobradica` | 1 | 37.0 × 30.3 × 14.0 | 447 | 44 | 3 | 0.80 | 5.3 | sim | sim | ATENÇÃO |
| A7 | eixo da garra | `A7_eixo_garra` | 1 | 42.7 × 6.0 × 4.3 | 80 | 22 | 0 | 2.00 | 0.4 | sim | sim | OK |
| C11 | trava do eixo | `C11_travas_eixo_x2` | 2 | 20.0 × 8.5 × 1.5 | 55 | 0 | 0 | 1.50 | 0.2 | sim | sim | OK |
| A2a | lingueta (corpo) | `A2a_lingueta_corpo` | 1 | 32.0 × 6.2 × 2.8 | 180 | 0 | 0 | 0.95 | 0.6 | sim | sim | ok* |
| A2b | lingueta (garfo) | `A2b_lingueta_garfo` | 1 | 7.2 × 17.5 × 3.0 | 97 | 0 | 0 | 0.85 | 0.3 | sim | sim | ok* |
| A2c | lingueta (haste) | `A2c_lingueta_haste` | 1 | 8.0 × 4.0 × 4.0 | 32 | 0 | 0 | 4.00 | 0.2 | sim | sim | OK |
| A3 | braço-biela | `A3_braco_biela` | 1 | 14.5 × 10.0 × 4.6 | 119 | 0 | 13 | 0.75 | 0.6 | sim | sim | ATENÇÃO |
| A3b | pino do braço | `A3b_pino_braco` | 1 | 7.2 × 3.0 × 2.8 | 12 | 3 | 0 | 2.55 | 0.1 | sim | sim | ok* |
| C1 | calço do servo | `C1_calcos_servo` | 12 | 13.7 × 92.4 × 4.0 | 54 | 0 | 0 | 0.93 | 1.6 | sim | sim | ok* |
| C10 | trilho do semáforo | `C10_suporte_semaforo` | 1 | 68.9 × 35.9 × 5.3 | 1477 | 0 | 158 | 1.35 | 4.9 | sim | sim | ok* |
| C13a | suporte da chave (baixo) | `C13a_suporte_chave_baixo` | 1 | 19.4 × 22.0 × 40.0 | 366 | 0 | 0 | 1.32 | 2.6 | sim | sim | OK |
| C13b | suporte da chave (médio) | `C13b_suporte_chave_medio` | 1 | 19.4 × 22.0 × 40.7 | 366 | 0 | 0 | 1.40 | 2.7 | sim | sim | OK |
| C13c | suporte da chave (alto) | `C13c_suporte_chave_alto` | 1 | 19.4 × 22.0 × 41.4 | 366 | 0 | 0 | 1.40 | 2.8 | sim | sim | OK |
| C7 | suporte do expansor | `C7_suporte_expansor` | 1 | 69.5 × 81.0 × 4.5 | 1226 | 0 | 0 | 1.20 | 3.7 | sim | sim | ok* |
| 01 | caixa (carcaça rev. 2) | `01_caixa_v2` | 1 | 230.0 × 92.0 × 71.5 | 20334 | 0 | 423 | 3.00 | 265.9 | não | sim | ok* |
| 02 | tampa (carcaça rev. 2) | `02_tampa_v2` | 1 | 230.0 × 92.0 × 9.0 | 19232 | 0 | 0 | 3.65 | 216.5 | não | sim | ok* |
| 03 | prateleira (carcaça rev. 2) | `03_prateleira_v2` | 1 | 223.4 × 85.4 × 3.0 | 17195 | 0 | 0 | 3.00 | 64.0 | não | sim | ok* |

## Observações por peça

- **A1_base_servo_e_trilho** (ok*): 277 mm² de teto plano: o fatiador faz ponte (sem suporte) se o vão for curto.
- **A4_garra_dentes** (ok*): 150 mm² em rampa > 45°, e já é a melhor orientação: suporte "tocando a mesa"; 45 mm² de teto plano: o fatiador faz ponte (sem suporte) se o vão for curto.
- **A5_dobradica** (ATENÇÃO): 44 mm² em rampa > 45°, e já é a melhor orientação: suporte "tocando a mesa"; parede fina: 0.80 mm (mínimo 0.8 com bico 0,4).
- **A2a_lingueta_corpo** (ok*): parede de 0.95 mm: imprime, mas é frágil.
- **A2b_lingueta_garfo** (ok*): parede de 0.85 mm: imprime, mas é frágil.
- **A3_braco_biela** (ATENÇÃO): parede fina: 0.75 mm (mínimo 0.8 com bico 0,4).
- **A3b_pino_braco** (ok*): apoio pequeno (12 mm²): usar brim.
- **C1_calcos_servo** (ok*): parede de 0.93 mm: imprime, mas é frágil.
- **C10_suporte_semaforo** (ok*): 158 mm² de teto plano: o fatiador faz ponte (sem suporte) se o vão for curto.
- **C7_suporte_expansor** (ok*): parede de 1.20 mm: imprime, mas é frágil.
- **01_caixa_v2** (ok*): 423 mm² de teto plano: o fatiador faz ponte (sem suporte) se o vão for curto; não cabe na Ender-3 Pro (só Bambu H2).
- **02_tampa_v2** (ok*): não cabe na Ender-3 Pro (só Bambu H2).
- **03_prateleira_v2** (ok*): não cabe na Ender-3 Pro (só Bambu H2).

## Montagem passo a passo: cada etapa entra por cima?

Cada submontagem desce de 90 mm até o lugar, contra o que já está montado. Tolerância 0,05 mm³.

| Passo | O que entra | Resultado |
|---|---|---|
| 1 | Receptor Qi e power bank, deitados no fundo | entra livre |
| 2 | Batentes C2 nos rasgos do fundo, encostando no power bank | entra livre |
| 3 | Prateleira já montada fora da caixa (A1 + servo + braço + lingueta, C7 + ESP32, C13 + chave, pinos) | entra livre |
| 4 | Tampa já montada (dobradiça + cunhas + garra + eixo + travas, trilho + semáforo), com o servo SOLTO (90°) | entra livre |
| (teste) | A mesma tampa com o servo TRAVADO (40°) | a garra bate na lingueta: fechar a tampa só com o servo em 90° |
| (teste) | Power bank depois dos batentes | entra livre |
| 5 | 4 parafusos M3 × 16 pela tampa, cabeça no rebaixo | rosca aberta no furo piloto de 2,7 mm |

**Peças que pedem atenção:** A5_dobradica, A3_braco_biela.
