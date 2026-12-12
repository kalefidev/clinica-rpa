from datetime import datetime
from pathlib import Path


def montar_relatorio(arquivo: str, total_lidos: int, invalidos: list, resultados: list, quando: datetime) -> str:
    falhas = [(i["linha"], i["nome"], i["motivo"]) for i in invalidos]
    falhas += [(r["linha"], r["nome"], r["motivo"]) for r in resultados if r["status"] == "falhou"]
    falhas.sort()
    importados = sum(r["status"] == "importado" for r in resultados)
    linhas = [
        f"Relatório de importação - {quando:%d/%m/%Y %H:%M}",
        f"Arquivo: {arquivo}",
        f"Lidos: {total_lidos}",
        f"Importados: {importados}",
        f"Falharam: {len(falhas)}",
    ]
    if falhas:
        linhas += ["", "Falhas:"] + [f"Linha {n} - {nome}: {motivo}" for n, nome, motivo in falhas]
    return "\n".join(linhas) + "\n"


def salvar_relatorio(texto: str, pasta: Path, quando: datetime) -> Path:
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / f"importacao-{quando:%Y-%m-%d_%H%M%S}.txt"
    caminho.write_text(texto, encoding="utf-8")
    return caminho
