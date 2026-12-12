from datetime import date

from gerar_exemplos import gerar_linhas

CABECALHO = ["Nome", "Telefone", "Data", "Hora", "Profissional"]


def test_cabecalho_e_quantidade():
    linhas = gerar_linhas(date(2026, 12, 9))
    assert len(linhas) == 13
    assert linhas[0] == CABECALHO


def test_primeira_linha_de_dados():
    linhas = gerar_linhas(date(2026, 12, 9))
    assert linhas[1][0] == "Maria Oliveira"
    assert linhas[1][2:] == ["14/12/2026", "09:00", "Dra. Ana Souza"]


def test_casos_invalidos_e_repetida():
    linhas = gerar_linhas(date(2026, 12, 9))
    assert linhas[7][1] == "90000-0007"
    assert linhas[8][4] == "Dr. Fulano"
    assert linhas[9][2] == "31/02/2027"
    assert linhas[10][2] == "08/12/2026"
    assert linhas[11][3] == "09:15"
    assert linhas[12] == linhas[1]