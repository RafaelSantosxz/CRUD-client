# Customer Registry | Cadastro de Clientes

**Python CLI · CRUD · Data validation · JSON persistence · Reporting**

[Case study / Portfólio (PDF, português)](Portfolio_Rafael_Santos_Cadastro_Clientes.pdf) · [Technical validation / Validação](TESTES.md)

![Illustrative report with four synthetic records](demo_report.png)

## Overview

An independent learning project that demonstrates the lifecycle of structured customer records: create, read/search, update and delete (CRUD), followed by a simple aggregate report on age groups and active status.

- **Original:** [main.py](main.py), preserved as the first learning exercise.
- **Portfolio edition (v2):** [app.py](app.py), a separate implementation refined with AI assistance, tested against local synthetic records. It adds stable IDs, resilient input validation, safe local JSON writes, read-only demo mode and a dedicated report.
- No external data, real customers, measured business outcomes or production deployment are claimed.

## Run locally

Requires Python **3.10+**, no third-party dependencies.

```bash
python app.py --demo
python app.py
python -m unittest -v test_app
```

On Windows, use `py -3` instead of `python` if necessary. The first command prints a fictional, read-only report without creating a file. The second opens an interactive menu in Portuguese. The third runs the 15 automated tests.

By default, v2 stores JSON under `~/.crud-client/clientes-v2.json` (outside the repository). You can specify a separate local file with `--data`. Never publish a customer database or commit actual personal records. The original program uses a different schema; v2 deliberately refuses legacy files rather than overwriting them.

## Demo and quality

| Metric | Synthetic demo only |
| --- | ---: |
| Fictional records | 4 |
| Adults | 3 |
| Minors | 1 |
| Active | 3 |
| Inactive | 1 |

Data validation and persistence are separate from the CLI. IDs are stored with an increasing counter; age classification is derived rather than duplicated. Tests include a subprocess-driven CLI flow, deletion confirmation, report calculation, persistence, invalid fields and refusal to overwrite corrupt or legacy files.

This is a local single-user educational prototype, not a CRM deployment. It does not provide authentication, encryption at rest, concurrency control or production privacy controls.

---

## Português

### Objetivo

Praticar o ciclo de vida de registros estruturados: cadastro, consulta por nome, alteração e exclusão (CRUD), com relatório agregado de maiores/menores de idade e clientes ativos/inativos. O projeto demonstra lógica de programação, organização de dados, validação de entradas, persistência em JSON e testes.

A versão inicial [main.py](main.py) foi preservada. A edição de portfólio [app.py](app.py) foi aprimorada com assistência de IA e inclui validação de entradas, identificação por ID estável, alteração persistida, confirmação de exclusão, classificação derivada da idade e relatório independente. A demonstração é fictícia.

### Como executar

Com Python 3.10 ou superior, rode `python app.py --demo` para visualizar quatro clientes fictícios, sem gravar arquivos. O comando `python app.py` abre o menu interativo. Execute `python -m unittest -v test_app` para repetir os 15 testes. Nenhuma dependência externa é necessária.

O JSON da versão v2 fica em uma pasta pessoal fora do repositório por padrão. Não coloque dados reais no GitHub. A versão v2 não altera o formato antigo e recusa arquivos legados ou inválidos. Consulte [TESTES.md](TESTES.md) para a comparação com a versão inicial e os testes realizados.

### Limitações

Projeto educacional para uso local de uma pessoa por vez, sem autenticação, criptografia em repouso, integração com bancos externos ou mecanismos de segurança de produção. Nenhum ganho comercial foi medido.

**Autor:** Rafael Santos · [LinkedIn](https://www.linkedin.com/in/rafael-santos-3a7257371/)
