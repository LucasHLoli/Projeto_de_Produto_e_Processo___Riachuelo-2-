"""Onde cada arquivo do protótipo fica no repositório.

Os scripts desta pasta leem e gravam por aqui, para que a estrutura de pastas
(1-produto, 2-fabricacao, 9-historico) não precise ser repetida em cada script.
Para mudar uma pasta de lugar, mude só este arquivo.
"""
import os

FERRAMENTAS = os.path.dirname(os.path.abspath(__file__))
PROTOTIPO = os.path.dirname(FERRAMENTAS)


def _p(*partes):
    return os.path.join(PROTOTIPO, *partes)


PRODUTO = _p('1-produto')
FABRICACAO = _p('2-fabricacao')
HISTORICO = _p('9-historico')
# A v3 (versão A com caixa de MDF ou PLA em 2 metades) foi substituída pela v4 em 01/12/2026.
# Os scripts da v3 continuam funcionando e gravam dentro do histórico.
V3 = os.path.join(HISTORICO, 'v3_versao_A_MDF_e_PLA')
PRODUTO_V3 = os.path.join(V3, '1-produto')
FABRICACAO_V3 = os.path.join(V3, '2-fabricacao')

# ---------------- v4 (vigente) ----------------
PASTA_V4 = {
    'V4-1_base': 'PT-100_estrutura_e_fechamento',
    'V4-2_corpo': 'PT-100_estrutura_e_fechamento',
    'V4-3_tampa': 'PT-100_estrutura_e_fechamento',
    'V4-4_garra': 'PT-200_retencao',
    'V4-5_lingueta': 'PT-200_retencao',
    'V4-7_eixo': 'PT-200_retencao',
    'V4-6_braco': 'PT-300_liberacao',
}


def stl_v4(nome):
    """Caminho do STL da peça v4 `nome`, na pasta do sistema a que pertence."""
    return os.path.join(PRODUTO, PASTA_V4[nome], nome + '.stl')


MESAS_V4 = os.path.join(FABRICACAO, 'mesas')
RENDERS_V4 = os.path.join(FABRICACAO, 'renders')

# ---------------- v3 (histórico) ----------------

# Peças avulsas, na pasta do subsistema a que pertencem (ver ESTRUTURA_DO_PRODUTO.md)
_PT130 = os.path.join('PT-100_estrutura_e_fechamento', 'PT-130_suporte_e_fixacao')
_PT210 = os.path.join('PT-200_retencao', 'PT-210_garra')
_PT220 = os.path.join('PT-200_retencao', 'PT-220_lingueta')
_PT310 = os.path.join('PT-300_liberacao', 'PT-310_acionamento')
_PT410 = os.path.join('PT-400_indicacao', 'PT-410_semaforo')
_PT510 = os.path.join('PT-500_controle_e_energia', 'PT-510_controle_e_sensores')

PASTA_DA_PECA = {
    'A1_base_servo_e_trilho': _PT130,
    'C2_batentes_x5': _PT130,
    'C8_cunhas_x20': _PT130,
    'C9_pinos_x11': _PT130,
    'C14_pinos_aba_x6': _PT130,
    'A4_garra_dentes': _PT210,
    'A5_dobradica': _PT210,
    'A7_eixo_garra': _PT210,
    'C11_travas_eixo_x2': _PT210,
    'A2a_lingueta_corpo': _PT220,
    'A2b_lingueta_garfo': _PT220,
    'A2c_lingueta_haste': _PT220,
    'A3_braco_biela': _PT310,
    'A3b_pino_braco': _PT310,
    'C1_calcos_servo': _PT310,
    'C10_suporte_semaforo': _PT410,
    'C7_suporte_expansor': _PT510,
    'C13a_suporte_chave_baixo': _PT510,
    'C13b_suporte_chave_medio': _PT510,
    'C13c_suporte_chave_alto': _PT510,
}
# Fora do produto: peça de teste (fabricação) e versão B (parada, no histórico)
_FORA = {
    'T1_teste_de_folga': os.path.join(FABRICACAO_V3, 'mecanismo_PLA', 'pecas_de_teste'),
    'T2_teste_furo_eixo_servo': os.path.join(FABRICACAO_V3, 'mecanismo_PLA', 'pecas_de_teste'),
}
_VERSAO_B = os.path.join(HISTORICO, 'versao_B', 'stl')


def stl(nome):
    """Caminho do STL avulso da peça `nome` (sem a extensão)."""
    if nome in PASTA_DA_PECA:
        pasta = os.path.join(PRODUTO_V3, PASTA_DA_PECA[nome])
    elif nome in _FORA:
        pasta = _FORA[nome]
    elif nome.startswith('B'):
        pasta = _VERSAO_B
    else:
        raise KeyError(f'{nome}: peça sem pasta definida em caminhos.py')
    os.makedirs(pasta, exist_ok=True)
    return os.path.join(pasta, nome + '.stl')


def stls_do_produto():
    """STLs avulsos das peças da versão A, geração v3."""
    return [stl(n) for n in sorted(PASTA_DA_PECA)]


# Fabricação
LOTES_PLA = os.path.join(FABRICACAO_V3, 'mecanismo_PLA', 'lotes')
MESAS_MECANISMO = os.path.join(FABRICACAO_V3, 'mecanismo_PLA', '2_mesas')
CARCACA_PLA = os.path.join(FABRICACAO_V3, 'carcaca_PLA')
CARCACA_M3 = os.path.join(FABRICACAO_V3, 'carcaca_MDF_M3')
RENDERS = os.path.join(FABRICACAO_V3, 'renders')
PACOTES_ZIP = os.path.join(FABRICACAO_V3, 'pacotes_zip')
VERIFICACAO_MD = os.path.join(FABRICACAO_V3, 'VERIFICACAO.md')

# Histórico (carcaças fora de uso, ainda geradas pelos scripts)
LASER_CUNHAS = os.path.join(HISTORICO, 'carcacas_descartadas', 'MDF_cunhas')
LISA_COLA = os.path.join(HISTORICO, 'carcacas_descartadas', 'A_lisa_cola')
LISA_ENCAIXE = os.path.join(HISTORICO, 'carcacas_descartadas', 'A_lisa_encaixe')
PLA_PECA_UNICA_V1 = os.path.join(HISTORICO, 'carcacas_descartadas', 'PLA_peca_unica_sem_arredondar')
# Trabalho do Lucas sobre a v3 (01/12): carcaça P rev. 2 para a Bambu, montagem no Fusion e braço A3c
CARCACA_PLA_SEPARADA = os.path.join(FABRICACAO_V3, 'carcaca_PLA', 'pecas_separadas')
CARCACA_PLA_V2 = os.path.join(FABRICACAO_V3, 'carcaca_PLA_v2_bambu')
MONTAGEM_FUSION = os.path.join(PRODUTO_V3, 'PT-000_montagem_fusion360')
# Montagem da v4 com movimento para o Fusion (fusion_v4.py)
FUSION_V4 = os.path.join(FABRICACAO, 'montagem', 'fusion')
