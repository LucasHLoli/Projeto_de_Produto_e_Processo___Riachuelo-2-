# PT-500 Controle e energia

**Função:** receber a ordem de liberação do servidor, sentir a garra fechada pela chave, comandar o servo e o semáforo, e alimentar tudo.

| Código | Peça | Observação |
|---|---|---|
| PT-510 | ESP32 DevKit V1, 30 pinos, com o firmware | USB virado para os conectores do expansor |
| PT-520 | Expansor do ESP32 | 2 ganchos fixos e 2 presilhas do corpo (PT-120); jumper de tensão em 5 V |
| PT-530 | Módulo chave fim de curso YL-99 | pino no furo M3 e 2 presilhas do pedestal; a lâmina do corpo deita a alavanca quando o gancho desce |
| PT-540 | Capacitor eletrolítico 1000 µF 16 V | na prateleira, na frente da zona dos plugues |
| PT-550 | Jumper fêmea-fêmea 20 cm (8) | 2 da chave, 4 do semáforo e 2 do capacitor |
| PT-560 | Power bank ELG PB102BK 10.200 mAh | na base, entre as nervuras |
| PT-570 | Receptor Qi | no rebaixo do fundo da base |
| PT-580 | Cabo USB-A → micro-USB comum, plugues retos, 20 a 30 cm | power bank → expansor, pelo furo da prateleira |
| PT-590 | Adaptador reto micro-USB fêmea → USB-C macho | Qi → USB-C do power bank |

Todos os itens são comprados. As fixações fazem parte da base e do corpo, sem parafuso.

- Ligações pino a pino e por onde passa cada fio: [`LIGACOES.md`](LIGACOES.md).
- Firmware de bancada: [`firmware/teste_bancada/`](firmware/teste_bancada/). Na v4, os ângulos são 65° (trava) e 115° (solta), e a trava espera 0,5 s com a chave apertada.
- O servidor e as páginas ficam fora do produto, em [`3-software/`](../../3-software/).
