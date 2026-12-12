from pathlib import Path

from ler_planilha import ler_planilha

EXEMPLOS = Path(__file__).resolve().parents[1] / "exemplos"


def test_le_registros_e_pula_linhas_vazias(xlsx):
    registros = ler_planilha(xlsx)
    assert len(registros) == 2
    assert registros[0] == {
        "linha": 2, "nome": "Maria", "telefone": "(11) 90000-0001",
        "data": "14/12/2026", "hora": "09:00", "profissional": "Dra. Ana Souza",
    }
    assert registros[1]["linha"] == 3 and registros[1]["data"] == "15/12/2026"


def test_le_exemplo():
    assert len(ler_planilha(EXEMPLOS / "agendamentos.xlsx")) == 12
