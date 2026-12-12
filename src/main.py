import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from enviar_api import ClienteAPI, ErroAPI, ErroConexao, enviar
from ler_pdf import ler_pdf
from ler_planilha import ler_planilha
from relatorio import montar_relatorio, salvar_relatorio
from validar import FUSO, normalizar_texto, validar

RAIZ = Path(__file__).resolve().parents[1]
PASTA_RELATORIOS = RAIZ / "relatorios"
LEITORES = {".xlsx": ler_planilha, ".pdf": ler_pdf}


def main(argv=None) -> int:
    load_dotenv(RAIZ / ".env")
    p = argparse.ArgumentParser(description="Importa agendamentos de xlsx/PDF para a API da clínica.")
    p.add_argument("--arquivo", required=True)
    p.add_argument("--api-url", default=os.getenv("API_URL"))
    p.add_argument("--dry-run", action="store_true", help="valida e relata sem enviar")
    a = p.parse_args(argv)

    arquivo = Path(a.arquivo)
    if not arquivo.is_file():
        print(f"Arquivo não encontrado: {arquivo}")
        return 2
    leitor = LEITORES.get(arquivo.suffix.lower())
    if not leitor:
        print(f"Extensão não suportada: {arquivo.suffix} (use .xlsx ou .pdf)")
        return 2
    if not a.api_url or not os.getenv("API_KEY"):
        print("Configure API_URL e API_KEY no .env")
        return 2

    cliente = ClienteAPI(a.api_url, os.environ["API_KEY"])
    try:
        profissionais = {normalizar_texto(x["nome"]): x for x in cliente.listar_profissionais()}
    except (ErroConexao, ErroAPI) as e:
        print(f"API inacessível: {e}")
        return 2

    registros = leitor(arquivo)
    agora = datetime.now(FUSO)
    validos, invalidos = [], []
    for r in registros:
        ag, motivo = validar(r, profissionais, agora)
        if ag:
            validos.append(ag)
        else:
            invalidos.append({"linha": r["linha"], "nome": r["nome"], "motivo": motivo})

    try:
        resultados = [] if a.dry_run else enviar(validos, cliente)
    except ErroConexao as e:
        print(f"API inacessível: {e}")
        return 2
    if a.dry_run:
        resultados = [{"linha": v["linha"], "nome": v["nome"], "status": "importado", "motivo": None}
                      for v in validos]

    texto = montar_relatorio(arquivo.name + (" (dry-run)" if a.dry_run else ""),
                             len(registros), invalidos, resultados, agora)
    caminho = salvar_relatorio(texto, PASTA_RELATORIOS, agora)
    print(texto + f"Relatório salvo em: {caminho}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
