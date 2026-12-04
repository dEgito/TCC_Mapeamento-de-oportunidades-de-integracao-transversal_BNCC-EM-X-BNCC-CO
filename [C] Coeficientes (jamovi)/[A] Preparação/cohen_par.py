import pandas as pd
import itertools
from sklearn.metrics import cohen_kappa_score
from config import AGENTES, AREAS, CATEGORIAS, CAT_ORDEM, MATRIZ_CSV, SAIDA_DIR


def calcular_cohen(y1, y2, weights=None):
    """Retorna kappa, p_o, p_e, PABAK."""
    kappa = cohen_kappa_score(y1, y2, weights=weights) if weights else cohen_kappa_score(y1, y2)
    p_o = (y1 == y2).mean()
    p_e = sum((y1 == c).mean() * (y2 == c).mean() for c in CATEGORIAS)
    pabak = 2 * p_o - 1
    return {
        'kappa': round(kappa, 3),
        'p_o': round(p_o, 3),
        'p_e': round(p_e, 3),
        'PABAK': round(pabak, 3),
    }


def main():
    # Ler a matriz já construída
    matriz = pd.read_csv(MATRIZ_CSV, encoding='utf-8-sig')
    print(f'Matriz lida: {len(matriz)} pares, colunas: {list(matriz.columns)}\n')

    PARES = list(itertools.combinations(AGENTES, 2))
    ESCOPOS = ['Geral'] + AREAS

    linhas = []
    for a, b in PARES:
        for escopo in ESCOPOS:
            subset = matriz if escopo == 'Geral' else matriz[matriz['area'] == escopo]

            y1 = subset[a].values
            y2 = subset[b].values

            m_nom = calcular_cohen(y1, y2)

            y1_ord = [CAT_ORDEM[v] for v in y1]
            y2_ord = [CAT_ORDEM[v] for v in y2]
            m_lin = calcular_cohen(y1_ord, y2_ord, weights='linear')

            linhas.append({
                'par': f'{a} × {b}',
                'escopo': escopo,
                'n': len(subset),
                'kappa_nominal': m_nom['kappa'],
                'kappa_linear': m_lin['kappa'],
                'p_o': m_nom['p_o'],
                'p_e': m_nom['p_e'],
                'PABAK': m_nom['PABAK'],
            })

    tabela = pd.DataFrame(linhas)

    print('=' * 100)
    print('TABELA A — Cohen par (nominal + linear-weighted + PABAK)')
    print('=' * 100)
    print(tabela.to_string(index=False))

    saida = SAIDA_DIR / 'tabela_A_cohen_par.csv'
    tabela.to_csv(saida, index=False, encoding='utf-8-sig')
    print(f'\n✓ Tabela A salva em: {saida}')


if __name__ == '__main__':
    main()