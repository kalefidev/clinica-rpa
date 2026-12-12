import re
import unicodedata
from datetime import datetime, timedelta, timezone

FUSO = timezone(timedelta(hours=-3))


def normalizar_texto(s: str) -> str:
    sem_acento = unicodedata.normalize("NFD", s or "")
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return " ".join(sem_acento.lower().split())


def validar(registro: dict, profissionais: dict, agora: datetime):
    nome = registro["nome"].strip()
    if not nome:
        return None, "nome vazio"
    telefone = re.sub(r"\D", "", registro["telefone"])
    if not re.fullmatch(r"[1-9]{2}9?\d{8}", telefone):
        return None, "telefone sem DDD ou inválido"
    try:
        data = datetime.strptime(registro["data"].strip(), "%d/%m/%Y")
    except ValueError:
        return None, "data inválida"
    try:
        hora = datetime.strptime(registro["hora"].strip(), "%H:%M")
    except ValueError:
        return None, "hora inválida"
    inicio = data.replace(hour=hora.hour, minute=hora.minute, tzinfo=FUSO)
    if inicio < agora:
        return None, "data no passado"
    prof = profissionais.get(normalizar_texto(registro["profissional"]))
    if not prof:
        return None, f"profissional não encontrado: {registro['profissional']}"
    return {
        "linha": registro["linha"], "nome": nome, "telefone": telefone,
        "inicio": inicio.isoformat(), "profissional_id": prof["id"],
        "profissional_nome": prof["nome"],
    }, None
