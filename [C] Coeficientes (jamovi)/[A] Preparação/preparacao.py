import pandas as pd
from config import BASE, AGENTES, AREAS, CATEGORIAS, MATRIZ_CSV

# Pasta de saída para o Jamovi
JAMOVI_DIR = BASE / 'dados' / 'jamovi'
JAMOVI_DIR.mkdir(parents=True, exist_ok=True)


def adicionar_binarias(df):
    """
    Para cada agente (incluindo o humano) e cada categoria, cria uma coluna binária (0/1).
    """
    df = df.copy()
    # Garante que não há valores nulos (se o humano não tiver classificado alguma área, vira NP)
    for agente in AGENTES:
        if agente in df.columns:
            df[agente] = df[agente].fillna('Não Percebido')
    
    for agente in AGENTES:
        if agente in df.columns:
            for cat in CATEGORIAS:
                if cat == 'Direto':
                    sufixo = 'Direto'
                elif cat == 'Indireto':
                    sufixo = 'Indireto'
                else:
                    sufixo = 'NP'
                
                nome_col = f'{agente}_{sufixo}'
                df[nome_col] = (df[agente] == cat).astype(int)
    return df


def verificar_binarias(df):
    """
    Garante que, para cada agente, a soma das 3 binárias por linha é sempre 1.
    """
    for agente in AGENTES:
        if agente in df.columns:
            cols = [f'{agente}_Direto', f'{agente}_Indireto', f'{agente}_NP']
            # Verifica se todas as colunas foram criadas
            if all(c in df.columns for c in cols):
                soma = df[cols].sum(axis=1)
                if not (soma == 1).all():
                    raise ValueError(f'{agente}: soma das binárias ≠ 1 em algumas linhas')
    print('✓ Verificação: cada agente tem exatamente uma categoria por par')


def reordenar_colunas(df):
    """
    Coloca as colunas na ordem: identificadores, originais, binárias.
    """
    col_id = ['area', 'codigo_em', 'codigo_co']
    col_orig = [ag for ag in AGENTES if ag in df.columns]
    
    col_bin = []
    for ag in col_orig:
        col_bin.extend([f'{ag}_Direto', f'{ag}_Indireto', f'{ag}_NP'])
        
    # Mantém apenas as colunas que realmente existem no DataFrame
    colunas_finais = [c for c in col_id + col_orig + col_bin if c in df.columns]
    return df[colunas_finais]


def main():
    # 1. Ler a matriz já construída
    matriz = pd.read_csv(MATRIZ_CSV, encoding='utf-8-sig')
    print(f'Matriz lida: {len(matriz)} pares')

    # 2. Adicionar binárias
    matriz_bin = adicionar_binarias(matriz)
    print(f'Colunas após binárias: {len(matriz_bin.columns)}')

    # 3. Verificar consistência
    verificar_binarias(matriz_bin)

    # 4. Reordenar colunas
    matriz_bin = reordenar_colunas(matriz_bin)

    # 5. Exportar Geral
    geral_path = JAMOVI_DIR / 'geral_completo.csv'
    matriz_bin.to_csv(geral_path, index=False, encoding='utf-8-sig')
    print(f'✓ geral.csv: {len(matriz_bin)} linhas, {len(matriz_bin.columns)} colunas')

    # 6. Exportar por área
    for area in AREAS:
        subset = matriz_bin[matriz_bin['area'] == area]
        area_path = JAMOVI_DIR / f'{area}.csv'
        subset.to_csv(area_path, index=False, encoding='utf-8-sig')
        print(f'✓ {area}.csv: {len(subset)} linhas')

    print(f'\n✓ Arquivos salvos em: {JAMOVI_DIR}')


if __name__ == '__main__':
    main()