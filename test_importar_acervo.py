from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from importar_acervo import import_documents
from respostas import answer


class ImportTextTest(unittest.TestCase):
    def test_wrapped_lines_are_kept_in_one_passage(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "manual.txt"
            path.write_text("Use o identificador\nna primeira linha.\n\nOutro tema.")
            _, index = import_documents([path])
            self.assertEqual(len(index.passages), 2)
            self.assertEqual(index.passages[0][0]["text"], "Use o identificador na primeira linha.")

    def test_markdown_preserves_paragraph_and_structural_boundaries(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "manual.md"
            path.write_text(
                "# Entregas\n"
                "Solicitar entrega expressa aos sábados\n"
                "exige cadastro com antecedência de quinze dias.\n"
                "## Outros prazos\n"
                "- Prazo regular: três dias úteis.\n"
                "- Prazo estendido: oito dias.\n"
                "```txt\n"
                "linha de código 1\n"
                "linha de código 2\n"
                "```\n",
                encoding="utf-8",
            )
            docs, index = import_documents([path])
            self.assertIn("## Outros prazos\n- Prazo regular", docs[0]["text"])
            self.assertIn("linha de código 1\nlinha de código 2", docs[0]["text"])
            result = answer(index, "entrega expressa sábados cadastro antecedência quinze", 0)
            self.assertEqual(result["status"], "citacao")
            self.assertEqual(
                result["citacao"],
                "Solicitar entrega expressa aos sábados exige cadastro com antecedência de quinze dias.",
            )
