import pdfplumber

CAMPOS = ("nome", "telefone", "data", "hora", "profissional")


def ler_pdf(caminho) -> list[dict]:
    registros = []
    n = 2
    with pdfplumber.open(caminho) as pdf:
        for pagina in pdf.pages:
            for tabela in pagina.extract_tables():
                for linha in tabela:
                    valores = [(c or "").strip() for c in linha[:5]]
                    if not any(valores) or valores[0].lower() == "nome":
                        continue
                    registros.append({"linha": n, **dict(zip(CAMPOS, valores))})
                    n += 1
    return registros
