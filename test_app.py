import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from app import Cadastro, DataError, classificacao, resumo

APP = Path(__file__).resolve().with_name("app.py")


class TestCadastro(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "teste.json"
        self.c = Cadastro(self.path)

    def test_first_launch_without_file(self):
        self.assertEqual(self.c.clientes, [])
        self.assertFalse(self.path.exists())

    def test_create_and_reload(self):
        row = self.c.create("Exemplo A", 18, 1.7, True)
        self.assertEqual(row["id"], 1)
        self.assertEqual(Cadastro(self.path).get(1), row)

    def test_id_not_reused_after_delete(self):
        self.c.create("Exemplo A", 18, 1.7, True)
        self.c.create("Exemplo B", 40, 1.8, False)
        self.c.delete(2)
        row = Cadastro(self.path).create("Exemplo C", 17, 1.6, True)
        self.assertEqual(row["id"], 3)

    def test_search_casefold_and_partial(self):
        self.c.create("EXEMPLO A", 18, 1.7, True)
        self.c.create("exemplo B", 20, 1.8, True)
        self.assertEqual(len(self.c.search("eXeMpLo")), 2)
        self.assertEqual(self.c.search("xyz"), [])

    def test_update_persists_age_status_and_classification(self):
        self.c.create("Exemplo A", 17, 1.7, False)
        self.c.update(1, "Exemplo A revisado", 18, 1.71, True)
        row = Cadastro(self.path).get(1)
        self.assertEqual(row["idade"], 18)
        self.assertTrue(row["ativo"])
        self.assertEqual(classificacao(row["idade"]), "maior de idade")

    def test_delete_persists(self):
        self.c.create("Exemplo A", 18, 1.7, True)
        self.c.delete(1)
        self.assertIsNone(Cadastro(self.path).get(1))

    def test_unknown_id(self):
        with self.assertRaises(KeyError):
            self.c.delete(42)
        with self.assertRaises(KeyError):
            self.c.update(42, "Exemplo", 18, 1.7, True)

    def test_invalid_fields_rejected(self):
        for fields in [("", 18, 1.7, True), ("123", 18, 1.7, True),
                       ("Exemplo", 0, 1.7, True), ("Exemplo", 121, 1.7, True),
                       ("Exemplo", 18, float("nan"), True), ("Exemplo", 18, 3.1, True),
                       ("Exemplo", 18, 1.7, "s")]:
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.c.create(*fields)
        self.assertEqual(self.c.clientes, [])

    def test_corrupt_file_preserved(self):
        original = b"{invalido"
        self.path.write_bytes(original)
        with self.assertRaises(DataError):
            Cadastro(self.path)
        self.assertEqual(self.path.read_bytes(), original)

    def test_legacy_file_preserved(self):
        original = b'[{"id":1,"nome":"Exemplo"}]'
        self.path.write_bytes(original)
        with self.assertRaises(DataError):
            Cadastro(self.path)
        self.assertEqual(self.path.read_bytes(), original)

    def test_duplicate_ids_rejected(self):
        row = {"id": 1, "nome": "Exemplo", "idade": 18, "altura": 1.7, "ativo": True}
        self.path.write_text(json.dumps({"next_id": 2, "clientes": [row, row]}), encoding="utf-8")
        with self.assertRaises(DataError):
            Cadastro(self.path)

    def test_report_empty_and_boundary(self):
        self.assertEqual(resumo([]), dict(total=0, maiores=0, menores=0, ativos=0, inativos=0))
        self.c.create("Exemplo Maior", 18, 1.7, True)
        self.c.create("Exemplo Menor", 17, 1.6, False)
        self.assertEqual(resumo(self.c.clientes), dict(total=2, maiores=1, menores=1, ativos=1, inativos=1))


class TestCLI(unittest.TestCase):
    def test_cli_full_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "teste.json"
            # Menu e campos inválidos, cadastro, edição, relatório, exclusão cancelada e efetiva.
            inputs = "\n".join(["abc", "1", "123", "Exemplo A", "abc", "17", "nan", "1,70",
               "?", "s", "2", "3", "exem", "5", "1", "", "18", "", "n", "6", "4", "1", "n",
               "4", "1", "s", "6", "7", ""])
            result = subprocess.run([sys.executable, str(APP), "--data", str(path)], input=inputs,
                                    capture_output=True, encoding="utf-8", timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            for s in ["Cadastro realizado", "Exemplo A", "Cadastro alterado", "Maiores: 1",
                      "Inativos: 1", "Exclusão cancelada", "Cadastro excluído", "Total: 0"]:
                self.assertIn(s, result.stdout)
            self.assertEqual(Cadastro(path).clientes, [])

    def test_demo_never_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "teste.json"
            result = subprocess.run([sys.executable, str(APP), "--demo", "--data", str(path)],
                                    capture_output=True, encoding="utf-8", timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("dados fictícios", result.stdout)
            self.assertIn("Total: 4 | Maiores: 3 | Menores: 1 | Ativos: 3 | Inativos: 1", result.stdout)
            self.assertFalse(path.exists())

    def test_cli_refuses_corrupt_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "teste.json"
            path.write_text("invalido", encoding="utf-8")
            result = subprocess.run([sys.executable, str(APP), "--data", str(path)],
                                    capture_output=True, encoding="utf-8", timeout=10)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Erro de armazenamento", result.stdout)
            self.assertEqual(path.read_text(), "invalido")


if __name__ == "__main__":
    unittest.main()
