# Validação técnica | Technical validation

## Escopo

Edição de portfólio v2 (`app.py`), desenvolvida com assistência de IA e revisão em Python 3.12.16. Apenas arquivos temporários e registros fictícios foram usados em testes. O código inicial `main.py` não foi alterado.

## Diagnóstico da versão inicial

Os seguintes cenários foram reproduzidos em cópias isoladas do código original:

| Cenário | Comportamento inicial | V2 |
| --- | --- | --- |
| Primeira execução, sem JSON | FileNotFoundError | Lista vazia; grava somente após operação |
| Maior no formulário inicial, menor no cadastro | Classificação gravada como maior | Classificação calculada a partir da idade atual |
| Opção 6 | Não apresenta relatório | Relatório separado: total, maiores, menores, ativos/inativos |
| Novo cadastro após lacuna de ID | ID duplicado com `len(clientes) + 1` | Contador persistido, ID não reutilizado |
| Alteração de idade | Alteração em memória não gravada | Alteração persistida e reapresentada após reabertura |

Outras melhorias revisadas no código: o menu e os campos tratam entradas inválidas, a busca aceita parte do nome sem diferenciar maiúsculas/minúsculas, alterações/exclusões identificam o cliente por ID, exclusão exige confirmação, e JSON inválido ou legado é recusado sem sobrescrita. O armazenamento usa arquivo temporário e substituição do original após gravação bem-sucedida.

## Repetição

```bash
python -m unittest -v test_app
python app.py --demo
```

**Resultado observado: 15 de 15 testes passaram (Python 3.12.16).**

| Grupo | Testes |
| --- | ---: |
| Cadastro: inicialização, inclusão e reabertura, ID não reciclado, busca, alteração, exclusão, ID inexistente, campos inválidos, dados ilegíveis, legado, ID duplicado e relatório | 12 |
| CLI: ciclo completo por subprocesso com entradas inválidas, cancelamento e exclusão; demonstração sem escrita; recusa de arquivo corrompido | 3 |
| Total | 15 |

Saída real do modo de demonstração:

```text
DEMONSTRAÇÃO — dados fictícios, somente leitura
ID 1 | Exemplo A | 28 anos | 1.70 m | maior de idade | ativo
ID 2 | Exemplo B | 17 anos | 1.65 m | menor de idade | ativo
ID 3 | Exemplo C | 42 anos | 1.80 m | maior de idade | inativo
ID 4 | Exemplo D | 23 anos | 1.72 m | maior de idade | ativo
Total: 4 | Maiores: 3 | Menores: 1 | Ativos: 3 | Inativos: 1
```

## Restrições

O relatório é apenas um exemplo de quatro registros fictícios, não uma amostra comercial. Não há teste de múltiplos usuários concorrentes, segurança em produção, infraestrutura ou impacto de negócio. Proteja dados pessoais e não use este protótipo como sistema real sem controles apropriados.
