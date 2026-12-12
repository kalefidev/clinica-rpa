from pathlib import Path

from ler_pdf import ler_pdf
from ler_planilha import ler_planilha

EXEMPLOS = Path(__file__).resolve().parents[1] / "exemplos"


def test_pdf_igual_a_planilha():
    pdf = ler_pdf(EXEMPLOS / "agendamentos.pdf")
    assert len(pdf) == 12
    assert pdf == ler_planilha(EXEMPLOS / "agendamentos.xlsx")
