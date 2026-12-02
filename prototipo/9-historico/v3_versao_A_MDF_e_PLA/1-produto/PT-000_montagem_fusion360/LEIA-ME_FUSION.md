# PT-000 · Montagem completa para o Fusion 360

Protótipo Tag&Go versão A com a carcaça P revisão 2 (PLA, peça única, Bambu). São 33 peças no formato real, já na posição montada, em milímetros. Os códigos PT seguem [`ESTRUTURA_DO_PRODUTO.md`](../../ESTRUTURA_DO_PRODUTO.md).

Estado exportado: **travado**, com o servo em 40°, a lingueta avançada, a garra fechada e a alavanca da chave apertada.

## Como abrir

**Jeito 1, recomendado: script que monta e cria as juntas**

1. No Fusion 360, vá em UTILITIES > ADD-INS > Scripts and Add-Ins.
2. Na aba Scripts, clique em **+** e escolha a pasta `TagAndGo_SIMULAR`.
3. Selecione o script e clique em **Run**. Ele cria:
   - um componente por sistema (PT-100 a PT-500) e, dentro de cada um, uma peça com o código PT e a cor;
   - a caixa fixa (ground) e as peças paradas juntas num Rigid Group;
   - estas juntas, com limites:
     - Servo: 0 = 40 graus (TRAVADO) ... 50 = 90 graus (SOLTO)
     - Lingueta: 0 = travada ... 4.60 mm = recuada
     - Garra: 0 = fechada ... 60 graus = aberta
     - Alavanca: 0 = apertada pela garra ... 13.6 graus = solta
4. Clique com o botão direito numa junta > **Drive Joints** ou **Animate Joint**.

**Ciclo inteiro animado:** com a montagem aberta, rode o script **TagAndGo_ANIMAR** (Shift+S > TagAndGo_ANIMAR > Run). Ele passa por: travado, tentativa de abrir à força, pagamento, servo solta (mostrando por dentro), garra abre, garra fecha e trava de novo, 2 vezes. Para parar, clique em Cancel na janela de progresso.

O braço plástico, o braço-biela A3 e o pino A3b vêm como **uma peça só (colados)**, centrada no eixo do servo. O script liga a lingueta ao servo com um **Motion Link**: ao girar o servo de 0 a 50°, a lingueta anda de 0 a 4.60 mm sozinha. O script também confere o sentido de cada junta e refaz invertida a que o Fusion criar ao contrário. A peça real segue um scotch yoke (deslocamento = 6.0 mm × (cos 40° − cos ângulo)); o Motion Link é linear e se afasta disso no máximo 0,25 mm no meio do curso. O `TagAndGo_ANIMAR` usa o Motion Link.

**Jeito 2: arquivo único.** Insert > Insert Mesh > `TagAndGo_PT-000_montagem.3mf`. Vêm todas as peças com cor, mas sem juntas.

**Jeito 3: peça por peça.** Insert > Insert Mesh > qualquer STL da pasta `stl`. Todas estão no mesmo sistema de coordenadas, então caem no lugar certo.

## Eixos (mm, sistema da caixa: interior de 0 a 224 em X e de 0 a 86 em Y, piso interno em Z = 0)

| Junta | Ponto | Eixo |
|---|---|---|
| Servo | (93.0, 34.0, 55.0) | +Z |
| Garra | (11.0, 20.0, 83.0) | −Y (abrir é positivo) |
| Alavanca da chave | (109.0, 6.5, 58.9) | X |
| Lingueta | desliza em +Y | |

## Verificação

As mesmas checagens da maquete local, refeitas com a carcaça P revisão 2. O resultado está em [`VERIFICACAO_MOVIMENTO.md`](VERIFICACAO_MOVIMENTO.md): **tudo OK**.

## Peças

| Código | Peça | Sistema | Arquivo |
|---|---|---|---|
| PT-111 | Caixa PLA rev2 (PT-111+112) | PT-100 Estrutura e fechamento | `stl/01_PT-111_Caixa_PLA_rev2_PT_111_112.stl` |
| PT-113 | Prateleira PLA rev2 | PT-100 Estrutura e fechamento | `stl/02_PT-113_Prateleira_PLA_rev2.stl` |
| PT-114 | Tampa PLA rev2 | PT-100 Estrutura e fechamento | `stl/03_PT-114_Tampa_PLA_rev2.stl` |
| PT-115 | Parafusos M3x16 da tampa (4) | PT-100 Estrutura e fechamento | `stl/04_PT-115_Parafusos_M3x16_da_tampa_4.stl` |
| PT-131 | Base do servo e trilho A1 | PT-100 Estrutura e fechamento | `stl/05_PT-131_Base_do_servo_e_trilho_A1.stl` |
| PT-132 | Batentes do power bank C2 (5) | PT-100 Estrutura e fechamento | `stl/06_PT-132_Batentes_do_power_bank_C2_5.stl` |
| PT-133 | Pinos C9 da base do servo (4) | PT-100 Estrutura e fechamento | `stl/07_PT-133_Pinos_C9_da_base_do_servo_4.stl` |
| PT-133 | Pinos C9 do suporte da chave (2) | PT-100 Estrutura e fechamento | `stl/08_PT-133_Pinos_C9_do_suporte_da_chave_2.stl` |
| PT-133 | Pinos C9 e C14 do semaforo (3) | PT-100 Estrutura e fechamento | `stl/09_PT-133_Pinos_C9_e_C14_do_semaforo_3.stl` |
| PT-134 | Pinos C14 do suporte do expansor (3) | PT-100 Estrutura e fechamento | `stl/10_PT-134_Pinos_C14_do_suporte_do_expansor_3.stl` |
| PT-135 | Cunhas da dobradica C8 (2) | PT-100 Estrutura e fechamento | `stl/11_PT-135_Cunhas_da_dobradica_C8_2.stl` |
| PT-211 | Garra com dentes A4 | PT-200 Retencao | `stl/12_PT-211_Garra_com_dentes_A4.stl` |
| PT-212 | Dobradica A5 | PT-200 Retencao | `stl/13_PT-212_Dobradica_A5.stl` |
| PT-213 | Eixo da garra A7 | PT-200 Retencao | `stl/14_PT-213_Eixo_da_garra_A7.stl` |
| PT-214 | Travas do eixo C11 | PT-200 Retencao | `stl/15_PT-214_Travas_do_eixo_C11.stl` |
| PT-220 | Lingueta A2 (colada) | PT-200 Retencao | `stl/16_PT-220_Lingueta_A2_colada.stl` |
| PT-311 | Servo MG90S | PT-300 Liberacao | `stl/17_PT-311_Servo_MG90S.stl` |
| PT-311 | Cabo do servo | PT-300 Liberacao | `stl/18_PT-311_Cabo_do_servo.stl` |
| PT-312 | Braco do servo A3c impresso (com pino A3b) | PT-300 Liberacao | `stl/19_PT-312_Braco_do_servo_A3c_impresso_com_pino_A3b.stl` |
| PT-411 | Modulo semaforo LED | PT-400 Indicacao | `stl/20_PT-411_Modulo_semaforo_LED.stl` |
| PT-412 | Trilho do semaforo C10 | PT-400 Indicacao | `stl/21_PT-412_Trilho_do_semaforo_C10.stl` |
| PT-511 | ESP32 no expansor (PT-511+512) | PT-500 Controle e energia | `stl/22_PT-511_ESP32_no_expansor_PT_511_512.stl` |
| PT-513 | Suporte do expansor C7 | PT-500 Controle e energia | `stl/23_PT-513_Suporte_do_expansor_C7.stl` |
| PT-514 | Chave fim de curso | PT-500 Controle e energia | `stl/24_PT-514_Chave_fim_de_curso.stl` |
| PT-514 | Alavanca da chave | PT-500 Controle e energia | `stl/25_PT-514_Alavanca_da_chave.stl` |
| PT-515 | Suporte da chave C13 | PT-500 Controle e energia | `stl/26_PT-515_Suporte_da_chave_C13.stl` |
| PT-516 | Capacitor 1000uF | PT-500 Controle e energia | `stl/27_PT-516_Capacitor_1000uF.stl` |
| PT-517 | Jumpers da chave | PT-500 Controle e energia | `stl/28_PT-517_Jumpers_da_chave.stl` |
| PT-517 | Jumpers do semaforo | PT-500 Controle e energia | `stl/29_PT-517_Jumpers_do_semaforo.stl` |
| PT-521 | Power bank ELG | PT-500 Controle e energia | `stl/30_PT-521_Power_bank_ELG.stl` |
| PT-522 | Receptor Qi | PT-500 Controle e energia | `stl/31_PT-522_Receptor_Qi.stl` |
| PT-523 | Cabo USB | PT-500 Controle e energia | `stl/32_PT-523_Cabo_USB.stl` |
| EXT | Base de carga Qi HyperX | Fora da fronteira | `stl/33_EXT_Base_de_carga_Qi_HyperX.stl` |

## Observações

- As peças são malha (mesh). Para medir ou furar no Fusion, selecione a peça > Mesh > Convert Mesh (Faceted).
- Fios e cabos estão na posição aproximada.
- A base de carga Qi está fora da fronteira do produto e entra só para mostrar onde a caixa apoia.
- O suporte da chave usa a altura padrão do código (C13 médio). Com o C13a, a chave fica 0,7 mm mais baixa.
- Tudo é gerado por `4-ferramentas/exportar_fusion360.py`. Antes de rodar, gere a carcaça com `gerar_carcaca_bambu_v2_arredondada.py`.
