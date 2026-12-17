import base64
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import time
import unittest
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("read_prproj", Path(__file__).parents[1] / "read_prproj.py")
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def payload(text):
    data = text.encode("utf-8")
    return base64.b64encode(struct.pack("<I", len(data)) + data + b"\0").decode("ascii")


class CaptionTests(unittest.TestCase):
    def test_shared_payload_and_empty_reference_order(self):
        for text in ("【武陵城】", "室外白天晴朗", "外太空"):
            for empty_first in (False, True):
                with self.subTest(text=text, empty_first=empty_first):
                    root = ET.Element("Project")
                    inline = ET.Element("FormattedTextData", BinaryHash="shared")
                    inline.text = payload(text)
                    empty = ET.Element("FormattedTextData", BinaryHash="shared")
                    root.extend([empty, inline] if empty_first else [inline, empty])
                    item = ET.fromstring('<CaptionDataClipTrackItem><BlockVector><BlockVectorItem ObjectRef="block"/></BlockVector></CaptionDataClipTrackItem>')
                    block = ET.fromstring('<Block><FormattedTextData BinaryHash="shared"/></Block>')
                    self.assertEqual(reader.caption_text(item, {"block": block}, reader.formatted_text_payloads(root)), text)

    def test_inline_payload_keeps_precedence(self):
        item = ET.fromstring('<Item><BlockVector><BlockVectorItem ObjectRef="b"/></BlockVector></Item>')
        block = ET.Element("Block")
        ET.SubElement(block, "FormattedTextData", BinaryHash="h").text = payload("原有字幕")
        self.assertEqual(reader.caption_text(item, {"b": block}, {"h": payload("其他字幕")}), "原有字幕")

    def test_unresolved_reference_stays_empty(self):
        item = ET.fromstring('<Item><BlockVector><BlockVectorItem ObjectRef="b"/></BlockVector></Item>')
        block = ET.fromstring('<Block><FormattedTextData BinaryHash="missing"/></Block>')
        self.assertEqual(reader.caption_text(item, {"b": block}, {}), "")


class WatchdogTests(unittest.TestCase):
    def test_timeout_kills_worker_and_discards_partial_output(self):
        with tempfile.TemporaryDirectory() as folder:
            marker = Path(folder) / "worker-survived"
            command = [sys.executable, "-c", "import pathlib,sys,time; print('partial',flush=True); time.sleep(0.6); pathlib.Path(sys.argv[1]).write_text('alive')", str(marker)]
            stdout, stderr = io.StringIO(), io.StringIO()
            started = time.perf_counter()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = reader.run_guarded(command, 0.15)
            self.assertEqual(result, 124)
            self.assertLess(time.perf_counter() - started, 1.5)
            self.assertEqual(stdout.getvalue(), "")
            self.assertEqual(json.loads(stderr.getvalue())["error"], "timeout")
            time.sleep(0.65)
            self.assertFalse(marker.exists(), "worker must actually be killed")

    def test_timeout_cannot_exceed_twenty_seconds(self):
        for value in ("0", "-1", "20.1", "nan", "inf"):
            with self.subTest(value=value), self.assertRaises(Exception):
                reader.timeout_seconds(value)


if __name__ == "__main__":
    unittest.main()
