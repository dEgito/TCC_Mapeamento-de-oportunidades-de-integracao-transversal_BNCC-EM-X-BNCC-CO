"""
consolida.py
Une os CSVs de áreas (LLM + humano) em um único arquivo de formato longo,
PRESERVANDO os campos ricos de cada agente:
    - LLMs:  escore_confianca, superficial, nivel_bloom, justificativa
    - Humano: eixo, conhecimentos

Saída: dados/consolidado.csv
    Colunas (sempre presentes):
        area, agente, codigo_em, codigo_co, grau,
        habilidade_em, habilidade_co,
        escore_confianca, superficial, nivel_bloom, justificativa,
        eixo, conhecimentos

    Campos ausentes em um agente ficam como NaN (célula vazia no CSV).
"""
import pandas as pd
import unicodedata

from config import ARQUIVOS, AREAS, AGENTES, DADOS_DIR

CONSOLIDADO_CSV = DADOS_DIR / 'consolidado.csv'
CHAVE = ['area', 'agente', 'codigo_em', 'codigo_co']

AGENTES_CONSOLIDADO = AGENTES  # troque por ['agt1','agt2','agt3'] para os 15 dos LLMs


# Mapeamento coluna_original_normalizada → coluna_no_consolidado
COLS_LLM = {
    'habilidade_em': 'habilidade_em',
    'habilidade_co': 'habilidade_co',
    'escore_confianca': 'escore_confianca',
    'superficial': 'superficial',
    'nivel_bloom': 'nivel_bloom',
    'justificativa': 'justificativa',
}
COLS_HUM = {
    'descricao_habilidade': 'habilidade_em',  # equivalente ao habilidade_em dos LLMs
    'eixo': 'eixo',
    'conhecimentos': 'conhecimentos',
}

COLUNAS_SAIDA = [
    'area', 'agente', 'codigo_em', 'codigo_co', 'grau',
    'habilidade_em', 'habilidade_co',
    'escore_confianca', 'superficial', 'nivel_bloom', 'justificativa',
    'eixo', 'conhecimentos',
]


def normalizar_texto(texto):
    """Remove acentos/BOM e deixa minúsculo. Só para nomes de coluna."""
    texto = str(texto).strip().lower().replace('\ufeff', '')
    return ''.join(c for c in unicodedata.normalize('NFD', texto)
                   if unicodedata.category(c) != 'Mn')


def normalizar_grau(valor):
    """Aceita 'Direto', 'Indireto', 'NP', 'Nao Percebido', 'Não Percebido'."""
    v = normalizar_texto(valor)
    if v == 'direto':
        return 'Direto'
    if v == 'indireto':
        return 'Indireto'
    if v in ('np', 'nao percebido', 'nao percebida'):
        return 'Não Percebido'
    return str(valor).strip()  # valor inesperado — preserva para inspeção


def ler_csv_completo(caminho, agente):
    """Lê o CSV preservando os campos ricos e devolve no schema consolidado."""
    df = pd.read_csv(caminho, encoding='utf-8-sig', sep=None,
                     engine='python', on_bad_lines='skip')
    df.columns = [normalizar_texto(c) for c in df.columns]

    # Renomear chaves do humano
    df = df.rename(columns={
        'codigo_habilidade': 'codigo_em',
        'codigo_habilidade_co': 'codigo_co',
    })

    for c in ('codigo_em', 'codigo_co', 'grau'):
        if c not in df.columns:
            raise KeyError(f'{caminho.name}: falta coluna {c}')

    df['codigo_em'] = df['codigo_em'].astype(str).str.strip()
    df['codigo_co'] = df['codigo_co'].astype(str).str.strip()
    df['grau'] = df['grau'].apply(normalizar_grau)

    # Renomear campos ricos conforme o agente
    mapa = COLS_HUM if agente == 'hum' else COLS_LLM
    df = df.rename(columns={k: v for k, v in mapa.items() if k in df.columns})

    # Garantir presença de todas as colunas de saída
    for col in COLUNAS_SAIDA:
        if col not in df.columns:
            df[col] = pd.NA

    return df[COLUNAS_SAIDA].copy()


def coletar_frames():
    frames = []
    print('Lendo CSVs...\n')
    for agente in AGENTES_CONSOLIDADO:
        if agente not in ARQUIVOS:
            continue
        for area in AREAS:
            caminho = ARQUIVOS[agente].get(area)
            if caminho is None or not caminho.exists():
                print(f'  - {agente}/{area}: ausente')
                continue
            try:
                df = ler_csv_completo(caminho, agente)
            except Exception as e:
                print(f'  ! Erro em {caminho.name}: {e}')
                continue
            df['area'] = area
            df['agente'] = agente
            frames.append(df)
            print(f'  ✓ {agente}/{area}: {len(df):>5} linhas  ({caminho.name})')
    return frames


def tratar_duplicatas(df):
    mask = df.duplicated(subset=CHAVE, keep=False)
    if not mask.any():
        return df
    dups = df[mask]
    n_grupos = dups.groupby(CHAVE).ngroups
    n_inconsist = (dups.groupby(CHAVE)['grau'].nunique() > 1).sum()
    print(f'\n⚠ {n_grupos} pares duplicados por {CHAVE}.')
    if n_inconsist > 0:
        print(f'  ⚠ {n_inconsist} com GRAUS DIFERENTES — revisar manualmente:')
        exemplo = dups.groupby(CHAVE)['grau'].nunique()
        exemplo = exemplo[exemplo > 1].head(10)
        print(exemplo.to_string())
    else:
        print(f'  Removendo {len(dups) - n_grupos} linhas redundantes (grau idêntico).')
        df = df.drop_duplicates(subset=CHAVE, keep='first')
    return df


def relatorio_cobertura(df):
    print('\nCobertura por agente × área:')
    print(f'{"Agente":<8} {"Área":<6} {"EMs":>5} {"COs":>5} {"Pares":>7}')
    print('-' * 40)
    for agente in sorted(df['agente'].unique()):
        for area in sorted(df['area'].unique()):
            sub = df[(df['agente'] == agente) & (df['area'] == area)]
            if len(sub) == 0:
                continue
            print(f'{agente:<8} {area:<6} '
                  f'{sub["codigo_em"].nunique():>5} '
                  f'{sub["codigo_co"].nunique():>5} '
                  f'{len(sub):>7}')


def relatorio_grau(df):
    print('\nDistribuição de grau por agente:')
    pivot = df.groupby(['agente', 'grau']).size().unstack(fill_value=0)
    ordem = ['Direto', 'Indireto', 'Não Percebido']
    cols = [c for c in ordem if c in pivot.columns]
    cols += [c for c in pivot.columns if c not in ordem]
    print(pivot[cols].to_string())


def relatorio_preservacao(df):
    """Confirma que os campos ricos estão preservados por agente."""
    print('\nPreservação dos campos ricos (não-nulos) por agente:')
    campos = ['escore_confianca', 'superficial', 'nivel_bloom',
              'justificativa', 'eixo', 'conhecimentos']
    for agente in sorted(df['agente'].unique()):
        sub = df[df['agente'] == agente]
        partes = [f'{c}={sub[c].notna().sum()}' for c in campos]
        print(f'  {agente:<6} ' + '  '.join(partes))


def main():
    frames = coletar_frames()
    if not frames:
        print('\nNenhum arquivo encontrado. Verifique config.ARQUIVOS.')
        return

    df = pd.concat(frames, ignore_index=True)
    df = df[COLUNAS_SAIDA].copy()
    df = tratar_duplicatas(df)

    print(f'\nTotal consolidado: {len(df)} linhas')
    print(f'  Áreas:    {sorted(df["area"].unique())}')
    print(f'  Agentes:  {sorted(df["agente"].unique())}')

    relatorio_cobertura(df)
    relatorio_grau(df)
    relatorio_preservacao(df)

    df.to_csv(CONSOLIDADO_CSV, index=False, encoding='utf-8-sig')
    print(f'\n✓ Consolidado salvo em: {CONSOLIDADO_CSV}')


if __name__ == '__main__':
    main()