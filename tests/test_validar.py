from datetime import datetime, timedelta, timezone

import pytest

from validar import normalizar_texto, validar

FUSO = timezone(timedelta(hours=-3))
AGORA = datetime(2026, 12, 9, 10, 0, tzinfo=FUSO)
PROFS = {"dra. ana souza": {"id": "p1", "nome": "Dra. Ana Souza"}}
BASE = {"linha": 2, "nome": "Maria", "telefone": "(11) 90000-0001",
        "data": "14/12/2026", "hora": "09:00", "profissional": "DRA. ANA SOUZA"}


def test_normalizar_texto():
    assert normalizar_texto("  Dra. Âna   Souza ") == "dra. ana souza"


def test_valido():
    ag, motivo = validar(BASE, PROFS, AGORA)
    assert motivo is None
    assert ag["inicio"] == "2026-12-14T09:00:00-03:00"
    assert ag["telefone"] == "11900000001"
    assert ag["profissional_id"] == "p1" and ag["profissional_nome"] == "Dra. Ana Souza"
    assert ag["linha"] == 2 and ag["nome"] == "Maria"


@pytest.mark.parametrize("campo,valor,motivo", [
    ("telefone", "90000-0001", "telefone sem DDD ou inválido"),
    ("data", "31/02/2027", "data inválida"),
    ("hora", "25:00", "hora inválida"),
    ("data", "08/12/2026", "data no passado"),
    ("profissional", "Dr. Fulano", "profissional não encontrado: Dr. Fulano"),
    ("nome", "", "nome vazio"),
])
def test_motivos(campo, valor, motivo):
    ag, m = validar({**BASE, campo: valor}, PROFS, AGORA)
    assert ag is None and m == motivo
