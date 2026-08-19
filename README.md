# FlowLens AI

O **FlowLens AI** transforma registros de execução de automações em indicadores de
confiabilidade e desempenho. O projeto nasceu como um MVP de portfólio para demonstrar, em um
problema realista, processamento de dados, automação, qualidade de software e integração futura
com inteligência artificial.

## O que já funciona

- Upload de arquivos `.csv` e `.xlsx` pela interface web.
- Validação de estrutura, tipos, status e linhas inválidas.
- Pipeline de limpeza e transformação com Pandas.
- Indicadores gerais e detalhados por automação.
- Identificação da automação mais utilizada e da mais crítica.
- Resumo determinístico baseado exclusivamente em métricas calculadas.
- API documentada automaticamente pelo FastAPI.
- Testes automatizados e pipeline de CI no GitHub Actions.
- Execução local ou com Docker.

> A versão 0.1 ainda não envia dados a um modelo generativo. A base analítica vem primeiro para
> garantir que a futura IA interprete fatos calculados, em vez de inventar métricas.

## Pipeline atual

```mermaid
flowchart LR
    A[CSV ou XLSX] --> B[Validação]
    B --> C[Limpeza]
    C --> D[Métricas]
    D --> E[Insights]
    E --> F[Dashboard]
```

## Tecnologias

- Python 3.11+
- FastAPI
- Pandas
- Pydantic
- HTML, CSS e JavaScript
- Pytest e Ruff
- Docker
- GitHub Actions

## Executar localmente

Crie e ative um ambiente virtual:

```bash
python -m venv .venv
```

No Windows/PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Instale as dependências e execute a aplicação:

```bash
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Acesse:

- Interface: <http://localhost:8000>
- Documentação da API: <http://localhost:8000/docs>
- Health check: <http://localhost:8000/health>

Também é possível usar Docker:

```bash
docker compose up --build
```

## Contrato do arquivo

| Coluna | Tipo esperado | Exemplo | Obrigatória |
| --- | --- | --- | --- |
| `automation_name` | Texto | `Cadastro de Funcionários` | Sim |
| `executed_by` | Texto | `ana.silva` | Sim |
| `executed_at` | Data/hora | `2026-08-11T08:05:00-03:00` | Sim |
| `duration_seconds` | Número não negativo | `42.8` | Sim |
| `status` | Sucesso ou erro | `success` | Sim |
| `error_message` | Texto | `CPF ausente` | Não |

Os status aceitos são `success`, `sucesso`, `ok`, `completed`, `error`, `erro`, `falha` e
`failed`. Um arquivo de exemplo está em [`sample_data/executions.csv`](sample_data/executions.csv).

## Executar qualidade e testes

```bash
ruff check .
pytest -q
```

O workflow em `.github/workflows/ci.yml` executa esses dois comandos automaticamente em pushes
para a branch `main` e em pull requests.

## Próximas versões

- **0.2 — Persistência:** PostgreSQL, histórico de uploads e comparações entre períodos.
- **0.3 — IA:** provedor intercambiável para resumo executivo e classificação de mensagens de
  erro, recebendo somente agregados e dados sanitizados.
- **0.4 — Automação:** processamento agendado de uma pasta de entrada e geração de relatório.
- **0.5 — Produção:** autenticação, observabilidade, deploy e demonstração pública.

## Decisões técnicas importantes

1. **Validação antes da análise:** a pipeline rejeita dados inconsistentes e informa as linhas
   problemáticas.
2. **Métrica antes da IA:** cálculos críticos permanecem determinísticos e testáveis.
3. **Limite de upload:** arquivos recebidos pela API são limitados a 5 MB no MVP.
4. **Interface desacoplada:** o front-end consome um endpoint versionado (`/api/v1/analyses`).

