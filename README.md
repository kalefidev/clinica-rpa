# clinica-rpa

Projeto de demonstração: robô em Python que lê agendamentos de uma planilha `.xlsx` ou de um PDF, valida cada linha, envia para a API do [clinica-api](https://github.com/kalefidev/clinica-api) (criando o paciente quando precisa) e gera um relatório. Clínica e dados fictícios.

## Stack
Python 3.12 · openpyxl · pdfplumber · requests · python-dotenv · pytest, responses e fpdf2 nos testes.

## Como rodar
```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env        # preencha API_URL e API_KEY
.venv\Scripts\python.exe scripts/gerar_exemplos.py
.venv\Scripts\python.exe src/main.py --arquivo exemplos/agendamentos.xlsx
```
- `--dry-run`: valida e gera o relatório sem enviar nada à API.
- `--api-url`: troca a URL do `.env`.
- Testes: `.venv\Scripts\python.exe -m pytest -q`.

## Entrada
Planilha ou PDF com 1ª linha de cabeçalho e estas colunas, nesta ordem:

| Nome | Telefone | Data | Hora | Profissional |
|---|---|---|---|---|
| Ana Lima | (11) 90000-0001 | 20/12/2026 | 09:00 | Dra. Ana Souza |

Data `dd/mm/aaaa` e hora `HH:MM`. Telefone com ou sem máscara, mas com DDD. O nome do profissional ignora caixa e acento.

## Saída
Um resumo no terminal e o arquivo `relatorios/importacao-AAAA-MM-DD_HHMMSS.txt`. Exemplo real (dados fictícios), na 1ª execução dos arquivos de exemplo:

```text
Relatório de importação - 12/12/2026 13:38
Arquivo: agendamentos.xlsx
Lidos: 12
Importados: 6
Falharam: 6

Falhas:
Linha 8 - Carlos Dias: telefone sem DDD ou inválido
Linha 9 - Fernanda Lima: profissional não encontrado: Dr. Fulano
Linha 10 - Gustavo Rocha: data inválida
Linha 11 - Helena Prado: data no passado
Linha 12 - Igor Martins: Horário fora da agenda do profissional
Linha 13 - Maria Oliveira: horário já ocupado (já importado?)
```

Código de saída: `0` = execução concluída (mesmo com linhas que falharam); `2` = erro fatal (arquivo inexistente, extensão não suportada, API inacessível).

## Agendamento diário
Rodar o mesmo arquivo de novo não duplica nada: o paciente é reaproveitado pelo telefone e o agendamento repetido vira "horário já ocupado" no relatório.

**Windows** (Agendador de Tarefas, todo dia às 07:00; use caminhos absolutos):
```powershell
schtasks /Create /SC DAILY /ST 07:00 /TN "clinica-rpa" /TR "\"C:\caminho\clinica-rpa\.venv\Scripts\python.exe\" \"C:\caminho\clinica-rpa\src\main.py\" --arquivo \"C:\caminho\clinica-rpa\exemplos\agendamentos.xlsx\""
```
**Linux** (cron):
```text
0 7 * * * cd /caminho/clinica-rpa && .venv/bin/python src/main.py --arquivo exemplos/agendamentos.xlsx >> rpa.log 2>&1
```

## Arquitetura
Pipeline linear ler → validar → enviar → relatar. Detalhes e decisões em [docs/arquitetura.md](docs/arquitetura.md).

## Ligação com o clinica-api
O robô usa a API do [clinica-api](https://github.com/kalefidev/clinica-api): lista profissionais, busca ou cria o paciente por telefone e cria o agendamento. Escritas exigem o header `x-api-key` (`API_KEY` do `.env`).
