"""CRUD de clientes, versão de estudo v2. Python 3.10+; biblioteca padrão."""
import argparse
import json
import math
import os
from pathlib import Path
import tempfile


class DataError(ValueError):
    """Dados armazenados inválidos; não devem ser sobrescritos."""


def valid_fields(nome, idade, altura, ativo):
    if not isinstance(nome, str) or not any(c.isalpha() for c in nome.strip()):
        raise ValueError("Nome deve conter letras.")
    if type(idade) is not int or not 1 <= idade <= 120:
        raise ValueError("Idade deve ser um inteiro de 1 a 120.")
    if type(altura) not in (int, float) or not math.isfinite(altura) or not 0 < altura <= 3:
        raise ValueError("Altura deve estar entre 0 e 3 metros (excluindo zero).")
    if type(ativo) is not bool:
        raise ValueError("Status deve ser ativo (s) ou inativo (n).")
    return {"nome": nome.strip(), "idade": idade, "altura": float(altura), "ativo": ativo}


def classificacao(idade):
    return "maior de idade" if idade >= 18 else "menor de idade"


def resumo(clientes):
    total = len(clientes)
    maiores = sum(c["idade"] >= 18 for c in clientes)
    ativos = sum(c["ativo"] for c in clientes)
    return {"total": total, "maiores": maiores, "menores": total - maiores,
            "ativos": ativos, "inativos": total - ativos}


class Cadastro:
    def __init__(self, path):
        self.path = Path(path)
        self.state = {"next_id": 1, "clientes": []}
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                if not isinstance(data, dict) or set(data) != {"next_id", "clientes"}:
                    raise ValueError("Formato não corresponde à versão v2.")
                if type(data["next_id"]) is not int or data["next_id"] < 1:
                    raise ValueError("Contador de ID inválido.")
                if not isinstance(data["clientes"], list):
                    raise ValueError("A lista de clientes é inválida.")
                ids = set()
                for row in data["clientes"]:
                    if not isinstance(row, dict) or set(row) != {"id", "nome", "idade", "altura", "ativo"}:
                        raise ValueError("Registro fora do esquema v2.")
                    cid = row["id"]
                    if type(cid) is not int or not 1 <= cid < data["next_id"] or cid in ids:
                        raise ValueError("ID inválido ou duplicado.")
                    ids.add(cid)
                    valid_fields(row["nome"], row["idade"], row["altura"], row["ativo"])
                self.state = data
            except (UnicodeError, ValueError) as exc:
                raise DataError("Arquivo inválido/legado; preserve-o e escolha um arquivo v2 diferente.") from exc

    @property
    def clientes(self):
        return self.state["clientes"]

    def _save(self, state):
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        tmp = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                             prefix=".crud-", suffix=".tmp", delete=False) as f:
                tmp = Path(f.name)
                json.dump(state, f, ensure_ascii=False, indent=2, allow_nan=False)
                f.write("\n")
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.path)
            self.state = state
        finally:
            if tmp is not None and tmp.exists():
                tmp.unlink()

    def create(self, nome, idade, altura, ativo):
        row = {"id": self.state["next_id"], **valid_fields(nome, idade, altura, ativo)}
        self._save({"next_id": row["id"] + 1, "clientes": [*self.clientes, row]})
        return row.copy()

    def get(self, cid):
        return next((row.copy() for row in self.clientes if row["id"] == cid), None)

    def search(self, termo):
        termo = termo.strip().casefold()
        if not termo:
            raise ValueError("Digite um termo de busca.")
        return [row.copy() for row in self.clientes if termo in row["nome"].casefold()]

    def update(self, cid, nome, idade, altura, ativo):
        if self.get(cid) is None:
            raise KeyError("ID não encontrado.")
        row = {"id": cid, **valid_fields(nome, idade, altura, ativo)}
        self._save({**self.state, "clientes": [row if c["id"] == cid else c for c in self.clientes]})
        return row.copy()

    def delete(self, cid):
        if self.get(cid) is None:
            raise KeyError("ID não encontrado.")
        self._save({**self.state, "clientes": [c for c in self.clientes if c["id"] != cid]})


def show(row):
    print(f'ID {row["id"]} | {row["nome"]} | {row["idade"]} anos | '
          f'{row["altura"]:.2f} m | {classificacao(row["idade"])} | '
          f'{"ativo" if row["ativo"] else "inativo"}')


def show_report(clientes):
    m = resumo(clientes)
    print(f'Total: {m["total"]} | Maiores: {m["maiores"]} | Menores: {m["menores"]} | '
          f'Ativos: {m["ativos"]} | Inativos: {m["inativos"]}')


def ask(prompt, parser, check, message):
    while True:
        try:
            value = parser(input(prompt).strip())
            if not check(value):
                raise ValueError(message)
            return value
        except ValueError:
            print(message)


def fields(existing=None):
    def get(label, parser, check, msg, key):
        previous = existing[key] if existing else None
        suffix = f" [{previous}; Enter mantém]" if existing else ""
        def parse(raw):
            return previous if existing and raw == "" else parser(raw)
        return ask(label + suffix + ": ", parse, check, msg)
    nome = get("Nome", str, lambda s: any(c.isalpha() for c in s), "Informe um nome com letras.", "nome")
    idade = get("Idade", int, lambda i: 1 <= i <= 120, "Informe um inteiro de 1 a 120.", "idade")
    altura = get("Altura (m)", lambda s: float(s.replace(",", ".")),
                 lambda h: math.isfinite(h) and 0 < h <= 3, "Informe altura > 0 e <= 3.", "altura")
    ativo = get("Ativo? (s/n)", str.lower, lambda s: s in ("s", "n", True, False),
                "Digite s ou n.", "ativo")
    return nome, idade, altura, ativo if type(ativo) is bool else ativo == "s"


def run_cli(cadastro):
    while True:
        print("\n1 Cadastrar | 2 Listar | 3 Buscar | 4 Excluir | 5 Alterar | 6 Relatório | 7 Sair")
        opcao = ask("Opção: ", int, lambda v: 1 <= v <= 7, "Escolha uma opção de 1 a 7.")
        if opcao == 1:
            row = cadastro.create(*fields())
            print(f'Cadastro realizado: ID {row["id"]}.')
        elif opcao == 2:
            if not cadastro.clientes:
                print("Não há clientes cadastrados.")
            for row in cadastro.clientes:
                show(row)
        elif opcao == 3:
            termo = ask("Nome ou parte do nome: ", str, bool, "Informe um termo de busca.")
            found = cadastro.search(termo)
            if not found:
                print("Nenhum cliente encontrado.")
            for row in found:
                show(row)
        elif opcao in (4, 5):
            cid = ask("ID: ", int, lambda n: n > 0, "Informe um ID inteiro positivo.")
            row = cadastro.get(cid)
            if row is None:
                print("ID não encontrado.")
                continue
            show(row)
            if opcao == 4:
                ok = ask("Confirma exclusão? (s/n): ", str.lower, lambda s: s in ("s", "n"), "Digite s ou n.")
                if ok == "s":
                    cadastro.delete(cid)
                    print("Cadastro excluído.")
                else:
                    print("Exclusão cancelada.")
            else:
                cadastro.update(cid, *fields(row))
                print("Cadastro alterado.")
        elif opcao == 6:
            show_report(cadastro.clientes)
        else:
            print("Até logo!")
            return


def demo():
    # Apenas dados explicitamente fictícios, em memória: não altera qualquer arquivo.
    rows = [
        {"id": 1, "nome": "Exemplo A", "idade": 28, "altura": 1.70, "ativo": True},
        {"id": 2, "nome": "Exemplo B", "idade": 17, "altura": 1.65, "ativo": True},
        {"id": 3, "nome": "Exemplo C", "idade": 42, "altura": 1.80, "ativo": False},
        {"id": 4, "nome": "Exemplo D", "idade": 23, "altura": 1.72, "ativo": True},
    ]
    print("DEMONSTRAÇÃO — dados fictícios, somente leitura")
    for row in rows:
        show(row)
    show_report(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path.home() / ".crud-client" / "clientes-v2.json",
                        help="Arquivo JSON v2 local (fora do repositório por padrão).")
    parser.add_argument("--demo", action="store_true", help="Exibe 4 registros fictícios sem gravar nada.")
    args = parser.parse_args(argv)
    if args.demo:
        demo()
        return 0
    try:
        run_cli(Cadastro(args.data))
    except (EOFError, KeyboardInterrupt):
        print("\nSessão encerrada.")
    except (OSError, DataError) as exc:
        print(f"Erro de armazenamento: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
