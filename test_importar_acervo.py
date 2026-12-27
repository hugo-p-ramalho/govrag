from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from importar_acervo import import_documents


class ImportTextTest(unittest.TestCase):
    def test_wrapped_lines_are_kept_in_one_passage(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "manual.txt"
            path.write_text("Use o identificador\nna primeira linha.\n\nOutro tema.")
            _, index = import_documents([path])
            self.assertEqual(len(index.passages), 2)
            self.assertEqual(index.passages[0][0]["text"], "Use o identificador na primeira linha.")
