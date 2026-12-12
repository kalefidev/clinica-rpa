"""Gera exemplos/agendamentos.xlsx e .pdf com datas futuras (dados fictícios)."""
from datetime import date, timedelta
from pathlib import Path

from fpdf import FPDF
from openpyxl import Workbook

PASTA = Path(__file__).resolve().parents[1] / "exemplos"
CABECALHO = ["Nome", "Telefone", "Data", "Hora", "Profissional"]
ANA, BRUNO, CARLA = "Dra. Ana Souza", "Dr. Bruno Lima", "Dra. Carla Mendes"
SEG, TER, QUA, QUI, SEX = range(5)


def _proximo(hoje: date, dia_semana: int) -> str:
    d = hoje + timedelta(days=1)
    while d.weekday() != dia_semana:
        d += timedelta(days=1)
    return d.strftime("%d/%m/%Y")


def gerar_linhas(hoje: date) -> list[list[str]]:
    p = lambda dia: _proximo(hoje, dia)  # noqa: E731
    ontem = (hoje - timedelta(days=1)).strftime("%d/%m/%Y")
    primeira = ["Maria Oliveira", "(11) 90000-0001", p(SEG), "09:00", ANA]
    return [
        CABECALHO,
        primeira,
        ["João Pereira", "(21) 90000-0002", p(SEG), "09:30", ANA],
        ["Lucas Almeida", "31900000003", p(QUA), "10:00", BRUNO],
        ["Paula Ramos", "(11) 90000-0004", p(SEX), "08:30", BRUNO],
        ["Rafael Costa", "11900000005", p(TER), "14:00", CARLA],
        ["Beatriz Nunes", "(11) 90000-0006", p(QUI), "15:00", CARLA],
        ["Carlos Dias", "90000-0007", p(SEG), "11:00", ANA],
        ["Fernanda Lima", "11900000008", p(SEG), "10:00", "Dr. Fulano"],
        ["Gustavo Rocha", "11900000009", f"31/02/{hoje.year + 1}", "09:00", ANA],
        ["Helena Prado", "11900000010", ontem, "09:00", ANA],
        ["Igor Martins", "11900000011", p(SEG), "09:15", ANA],
        list(primeira),
    ]


def gravar_xlsx(linhas: list[list[str]], caminho: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Agendamentos"
    for linha in linhas:
        ws.append(linha)  # tudo texto: Data e Hora não viram datetime
    for col, largura in zip("ABCDE", (22, 18, 12, 8, 20)):
        ws.column_dimensions[col].width = largura
    wb.save(caminho)


def gravar_pdf(linhas: list[list[str]], caminho: Path) -> None:
    pdf = FPDF()  # A4, margens de 10 mm
    pdf.add_page()
    pdf.set_font("Helvetica", size=10)
    with pdf.table(col_widths=(45, 38, 28, 18, 50)) as tabela:
        for linha in linhas:
            tabela.row(linha)
    pdf.output(str(caminho))


def main() -> None:
    PASTA.mkdir(exist_ok=True)
    linhas = gerar_linhas(date.today())
    gravar_xlsx(linhas, PASTA / "agendamentos.xlsx")
    gravar_pdf(linhas, PASTA / "agendamentos.pdf")
    print(f"Gerados {len(linhas) - 1} agendamentos em {PASTA}")


if __name__ == "__main__":
    main()