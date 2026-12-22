import pytest
from transforms import limpar_descricao, decompor_codigo

def test_hifen_quebra_linha():
    assert limpar_descricao("conhecimen-\ntos") == "conhecimentos", \
        "Deve reunir palavras divididas por hífen de quebra de linha"

def test_soft_hyphen_u0002():
    assert limpar_descricao("produ\u0002ção") == "produção", \
        "Deve remover soft hyphen U+0002"

def test_soft_hyphen_u00ad():
    assert limpar_descricao("produ\u00adção") == "produção", \
        "Deve remover soft hyphen U+00AD"

def test_cabecalho_pagina():
    assert limpar_descricao("coletivos.\n525\nMATEMÁTICA E SUAS TECNOLOGIAS\nque envolvem") == \
        "coletivos. que envolvem", \
        "Deve remover número de página e título de seção em maiúsculas"

def test_ensino_medio_residual():
    assert limpar_descricao("vida pessoal e coletiva. ENSINO MÉDIO") == \
        "vida pessoal e coletiva.", \
        "Deve remover ENSINO MÉDIO residual no final da descrição"

def test_base_nacional_meio():
    assert limpar_descricao("em diferentes tempos. BASE NACIONAL COMUM CURRICULAR que envolvem") == \
        "em diferentes tempos. que envolvem", \
        "Deve remover cabeçalho BASE NACIONAL COMUM CURRICULAR no meio do texto"

def test_comum_curricular_final():
    assert limpar_descricao("intervenção social. COMUM CURRICULAR") == \
        "intervenção social.", \
        "Deve remover COMUM CURRICULAR residual no final da descrição"

def test_nota_rodape_simples():
    assert limpar_descricao("escola e de 2, classe") == \
        "escola e de classe", \
        "Deve remover referência de nota de rodapé simples no meio da frase"

def test_nota_rodape_multipla():
    assert limpar_descricao("escola e de 1, 2, 3\nclasse") == \
        "escola e de classe", \
        "Deve remover sequência de referências de notas de rodapé seguidas de quebra de linha"

def test_numero_pagina_final():
    assert limpar_descricao("em diferentes tempos. 561") == \
        "em diferentes tempos.", \
        "Deve remover número de página solto no final da descrição"

def test_cabecalho_lp():
    assert limpar_descricao("crítico da língua. 498 LINGUAGENS E SUAS TECNOLOGIAS – LÍNGUA PORTUGUESA") == \
        "crítico da língua.", \
        "Deve remover cabeçalho de seção LP após número de página"

def test_campo_final():
    assert limpar_descricao("entre outros. CAMPO ARTÍSTICO-LITERÁRIO") == \
        "entre outros.", \
        "Deve remover marcador de campo no final da descrição"

def test_espacos_duplos():
    assert limpar_descricao("texto  com   espaços") == \
        "texto com espaços", \
        "Deve normalizar múltiplos espaços consecutivos"

def test_decompor_area_competencia_1():
    assert decompor_codigo("EM13LGG101") == \
        {'etapa': 'EM', 'competencia_numero': 1, 'sequencial_habilidade': 1}, \
        "Deve decompor corretamente código de área com competência 1 e sequencial 01"

def test_decompor_area_competencia_3():
    assert decompor_codigo("EM13MAT302") == \
        {'etapa': 'EM', 'competencia_numero': 3, 'sequencial_habilidade': 2}, \
        "Deve decompor corretamente código de área com competência 3 e sequencial 02"

def test_decompor_lp_sequencial_simples():
    assert decompor_codigo("EM13LP01") == \
        {'etapa': 'EM', 'competencia_numero': None, 'sequencial_habilidade': 1}, \
        "Deve retornar competencia_numero None para códigos LP"

def test_decompor_lp_sequencial_alto():
    assert decompor_codigo("EM13LP53") == \
        {'etapa': 'EM', 'competencia_numero': None, 'sequencial_habilidade': 53}, \
        "Deve decompor corretamente o último código LP"

def test_etapa_sempre_em():
    assert decompor_codigo("EM13LGG101")['etapa'] == "EM"
    assert decompor_codigo("EM13MAT302")['etapa'] == "EM"
    assert decompor_codigo("EM13LP01")['etapa'] == "EM"