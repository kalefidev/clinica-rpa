import requests


class ErroAPI(Exception):
    def __init__(self, status, codigo, mensagem):
        super().__init__(mensagem)
        self.status, self.codigo, self.mensagem = status, codigo, mensagem


class ErroConexao(Exception):
    pass


class ClienteAPI:
    def __init__(self, base_url, api_key, timeout=10):
        self.base = base_url.rstrip("/")
        self.timeout = timeout
        self.s = requests.Session()
        self.s.headers["x-api-key"] = api_key

    def _req(self, metodo, caminho, **kw):
        try:
            r = self.s.request(metodo, self.base + caminho, timeout=self.timeout, **kw)
        except (requests.ConnectionError, requests.Timeout) as e:
            raise ErroConexao(str(e)) from e
        if not r.ok:
            try:
                erro = r.json()["erro"]
            except (ValueError, KeyError, TypeError):
                erro = {}
            raise ErroAPI(r.status_code, erro.get("codigo"), erro.get("mensagem") or f"HTTP {r.status_code}")
        return r.json()

    def listar_profissionais(self):
        return self._req("GET", "/profissionais")

    def buscar_ou_criar_paciente(self, nome, telefone):
        achados = self._req("GET", "/pacientes", params={"telefone": telefone})["dados"]
        if achados:
            return achados[0]["id"]
        return self._req("POST", "/pacientes", json={"nome": nome, "telefone": telefone})["id"]

    def criar_agendamento(self, paciente_id, profissional_id, inicio):
        return self._req("POST", "/agendamentos", json={
            "pacienteId": paciente_id, "profissionalId": profissional_id, "inicio": inicio})


def enviar(agendamentos, cliente):
    resultados = []
    for ag in agendamentos:
        item = {"linha": ag["linha"], "nome": ag["nome"], "status": "importado", "motivo": None}
        try:
            pid = cliente.buscar_ou_criar_paciente(ag["nome"], ag["telefone"])
            cliente.criar_agendamento(pid, ag["profissional_id"], ag["inicio"])
        except ErroAPI as e:
            item["status"] = "falhou"
            item["motivo"] = ("horário já ocupado (já importado?)"
                              if e.status == 409 and e.codigo == "CONFLITO_HORARIO" else e.mensagem)
        resultados.append(item)
    return resultados
