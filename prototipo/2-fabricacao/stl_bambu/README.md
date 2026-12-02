# STL para imprimir na Bambu

São 7 peças, já na orientação de impressão (as mesmas de `TagAndGo_v4_STL.zip`, que também traz este README). Basta importar no Bambu Studio, sem girar. São 9 objetos no total, porque lingueta e braço vão 2 vezes (um de reserva).

| Arquivo | Qtd. | Tamanho (mm) | Como fica na mesa |
|---|---|---|---|
| `V4-1_base.stl` | 1 | 206,5 × 76 × 23 | fundo na mesa; as 4 presilhas sobem |
| `V4-2_corpo.stl` | 1 | 210,5 × 76 × 51,9 | prateleira na mesa; orelhas da dobradiça para cima |
| `V4-3_tampa.stl` | 1 | 206,5 × 76 × 18,4 | de cabeça para baixo (topo liso na mesa) |
| `V4-4_garra.stl` | 1 | 82,5 × 28,4 × 30,3 | dentes para cima |
| `V4-5_lingueta_x2.stl` | 2 | 27 × 6,2 × 6,2 | deitada de lado |
| `V4-6_braco_x2.stl` | 2 | 10 × 14 × 13,4 | pino para cima |
| `V4-7_eixo.stl` | 1 | 42,5 × 6 × 4,3 | deitado, lado chato na mesa |

Cabe na P1S, X1C, A1 (256 × 256) e H2. **Não cabe na A1 mini** (180 × 180): o corpo tem 210,5.

## Configuração (Bambu Studio, PLA)

- Perfil 0,20 mm Standard. Para garra, linguetas, braços e eixo, use 0,16 mm.
- **Suporte desligado.** Nenhuma peça precisa: as pontes têm no máximo 12 mm.
- Paredes: 3 nas peças grandes e 4 nas pequenas. Preenchimento de 15% na base e no corpo, 20% na tampa e 40% nas peças pequenas.
- **Compensação do pé de elefante: 0,15 mm** (padrão do Bambu Studio; confira). Sem ela, a boca do canal do braço estreita e a lingueta engrossa no trilho, que tem 0,2 mm de folga.
- Aderência: só a saia. Se o braço soltar da mesa, ponha brim nele.
- Imprima primeiro as peças pequenas. Se o pino do braço não entrar no garfo da lingueta, ajuste a expansão horizontal antes das peças grandes.

## Conferir assim que sair da mesa

- Pino do braço no garfo da lingueta: entra e corre.
- Braço plástico do servo no canal do braço. Se apertar, raspe o plástico com estilete.
- Lingueta no trilho da tampa: corre até o batente.
- Eixo: gira folgado na garra e entra apertado na orelha de trás do corpo.
- Lâmina do corpo (atrás do furo do gancho): empurrada com o dedo, volta sozinha.

As medidas e folgas estão em [`0-gestao/medidas-reais.md`, revisão 4](../../0-gestao/medidas-reais.md#revisão-4-02122026-fichas-e-fotos-com-escala). A montagem está no [`README` da fabricação](../README.md).
