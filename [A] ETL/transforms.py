import re
import unicodedata

def limpar_descricao(texto):
    # # Caracteres especiais

    # Reúne palavras divididas por hífen de quebra de linha.
    # Ex: "conhecimen-\ntos"
    texto = re.sub(r'-\r?\n\s*', '', texto)

    # Remove soft hyphens invisíveis inseridos pelo PDF na extração.
    # Ex: "produ\u0002ção" = "produção"
    texto = texto.replace('\u0002', '')
    texto = texto.replace('\u00ad', '')

    ## Cabeçalhos e rodapés

    # Remove cabeçalhos de página: número + título da área em maiúsculas.
    # Ex: "coletivos.\n525\nMATEMÁTICA E SUAS TECNOLOGIAS\nque envolvem"

    texto = re.sub(r'\d{3}\r?\n[A-ZÁÉÍÓÚÂÊÎÔÛÃÕÇÀÜ\s]{5,}\r?\n', ' ', texto)

    # Remove "ENSINO MÉDIO" residual no final de algumas descrições da seção CHS
    texto = re.sub(r'\s+ENSINO\s+MÉDIO\s*$', '', texto.rstrip())

    # Remove o cabeçalho "BASE NACIONAL COMUM CURRICULAR"
    texto = re.sub(r'\s*BASE NACIONAL\s*COMUM CURRICULAR\s*', ' ', texto)

    # Remove "COMUM CURRICULAR" residual que pode sobrar no final.
    texto = re.sub(r'\s*COMUM CURRICULAR\s*$', '', texto.rstrip())

    ## Referências  no rodaé

    # Remove sequências de números de nota de rodapé seguidos de quebra de linha.
    # O pdfplumber extrai esses números como "1, 2, 3\npalavra".
    # Ex: "escola e de 1, 2, 3\nclasse" → "escola e de classe"
    texto = re.sub(r'(\s+\d{1,2},?)+\s*\r?\n', ' ', texto)

    # Remove referências de nota de rodapé residuais no meio da frase,que sobram após o tratamento anterior.
    # Ex: "escola e de 1, 2, classe" → "escola e de classe"
    texto = re.sub(r'(\s\d{1,2},)+\s', ' ', texto)

    ## QUebras d elinha

    # Normaliza quebras de linha seguidas de indentação.
    texto = re.sub(r'\r?\n\s+', ' ', texto)

    # Elimina qualquer quebra de linha restante.
    texto = re.sub(r'\r?\n', ' ', texto)

    ## Marcadores gerais

    # Remove número de página solto no final da descrição.
    texto = re.sub(r'\s+\d{3}\s*$', '', texto.rstrip())

    # Remove cabeçalho de seção LP que sobra após o número de página.
    # Ex: "498 LINGUAGENS E SUAS TECNOLOGIAS – LÍNGUA PORTUGUESA"
    texto = re.sub(r'\s*\d{3}\s+LINGUAGENS E SUAS TECNOLOGIAS[^.]*', '', texto)

    # Remove marcadores de campo que sobram no final de algumas descrições LP.
    # Ex: "entre outros. CAMPO ARTÍSTICO-LITERÁRIO" →= "entre outros."
    texto = re.sub(r'\s*CAMPO\s+[A-ZÁÉÍÓÚÂ\s\-]+$', '', texto.rstrip())

    ## Normalização

    # Normaliza múltiplos espaços consecutivos em um único espaço.
    texto = re.sub(r'\s{2,}', ' ', texto)

    # Garante composição canônica dos caracteres acentuados (forma NFC).
    # Ex: "a" + til separados = "ã" 
    texto = unicodedata.normalize('NFC', texto)

    # Remove espaços nas bordas que possam ter surgido após os ajustes.
    return texto.strip()


def decompor_codigo(codigo):
    etapa = "EM"

    if codigo[4:6] == "LP":
        # Códigos LP não possuem número de competência estrutural.
        # Formato: EM13LP + 2 dígitos (sequencial)
        comp_numero = None
        seq_habilidade = int(codigo[6:8])
    else:
        # Demais áreas: EM13 + sigla (3 chars) + competência (1 dígito) + sequencial (2 dígitos)
        # Ex: EM13LGG101 → índice 7 = competência, índices 8:10 = sequencial
        comp_numero = int(codigo[7])
        seq_habilidade = int(codigo[8:10])

    resultado = {
        "etapa": etapa,
        "competencia_numero": comp_numero,
        "sequencial_habilidade": seq_habilidade
    }

    return resultado