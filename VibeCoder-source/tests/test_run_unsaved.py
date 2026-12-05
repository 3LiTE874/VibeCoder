"""Run starts an untitled buffer without opening Save As."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class _Tabs:
    def indexOf(self, _tab) -> int:
        return -1


class _Status:
    def showMessage(self, *_args) -> None:
        return None


class _Host:
    def __init__(self) -> None:
        self._tabs = _Tabs()

    def statusBar(self) -> _Status:
        return _Status()

    def _save_tab(self, tab):
        from vibecoder.main_window import MainWindow

        return MainWindow._save_tab(self, tab)


class UnsavedRunTests(unittest.TestCase):
    def setUp(self) -> None:
        from PyQt6.QtWidgets import QApplication

        self._app = QApplication.instance() or QApplication([])

    def test_untitled_buffer_uses_a_scratch_file(self) -> None:
        from vibecoder.editor_tab import EditorTab
        from vibecoder.main_window import MainWindow

        tab = EditorTab()
        tab.editor.set_language("python")
        tab.editor.setText('print("hearts")\n')
        self.assertIsNone(tab.file_path)

        path = MainWindow._prepare_run_path(_Host(), tab)

        self.assertIsNotNone(path)
        assert path is not None
        self.assertEqual(path.suffix, ".py")
        self.assertEqual(path.read_text(encoding="utf-8"), 'print("hearts")\n')
        self.assertIsNone(tab.file_path)
        self.assertTrue(tab.modified)
        path.unlink(missing_ok=True)

    def test_named_file_still_saves_in_place(self) -> None:
        from vibecoder.editor_tab import EditorTab
        from vibecoder.main_window import MainWindow

        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "hearts.py"
            target.write_text("print(1)\n", encoding="utf-8")
            tab = EditorTab(str(target))
            tab.editor.setText("print(2)\n")
            self.assertTrue(tab.modified)

            path = MainWindow._prepare_run_path(_Host(), tab)

            self.assertEqual(path, target)
            self.assertEqual(target.read_text(encoding="utf-8"), "print(2)\n")
            self.assertFalse(tab.modified)


if __name__ == "__main__":
    unittest.main()
