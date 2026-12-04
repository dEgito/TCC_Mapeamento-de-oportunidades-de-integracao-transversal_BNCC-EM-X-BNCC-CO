from pathlib import Path

# Pasta raiz do projeto (Kappa/)
BASE = Path(__file__).resolve().parent.parent
DADOS_DIR = BASE / 'dados'

# Caminhos dos CSVs atualizados para a nova estrutura
ARQUIVOS = {
    'agt1': {
        'CHS': DADOS_DIR / 'chs_AGT1.csv',
        'LP':  DADOS_DIR / 'lp_AGT1.csv',
        'LGG': DADOS_DIR / 'lgg_AGT1.csv',
        'CNT': DADOS_DIR / 'cnt_AGT1.csv',
        'MAT': DADOS_DIR / 'mat_AGT1.csv',
    },
    'agt2': {
        'CHS': DADOS_DIR / 'chs_AGT2.csv',
        'LP':  DADOS_DIR / 'lp_AGT2.csv',
        'LGG': DADOS_DIR / 'lgg_AGT2.csv',
        'CNT': DADOS_DIR / 'cnt_AGT2.csv',
        'MAT': DADOS_DIR / 'mat_AGT2.csv',
    },
    'agt3': {
        'CHS': DADOS_DIR / 'chs_AGT3.csv',
        'LP':  DADOS_DIR / 'lp_AGT3.csv',
        'LGG': DADOS_DIR / 'lgg_AGT3.csv',
        'CNT': DADOS_DIR / 'cnt_AGT3.csv',
        'MAT': DADOS_DIR / 'mat_AGT3.csv',
    },
    'hum': {
        'CHS': DADOS_DIR / 'HUM_CHS.csv',
        'LP':  DADOS_DIR / 'HUM_LP.csv',
        'LGG': DADOS_DIR / 'HUM_LGG.csv',
        'CNT': DADOS_DIR / 'HUM_CNT.csv',
        'MAT': DADOS_DIR / 'HUM_MAT.csv',
    }
}

# Listas de trabalho
AREAS = ['CHS', 'LP', 'LGG', 'CNT', 'MAT']
AGENTES = ['agt1', 'agt2', 'agt3', 'hum']  # Humano incluído
CO_LIST = [f'EM13CO{i:02d}' for i in range(1, 27)]
CATEGORIAS = ['Direto', 'Indireto', 'Não Percebido']
CAT_ORDEM = {'Não Percebido': 0, 'Indireto': 1, 'Direto': 2}

# Caminhos de dados e saída
MATRIZ_CSV = DADOS_DIR / 'matriz.csv'
SAIDA_DIR = BASE / 'saida'
SAIDA_DIR.mkdir(exist_ok=True)