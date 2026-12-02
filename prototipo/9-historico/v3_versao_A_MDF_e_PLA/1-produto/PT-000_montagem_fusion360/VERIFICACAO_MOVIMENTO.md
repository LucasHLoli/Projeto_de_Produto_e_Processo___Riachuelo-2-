# Verificação da montagem PT-000 (carcaça P rev. 2) para o Fusion 360

Gerado por `4-ferramentas/exportar_fusion360.py`. Tolerância: 0.05 mm³ (abaixo disso é só toque de face).
Encostos de projeto liberados: pinos cônicos com pressão, rosca do M3 no piloto, braço no eixo do servo, fios nos conectores.

## 1. Montagem travada: todas as peças contra todas
- OK  | 33 peças, 528 pares conferidos

## 2. Servo de 40° a 90° (braço, biela e lingueta contra as peças fixas e a garra fechada)
- OK  | 11 posições (passo de 5°), lingueta anda 4.60 mm

## 3. Garra abrindo de 0° a 60° com o servo em 90° (solto)
- OK  | 21 posições (passo de 3°)
- OK  | garra fechada alcança a alavanca solta e não invade a alavanca apertada (a chave detecta a garra)
- OK  | garra de 3° a 60° não encosta na alavanca solta

## 4. Funcionamento da trava
- OK  | TRAVADO (servo 40°): a garra bate na lingueta já em 2° e não abre
- OK  | SOLTO (servo 90°): a garra abre de 0° a 60° sem tocar a lingueta
- info | no meio do curso (65°) a garra a 3° já passa na lingueta

**Resultado: TUDO OK**
