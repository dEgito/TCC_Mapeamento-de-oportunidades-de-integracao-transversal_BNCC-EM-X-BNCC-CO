import re
from transforms import limpar_descricao, decompor_codigo
from config import AREA

def parse_areas(conteudo):
    # Estrutura REGEX

    codigo_e_sigla = r'\((EM13((?:LGG|MAT|CNT|CHS))\d{3})\)' # Padrão de captura
    descricao = r'\s+(.*?)' # Captura o que vem depois do código

    # Cenários que indicam o fim da descrição
    proximo_codigo      = r'\n\s*\(EM13[A-Z]'
    proxima_competencia = r'\r?\nCOMPETÊNCIA ESPECÍFICA'
    proximo_cabecalho   = r'\r?\nHABILIDADES\n'
    quebra_pagina       = r'\.\n\n'
    ficha_tecnica       = r'\r?\nFICHA TÉCNICA'
    fim_texto           = r'\Z'
    base_nacional = r'\nBASE NACIONAL'
    ciencias_humanas = r'\nCIÊNCIAS HUMANAS'

    lookahead = f'(?={proximo_codigo}|{proxima_competencia}|{proximo_cabecalho}|{quebra_pagina}|{base_nacional}|{ciencias_humanas}|{ficha_tecnica}|{fim_texto})'
    # re.compile transforma o texto em um objeto regex = viabiliza busca

    padrao = re.compile(
        codigo_e_sigla + descricao + lookahead,
        re.DOTALL # Pega todas as linhas da descrição, mesmo com a quebra. Depois as quebras são tratadas.
    )

    visitados = set() # cria um conjunto de itens já vistos. O set não permite duplicata.
    registros = []

    # Percorre o texto inteiro com o findinter buscando o trecho que corresponde ao padrão definido, chamamos de match
    # Os groups são recortes do padrões encontrados

    for match in padrao.finditer(conteudo): 
        codigo = match.group(1) # Parêntese mais externo do parse: Código completo = EM13LGG101
        sigla = match.group(2) # Parêntese interno do parse: LGG

        if codigo in visitados:
            continue
        
        visitados.add(codigo)
        descricao_limpa = limpar_descricao(match.group(3)) # Group 3 = descrição da habilidade
        decomposicao = decompor_codigo(codigo)

        registro = {
            "codigo_habilidade": codigo, 
            "area_conhecimento": sigla, 
            "area_nome": AREA[sigla], 
            "descricao_habilidade": descricao_limpa, 
            "sub_area": None
        }

        registro.update(decomposicao)
        registros.append(registro)

    return registros

def parse_lp(conteudo):
    inicio_bloco = conteudo.find("TODOS OS CAMPOS DE ATUAÇÃO SOCIAL")
    fim_bloco = conteudo.find("MATEMÁTICA E SUAS TECNOLOGIAS")

    if inicio_bloco == -1 or fim_bloco == -1:
        raise ValueError("Marcadores do bloco LP não localizado.") # O arquivo pode estar incompleto

    bloco_lp = conteudo[inicio_bloco:fim_bloco]

    # Estrutura REGEX - LP
    codigo_lp = r'\((EM13LP\d{2})\)'
    descricao = r'\s+(.*?)' # Captura o que vem depois do código

    # Cenários que indicam o fim da descrição
    proximo_lp      = r'\s*\(EM13LP\d'
    todos_os_campos = r'\nTODOS OS CAMPOS'
    campo_da        = r'\nCAMPO DA'
    praticas        = r'\nPRÁTICAS'
    quebra_pagina   = r'\.\n\n'
    fim_texto       = r'\Z'
    campo_maiusculo  = r'\nCAMPO [A-ZÁÉÍÓÚ]'
    ensino_medio_lp  = r'\d{3}\sLINGUAGENS'

    lookahead_lp = f'(?={proximo_lp}|{todos_os_campos}|{campo_da}|{campo_maiusculo}|{ensino_medio_lp}|{quebra_pagina}|{fim_texto})'
    
    # re.compile transforma o texto em um objeto regex = viabiliza busca

    padrao_lp = re.compile(
        codigo_lp + descricao + lookahead_lp,
        re.DOTALL # Pega todas as linhas da descrição, mesmo com a quebra. Depois as quebras são tratadas.
    )

    visitados_lp = set()
    registros_lp = []

    for match in padrao_lp.finditer(bloco_lp):
        codigo = match.group(1)

        if codigo in visitados_lp:
            continue

        visitados_lp.add(codigo)
        descricao_limpa = limpar_descricao(match.group(2))
        decomposicao = decompor_codigo(codigo)

        registro = {
            "codigo_habilidade": codigo, 
            "area_conhecimento": "LP", 
            "area_nome": AREA["LP"], 
            "descricao_habilidade": descricao_limpa, 
            "sub_area": "Língua Portuguesa"
        }

        registro.update(decomposicao)
        registros_lp.append(registro)

    return registros_lp

