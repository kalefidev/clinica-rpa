# Arquitetura

```mermaid
flowchart LR
    X[planilha .xlsx] --> LP[ler_planilha]
    P[PDF] --> LD[ler_pdf]
    LP --> V[validar]
    LD --> V
    V -->|válidos| E[enviar_api / ClienteAPI]
    V -->|inválidos| R[relatorio]
    E -->|HTTP + x-api-key| API[(clinica-api)]
    E -->|resultados| R
    R --> T[relatorios/importacao-AAAA-MM-DD_HHMMSS.txt]
```

## Decisões
- **Um módulo por passo** (ler → validar → enviar → relatar): cada um é testado isolado; `main.py` só liga as peças.
- **Registro bruto igual nos dois leitores**: planilha e PDF devolvem os mesmos campos em texto; quem normaliza é o `validar.py`.
- **Normalização**: nomes de profissional são comparados sem acento, sem diferença de caixa e com espaços colapsados; telefone vira só dígitos e exige DDD.
- **Idempotência pela API**: o paciente é reaproveitado pelo telefone e um agendamento repetido volta 409 (conflito de horário), que vira "horário já ocupado (já importado?)" no relatório. Rodar o mesmo arquivo todo dia não duplica nada.
- **Falha de uma linha não para o lote**: cada linha inválida ou recusada entra no relatório e o robô segue.
- **Códigos de saída**: 0 = execução concluída (mesmo com linhas que falharam); 2 = erro fatal (arquivo inexistente, extensão não suportada, API inacessível).
- **Caminhos pela raiz do projeto**: `.env` e `relatorios/` são resolvidos a partir do arquivo, não do diretório atual, porque o Agendador de Tarefas do Windows roda em `C:\Windows\System32`.
- **Fuso fixo UTC−03:00**, igual ao clinica-api.
