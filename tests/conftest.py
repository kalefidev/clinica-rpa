from datetime import datetime, time

import pytest
from openpyxl import Workbook


@pytest.fixture
def xlsx(tmp_path):
    wb = Workbook()
    ws = wb.active
    ws.append(["Nome", "Telefone", "Data", "Hora", "Profissional"])
    ws.append(["Maria", "(11) 90000-0001", datetime(2026, 12, 14), time(9, 0), "Dra. Ana Souza"])
    ws.append(["João", "21900000002", "15/12/2026", "09:30", "Dr. Bruno Lima"])
    ws.append([None] * 5)
    ws.append([None] * 5)
    caminho = tmp_path / "ag.xlsx"
    wb.save(caminho)
    return caminho
