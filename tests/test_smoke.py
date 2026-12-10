import unittest
from pathlib import Path

import minic


class PackageImportTest(unittest.TestCase):
    def test_imports_local_minic_package(self):
        project_root = Path(__file__).resolve().parents[1]
        expected_path = project_root / "minic" / "__init__.py"

        self.assertEqual(Path(minic.__file__).resolve(), expected_path)