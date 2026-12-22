import pandas as pd
import pdfplumber

from parsers import parse_areas, parse_lp
from config import TOTAL_ESPERADO, TOTAL_ESPERADO_AREA, INPUT_PATH, OUTPUT_NODES

def extrair():
    paginas = []
    with pdfplumber.open(INPUT_PATH) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text()
            if texto:
                paginas.append(texto)
    return "\n".join(paginas)

def validar(df):
    erros = []

    # Verifica o total extraído
    if len(df) != TOTAL_ESPERADO:
        erros.append(f"Incorreto. Total esperado: {TOTAL_ESPERADO}. Total obtido: {len(df)}")

    contagens = df['area_conhecimento'].value_counts().to_dict()
    for area, esperado in TOTAL_ESPERADO_AREA.items():
        total_obtido = contagens.get(area, 0)
        if total_obtido != esperado:
            erros.append(f"Área {area}: esperado {esperado}, obtido: {total_obtido}")

    # Verifica duplicatas
    if df.duplicated('codigo_habilidade').any():
        # O keep false preserva a marcação das duas duplicatas pra identificar depois
        duplicatas = df[df.duplicated("codigo_habilidade", keep=False)]["codigo_habilidade"].tolist()
        erros.append(f"Duplicatas: {duplicatas}")

    # Verificação de descrições suspeitas: muito curta = há algo errado
    descricoes_curtas = []
    for i, linha in df.iterrows():
        if len(linha['descricao_habilidade']) < 20:
            descricoes_curtas.append(linha['codigo_habilidade'])

    if len(descricoes_curtas) > 0:
        erros.append(f"Descrições suspeitas: {descricoes_curtas}")

    if len(erros) > 0:
        raise ValueError("\n".join(erros))
    else:
        print(f"Validação aprovada. total de registros: {len(df)}")
        print(df["area_conhecimento"].value_counts())


def executar():
    conteudo = extrair()
    registros_areas = parse_areas(conteudo)
    registros_lp = parse_lp(conteudo)

    df = pd.DataFrame(registros_areas + registros_lp)

    df = df.sort_values(['area_conhecimento','competencia_numero', 'sequencial_habilidade'])
    df = df.reset_index(drop=True)
    df['id'] = df.index + 1
    df = df[['id', 'etapa', 'area_conhecimento', 'area_nome', 'competencia_numero', 'sequencial_habilidade', 'codigo_habilidade', 'descricao_habilidade', 'sub_area']]

    validar(df)

    OUTPUT_NODES.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_NODES, encoding='utf-8-sig', index= False)
    print(f"Arquivo salvo com sucesso. Verifique {OUTPUT_NODES}")

if __name__ == "__main__":
    executar()