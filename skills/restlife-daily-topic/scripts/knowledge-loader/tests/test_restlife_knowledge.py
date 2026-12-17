import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import restlife_knowledge as knowledge


class KnowledgeLoaderTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.runtime = self.root / "local" / "runtime.json"
        self.receipt = self.root / "local" / "knowledge-load.json"
        self.kb = self.root / "kb"

    def tearDown(self):
        self.temporary.cleanup()

    def _write_runtime(self, kb_root=None):
        self.runtime.parent.mkdir(parents=True, exist_ok=True)
        self.runtime.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "kb_root": str(kb_root if kb_root is not None else self.kb),
                }
            ),
            encoding="utf-8",
        )

    def _write_stage(self, stage, omit=()):
        for relative in knowledge.STAGE_FILES[stage]:
            if relative in omit:
                continue
            path = self.kb / Path(*relative.split("/"))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"# {relative}\n完整正文\n", encoding="utf-8")

    def test_runtime_is_created_atomically_when_missing(self):
        with mock.patch.object(knowledge.os, "replace", wraps=os.replace) as replace:
            path, created = knowledge.ensure_runtime_config(self.runtime)
        self.assertTrue(created)
        self.assertEqual(path, self.runtime)
        self.assertEqual(
            json.loads(path.read_text(encoding="utf-8")),
            {"schema_version": 1, "kb_root": knowledge.DEFAULT_KB_ROOT},
        )
        self.assertGreaterEqual(replace.call_count, 1)
        self.assertEqual(list(path.parent.glob("*.tmp")), [])

    def test_stage_one_success_loads_every_required_file(self):
        self._write_runtime()
        self._write_stage(1)
        receipt, contents = knowledge.load_stage(1, self.runtime, self.receipt)
        self.assertEqual(receipt["status"], "success")
        self.assertEqual(set(contents), set(knowledge.STAGE_FILES[1]))
        self.assertEqual(len(receipt["loaded_files"]), 3)

    def test_stage_two_success_loads_every_required_file(self):
        self._write_runtime()
        self._write_stage(2)
        receipt, contents = knowledge.load_stage(2, self.runtime, self.receipt)
        self.assertEqual(receipt["status"], "success")
        self.assertEqual(set(contents), set(knowledge.STAGE_FILES[2]))

    def test_partial_has_loaded_and_failed_files(self):
        missing = knowledge.STAGE_FILES[1][1]
        self._write_runtime()
        self._write_stage(1, omit=(missing,))
        receipt, _ = knowledge.load_stage(1, self.runtime, self.receipt)
        self.assertEqual(receipt["status"], "partial")
        self.assertIn(missing, receipt["missing_files"])
        self.assertEqual(len(receipt["loaded_files"]), 2)
        self.assertTrue(receipt["failed_files"])

    def test_failed_when_no_required_file_can_be_read(self):
        self._write_runtime(self.root / "missing-kb")
        receipt, contents = knowledge.load_stage(2, self.runtime, self.receipt)
        self.assertEqual(receipt["status"], "failed")
        self.assertEqual(contents, {})
        self.assertEqual(len(receipt["failed_files"]), 3)

    def test_receipt_is_atomic_valid_json_and_contains_no_body_or_key(self):
        self._write_runtime()
        self._write_stage(1)
        marker = "正文不应写进回执 SECRET_API_KEY_MARKER"
        first = self.kb / Path(*knowledge.STAGE_FILES[1][0].split("/"))
        first.write_text(marker, encoding="utf-8")
        with mock.patch.object(knowledge.os, "replace", wraps=os.replace) as replace:
            receipt, _ = knowledge.load_stage(1, self.runtime, self.receipt)
        persisted = self.receipt.read_text(encoding="utf-8")
        self.assertEqual(json.loads(persisted), receipt)
        self.assertNotIn(marker, persisted)
        self.assertNotIn("API_KEY", persisted)
        self.assertGreaterEqual(replace.call_count, 1)
        self.assertEqual(list(self.receipt.parent.glob("*.tmp")), [])

    def test_emit_part_outputs_complete_selected_file_and_receipt(self):
        self._write_runtime()
        self._write_stage(1)
        receipt, contents = knowledge.load_stage(1, self.runtime, self.receipt)
        output = io.StringIO()
        knowledge.emit_stage(receipt, contents, 2, output)
        rendered = output.getvalue()
        selected = knowledge.STAGE_FILES[1][1]
        self.assertIn(f"BEGIN RESTLIFE KB {selected}", rendered)
        self.assertIn("完整正文", rendered)
        self.assertNotIn(f"BEGIN RESTLIFE KB {knowledge.STAGE_FILES[1][0]}", rendered)

    def test_malformed_runtime_records_failed_without_fallback(self):
        self.runtime.parent.mkdir(parents=True, exist_ok=True)
        self.runtime.write_text("{not json", encoding="utf-8")
        receipt, contents = knowledge.load_stage(1, self.runtime, self.receipt)
        self.assertEqual(receipt["status"], "failed")
        self.assertFalse(receipt["fallback_used"])
        self.assertEqual(contents, {})


if __name__ == "__main__":
    unittest.main()
