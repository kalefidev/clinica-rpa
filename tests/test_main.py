from datetime import datetime

import pytest
import requests
import responses

import main as m

URL = "http://api.test"
PROFS = [{"id": "pr1", "nome": "Dra. Ana Souza"}]


class _Relogio(datetime):
    """Relógio fixo: a planilha de teste tem datas fixas, que não podem virar passado."""

    @classmethod
    def now(cls, tz=None):
        return datetime(2026, 12, 9, 10, 0, tzinfo=tz)


@pytest.fixture(autouse=True)
def _ambiente(tmp_path, monkeypatch):
    monkeypatch.setattr(m, "datetime", _Relogio)
    monkeypatch.setattr(m, "PASTA_RELATORIOS", tmp_path / "rel")
    monkeypatch.setenv("API_KEY", "k")
    monkeypatch.setenv("API_URL", URL)


def _args(arq, *extra):
    return ["--arquivo", str(arq), "--api-url", URL, *extra]


@responses.activate
def test_execucao_normal(xlsx, tmp_path, capsys):
    responses.get(f"{URL}/profissionais", json=PROFS)
    responses.get(f"{URL}/pacientes", json={"dados": [{"id": "p1"}]})
    responses.post(f"{URL}/agendamentos", json={"id": "a"}, status=201)
    assert m.main(_args(xlsx)) == 0
    assert len(list((tmp_path / "rel").glob("importacao-*.txt"))) == 1
    assert "Importados: 1" in capsys.readouterr().out


@responses.activate
def test_api_fora_do_ar(xlsx, capsys):
    responses.get(f"{URL}/profissionais", body=requests.ConnectionError())
    assert m.main(_args(xlsx)) == 2
    assert "API inacessível" in capsys.readouterr().out


def test_arquivo_inexistente(tmp_path):
    assert m.main(_args(tmp_path / "nao.xlsx")) == 2


def test_extensao_nao_suportada(tmp_path):
    f = tmp_path / "a.csv"
    f.write_text("x")
    assert m.main(_args(f)) == 2


@responses.activate
def test_dry_run_nao_posta(xlsx):
    responses.get(f"{URL}/profissionais", json=PROFS)
    assert m.main(_args(xlsx, "--dry-run")) == 0
    assert all(c.request.method == "GET" for c in responses.calls)
