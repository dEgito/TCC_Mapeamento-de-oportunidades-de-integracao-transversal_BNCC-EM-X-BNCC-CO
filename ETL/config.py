from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent #ancora todos os caminhos à pasta raiz do projeto
INPUT_PATH = BASE_DIR/"data"/"input"/"bncc_em.pdf"
OUTPUT_NODES = BASE_DIR/"data"/"output"/"habilidades_bncc_em.csv"
OUTPUT_EDGES = BASE_DIR/"data"/"output"/"edges"

TOTAL_ESPERADO = 179
TOTAL_ESPERADO_AREA = {
    "LGG": 27,
    "MAT": 45,
    "CHS": 31,
    "CNT": 23,
    "LP": 53
}

AREA = {
    "LGG": "Linguagens e suas Tecnologias", 
    "MAT": "Matemática e suas Tecnologias", 
    "CNT": "Ciências da Natureza e suas Tecnologias", 
    "CHS": "Ciências Humanas e Sociais Aplicadas", 
    "LP": "Linguagens e suas Tecnologias (Língua Portuguesa)"
}

GRAU_OPT = ["N/A", "Direto", "Indireto"]
EIXOS = ["PC", "MD", "CD", "PC;MD", "PC;CD", "MD;CD", "PC;MD;CD"]
status = ["Reclassificada", "Herança"]
