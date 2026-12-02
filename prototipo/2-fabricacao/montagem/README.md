# Montagem de conjunto da v4 (para o Fusion)

| Arquivo | O que é |
|---|---|
| `TagAndGo_v4_montagem.step` | montagem completa: as 7 peças impressas (com a lâmina da chave separada para dar para ver), os comprados com detalhe realista, os cabos de plugue reto e os jumpers com housing Dupont, cada um como componente com nome e cor |
| `animacao_v4.html` | a montagem peça a peça e jumper a jumper (30 etapas) e o ciclo de uso (10 etapas), em 3D no navegador; gerada por `4-ferramentas/animacao_html.py` |
| `fusion/` | a mesma montagem **com movimento** (juntas, limites, servo travado e contato), carcaça transparente e o ciclo de uso completo: ver [`fusion/LEIA-ME.md`](fusion/LEIA-ME.md) |
| `INTERFERENCIAS_v4.md` | conferência automática dos comprados e da fiação contra as peças impressas |

## Como abrir no Fusion

1. **Arquivo → Abrir → Abrir do meu computador** e escolha o `.step`. Também dá para arrastar o arquivo para o painel de dados.
2. O Fusion cria um projeto com a árvore:
   - `1 Pecas impressas`: V4-1 a V4-7, mais a lâmina da chave (impressa junto com o corpo);
   - `2 Comprados`: ESP32 + expansor, servo, chave, semáforo, power bank, Qi com adaptador, cabo USB reto e capacitor;
   - `3 Fiacao`: um componente por ligação, com o fio e o housing;
   - `4 Fixadores`: só o parafuso pequeno do braço do servo.
3. Para avaliar:
   - **Inspecionar → Interferência** com tudo selecionado. Os únicos encostos esperados são as nervuras do berço nas orelhas do servo, a lâmina deitando a alavanca da chave, o eixo de PLA na orelha de trás e os plugues dentro dos conectores.
   - **Inspecionar → Análise de seção**, com plano em y = 18, para ver o gancho, a lingueta e o trilho.
   - Esconder a tampa e a garra para ver o interior.

A montagem está na posição **travada**: servo a 65°, lingueta dentro do entalhe, garra fechada e lâmina empurrada pelo gancho.

## O que é real e o que é estimado

As peças impressas são exatamente as dos STLs de `1-produto/`. No STEP, as superfícies curvas aparecem facetadas, porque o modelo vem de um script de malha. Medidas, seções e interferências funcionam normalmente. Para mudar uma cota, altere `4-ferramentas/tagandgo_v4.py` e rode de novo.

As medidas dos comprados, com a fonte de cada uma e a folga usada, estão em [`0-gestao/medidas-reais.md`, revisão 4](../../0-gestao/medidas-reais.md#revisão-4-02122026-fichas-e-fotos-com-escala). As que vêm de foto são estas:

- **Expansor:** 65,1 × 50,5 com aba e a posição dos conectores. A fileira dos GPIO 13, 12, 27, 26, 25 e 33 fica atrás (+y), com o USB do ESP32 virado para os conectores. Confira na serigrafia.
- **Chave YL-99:** a placa de 18 × 14 e a alavanca, que anda no plano da placa.
- **Semáforo:** a placa em T, o passo de 11,5 dos LEDs e a altura do LED (9,4 a 12,4).
- **Receptor Qi:** tamanho e rabicho de receptores parecidos.
- **Plugues USB retos:** envelope folgado de cabo de celular (sem norma pública).
