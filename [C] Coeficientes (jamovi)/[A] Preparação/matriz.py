import pandas as pd
import unicodedata
from config import BASE, ARQUIVOS, AREAS, AGENTES, CO_LIST, MATRIZ_CSV

def normalizar_texto(texto):
    """Remove acentos e deixa minúsculo."""
    texto = str(texto).strip().lower().replace('\ufeff', '')
    return ''.join(c for c in unicodedata.normalize('NFD', texto) if unicodedata.category(c) != 'Mn')

def ler_arquivo(caminho):
    """Lê CSV, normaliza os nomes das colunas e devolve o DataFrame."""
    try:
        # O sep=None com engine='python' detecta automaticamente se é vírgula ou tabulação
        df = pd.read_csv(caminho, encoding='utf-8-sig', sep=None, engine='python', on_bad_lines='skip')
    except Exception as e:
        raise ValueError(f"Erro ao ler o arquivo {caminho.name}: {e}")

    df.columns = [normalizar_texto(c) for c in df.columns]
    
    # Traduzir os nomes do arquivo do Humano para o padrão das IAs
    mapeamento = {
        'codigo_habilidade': 'codigo_em',
        'codigo_habilidade_co': 'codigo_co'
    }
    df = df.rename(columns=mapeamento)

    colunas_necessarias = ['codigo_em', 'codigo_co', 'grau']
    colunas_faltantes = [c for c in colunas_necessarias if c not in df.columns]
    
    if colunas_faltantes:
        raise KeyError(f"ERRO no arquivo '{caminho.name}': Faltam as colunas {colunas_faltantes}. Disponíveis: {list(df.columns)}")

    df['codigo_em'] = df['codigo_em'].astype(str).str.strip()
    df['codigo_co'] = df['codigo_co'].astype(str).str.strip()
    df['grau'] = df['grau'].astype(str).str.strip().replace({'Nao Percebido': 'Não Percebido'})

    return df[['codigo_em', 'codigo_co', 'grau']]

def build_matrix_area(area):
    """Constrói a matriz completa (EM × CO) para uma área."""
    ems_da_area = set()
    for agente in AGENTES:
        if agente in ARQUIVOS and area in ARQUIVOS[agente]:
            df = ler_arquivo(ARQUIVOS[agente][area])
            ems_da_area.update(df['codigo_em'].unique())
    ems_da_area = sorted(ems_da_area)

    lookup = {}
    for agente in AGENTES:
        if agente in ARQUIVOS and area in ARQUIVOS[agente]:
            df = ler_arquivo(ARQUIVOS[agente][area])
            lookup[agente] = {(row['codigo_em'], row['codigo_co']): row['grau'] for _, row in df.iterrows()}

    linhas = []
    for em in ems_da_area:
        for co in CO_LIST:
            linha = {'area': area, 'codigo_em': em, 'codigo_co': co}
            for agente in AGENTES:
                if agente in lookup:
                    d = lookup[agente]
                    linha[agente] = d.get((em, co), 'Não Percebido')
                else:
                    linha[agente] = None
            linhas.append(linha)
    return pd.DataFrame(linhas)

def main():
    print('Construindo matriz por área...\n')
    matriz = pd.concat([build_matrix_area(a) for a in AREAS], ignore_index=True)

    print(f'{"Área":<5} {"EMs":>4} {"Pares":>7}')
    print('-' * 20)
    for area in AREAS:
        sub = matriz[matriz['area'] == area]
        print(f'{area:<5} {sub["codigo_em"].nunique():>4} {len(sub):>7}')
    print('-' * 20)
    print(f'{"TOTAL":<5} {matriz["codigo_em"].nunique():>4} {len(matriz):>7}')

    print('\nDistribuição por agente (geral):')
    for agente in AGENTES:
        if matriz[agente].notna().any():
            vc = matriz[agente].value_counts().to_dict()
            vc.pop(None, None) 
            print(f'  {agente}: {vc}')
        else:
            print(f'  {agente}: (sem dados)')

    matriz.to_csv(MATRIZ_CSV, index=False, encoding='utf-8-sig')
    print(f'\n✓ Matriz salva em: {MATRIZ_CSV}')

if __name__ == '__main__':
    main()