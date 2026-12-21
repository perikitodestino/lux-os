"""Exercise the documentation checks on small Git working trees."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[2] / "tools/check_docs.py"
HEADER = "# Documento\n\n**Alcance.** Tema.\n**Estado.** Vigente.\n\n"
MARKER = "<!-- Inventario de documentos y recursos de referencia -->\n"
ROW = "- [Documento](docs/page.md) — Explicación.\n"


class DocumentChecks(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        (self.root / "tools").mkdir()
        shutil.copyfile(SCRIPT, self.root / "tools/check_docs.py")
        (self.root / "docs").mkdir()
        self.index = self.root / "docs/README.md"
        self.page = self.root / "docs/page.md"
        self.catalogue = self.root / "llms.txt"
        self.write_index("[Página](page.md)")
        self.write_page("## Conversación · 20 de diciembre\n<a id=\"seguimiento\"></a>\n")
        self.base = ("[Consulta](docs/page.md#seguimiento)\n" + MARKER
                     + "- [Mapa](llms.txt) — Catálogo.\n"
                     + "- [Índice](docs/README.md) — Guía.\n")
        self.write_catalogue(ROW)

    def write_index(self, contents):
        self.index.write_text(HEADER + contents, encoding="utf-8")

    def write_page(self, contents):
        self.page.write_text(HEADER + contents, encoding="utf-8")

    def write_catalogue(self, entries):
        self.catalogue.write_text(self.base + entries, encoding="utf-8")

    def run_check(self, *expected):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "tools/check_docs.py"],
            cwd=self.root, capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, int(bool(expected)), result.stdout + result.stderr)
        for error in expected:
            self.assertIn(error, result.stdout)

    def test_explicit_and_encoded_fragments_duplicate_headings_and_optional_backup(self):
        self.write_index("[Página](page.md#conversaci%C3%B3n--20-de-diciembre)")
        self.write_page("## Conversación · 20 de diciembre\n<a id='seguimiento'></a>\n"
                        "## Dato\n## Dato\n[Segundo](#dato-1) [Externo](https://example.org/#foo)")
        self.write_catalogue(ROW + "- Local `backups/optional/backup.json` — Opcional.\n")
        self.run_check()

    def test_changed_anchor_breaks_links_in_page_and_map(self):
        self.write_page("## Nuevo\n[Antiguo](#antiguo)\n")
        self.run_check("missing fragment #antiguo", "missing fragment #seguimiento")

    def test_untracked_document_needs_row_even_if_linked_in_intro(self):
        self.write_catalogue("")
        self.run_check("missing catalogue entry docs/page.md")

    def test_duplicate_row_and_absent_description(self):
        self.write_catalogue(ROW + ROW + "- [Índice](docs/README.md)\n")
        self.run_check("duplicate catalogue entry docs/page.md", "malformed catalogue entry")

    def test_removed_resource_and_missing_manifest(self):
        (self.root / "robot.service").write_text("[Service]", encoding="utf-8")
        self.write_catalogue(ROW + "- [Borrado](old.md) — Histórico.\n")
        self.run_check("missing old.md", "missing catalogue entry robot.service")

    def test_do_not_silently_drop_marker_or_index(self):
        self.catalogue.write_text(ROW, encoding="utf-8")
        self.index.unlink()
        self.run_check("inventory marker", "missing index docs/README.md")

    def test_anchors_and_links_in_code_are_not_evidence(self):
        self.write_page("```python\n## Falso\n[Enlace](wrong.md)\n```\n"
                        "~~~\n<a id='seguimiento'></a>\n~~~\n"
                        "`[Enlace](wrong.md)`\n[Ir](#falso)\n")
        self.run_check("missing fragment #falso", "missing fragment #seguimiento")
        self.write_page("<a id='seguimiento'></a>\n```\n[Enlace](wrong.md)\n```\n"
                        "`[Enlace](wrong.md)`\n")
        self.run_check()

    def test_escape_and_unindexed_experiment(self):
        self.write_index("[Página](page.md)\n[Fuera](../../secret.md)")
        self.write_page("<a id='seguimiento'></a>\n")
        (self.root / "docs/experiments").mkdir()
        (self.root / "docs/experiments/new.md").write_text(HEADER, encoding="utf-8")
        self.run_check("outside repo", "missing index docs/experiments/README.md")

    def test_only_real_index_links_count_and_headers_still_apply(self):
        self.write_index("`[Página](page.md)`")
        self.page.write_text("# Incompleto\n", encoding="utf-8")
        self.run_check("missing topic or status", "not listed in docs/README.md")

    def test_ignored_private_material_is_out_of_scope(self):
        (self.root / ".gitignore").write_text("backups/\n", encoding="utf-8")
        (self.root / "backups").mkdir()
        (self.root / "backups/backup.json").write_text("{}", encoding="utf-8")
        self.write_catalogue(ROW + "- [Ignorados](.gitignore) — Reglas.\n")
        self.run_check()


if __name__ == "__main__":
    unittest.main()
