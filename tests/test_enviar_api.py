import pytest
import requests
import responses

from enviar_api import ClienteAPI, ErroAPI, ErroConexao, enviar

URL = "http://api.test"


@pytest.fixture
def cliente():
    return ClienteAPI(URL, "chave")


@responses.activate
def test_paciente_existente_nao_faz_post(cliente):
    responses.get(f"{URL}/pacientes", json={"dados": [{"id": "p1"}]})
    assert cliente.buscar_ou_criar_paciente("Maria", "11900000001") == "p1"
    assert [c.request.method for c in responses.calls] == ["GET"]
    assert "telefone=11900000001" in responses.calls[0].request.url


@responses.activate
def test_paciente_novo_cria_com_api_key(cliente):
    responses.get(f"{URL}/pacientes", json={"dados": []})
    responses.post(f"{URL}/pacientes", json={"id": "novo"}, status=201)
    assert cliente.buscar_ou_criar_paciente("Maria", "11900000001") == "novo"
    assert responses.calls[1].request.headers["x-api-key"] == "chave"


@responses.activate
def test_conflito_vira_erro_api(cliente):
    responses.post(f"{URL}/agendamentos", status=409,
                   json={"erro": {"codigo": "CONFLITO_HORARIO", "mensagem": "ocupado"}})
    with pytest.raises(ErroAPI) as e:
        cliente.criar_agendamento("p", "pr", "2026-12-14T09:00:00-03:00")
    assert e.value.codigo == "CONFLITO_HORARIO" and e.value.status == 409


@responses.activate
def test_conexao(cliente):
    responses.get(f"{URL}/profissionais", body=requests.ConnectionError())
    with pytest.raises(ErroConexao):
        cliente.listar_profissionais()
    responses.replace(responses.GET, f"{URL}/profissionais", body=requests.Timeout())
    with pytest.raises(ErroConexao):
        cliente.listar_profissionais()


def _ag(linha):
    return {"linha": linha, "nome": f"N{linha}", "telefone": "11900000001",
            "inicio": "2026-12-14T09:00:00-03:00", "profissional_id": "pr"}


@responses.activate
def test_enviar_segue_apos_falha(cliente):
    responses.get(f"{URL}/pacientes", json={"dados": [{"id": "p1"}]})
    responses.post(f"{URL}/agendamentos", status=409,
                   json={"erro": {"codigo": "CONFLITO_HORARIO", "mensagem": "x"}})
    responses.post(f"{URL}/agendamentos", json={"id": "a"}, status=201)
    r = enviar([_ag(2), _ag(3)], cliente)
    assert [i["status"] for i in r] == ["falhou", "importado"]
    assert r[0]["motivo"] == "horário já ocupado (já importado?)"


@responses.activate
def test_enviar_usa_mensagem_da_api(cliente):
    responses.get(f"{URL}/pacientes", json={"dados": [{"id": "p1"}]})
    responses.post(f"{URL}/agendamentos", status=422,
                   json={"erro": {"codigo": "VALIDACAO", "mensagem": "fora do expediente"}})
    assert enviar([_ag(2)], cliente)[0]["motivo"] == "fora do expediente"
