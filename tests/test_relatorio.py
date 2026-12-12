from datetime import datetime

from relatorio import montar_relatorio, salvar_relatorio

QUANDO = datetime(2026, 12, 9, 10, 0)


def test_montar():
    invalidos = [{"linha": n, "nome": f"I{n}", "motivo": "data inválida"} for n in range(2, 6)]
    resultados = [{"linha": n, "nome": f"O{n}", "status": "importado", "motivo": None} for n in range(6, 12)]
    resultados += [{"linha": n, "nome": f"F{n}", "status": "falhou", "motivo": "horário já ocupado (já importado?)"}
                   for n in (12, 13)]
    t = montar_relatorio("agendamentos.xlsx", 12, invalidos, resultados, QUANDO)
    assert "Lidos: 12" in t and "Importados: 6" in t and "Falharam: 6" in t
    assert "Linha 2 - I2: data inválida" in t
    assert "Linha 13 - F13: horário já ocupado (já importado?)" in t
    assert "Linha 6 -" not in t


def test_salvar(tmp_path):
    p = salvar_relatorio("x", tmp_path, QUANDO)
    assert p.name == "importacao-2026-12-09_100000.txt" and p.read_text(encoding="utf-8") == "x"
