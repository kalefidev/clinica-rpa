from datetime import date, datetime, time

from openpyxl import load_workbook

CAMPOS = ("nome", "telefone", "data", "hora", "profissional")


def _texto(v) -> str:
    if isinstance(v, (datetime, date)):
        return v.strftime("%d/%m/%Y")
    if isinstance(v, time):
        return v.strftime("%H:%M")
    return "" if v is None else str(v).strip()


def ler_planilha(caminho) -> list[dict]:
    wb = load_workbook(caminho, read_only=True, data_only=True)
    registros = []
    for n, linha in enumerate(wb.active.iter_rows(min_row=2, max_col=5, values_only=True), start=2):
        valores = [_texto(v) for v in linha]
        if any(valores):
            registros.append({"linha": n, **dict(zip(CAMPOS, valores))})
    wb.close()
    return registros
