"""The spread dialog keeps its state apart from the words it shows (#1476)."""
import os
import sys
import types
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def _install_qt_stub():
    qtcore = types.ModuleType("PySide6.QtCore")

    class Qt:
        class Key:
            Key_Left = 1
            Key_Right = 2
            Key_Space = 3
            Key_Return = 4
            Key_Enter = 5

    qtcore.Qt = Qt

    qtgui = types.ModuleType("PySide6.QtGui")

    class QKeyEvent:
        def __init__(self, key):
            self._key = key

        def key(self):
            return self._key

    class QPixmap:
        def __init__(self, path):
            self.path = path

        def scaledToHeight(self, _height):
            return self

    qtgui.QKeyEvent = QKeyEvent
    qtgui.QPixmap = QPixmap

    widgets = types.ModuleType("PySide6.QtWidgets")

    class QHBoxLayout:
        def addWidget(self, _widget):
            pass

    class QLabel:
        def __init__(self, text=""):
            self._text = text

        def setText(self, text):
            self._text = text

        def text(self):
            return self._text

        def setPixmap(self, _pixmap):
            pass

    class QDialog:
        def __init__(self):
            pass

        def setWindowTitle(self, _title):
            pass

        def setLayout(self, _layout):
            pass

        def tr(self, text):
            return "TR:" + text

        def accept(self):
            self.accepted = True

        def keyReleaseEvent(self, _event):
            pass

    widgets.QHBoxLayout = QHBoxLayout
    widgets.QLabel = QLabel
    widgets.QDialog = QDialog

    pyside = types.ModuleType("PySide6")
    pyside.QtCore = qtcore
    pyside.QtGui = qtgui
    pyside.QtWidgets = widgets
    sys.modules["PySide6"] = pyside
    sys.modules["PySide6.QtCore"] = qtcore
    sys.modules["PySide6.QtGui"] = qtgui
    sys.modules["PySide6.QtWidgets"] = widgets


_install_qt_stub()

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QKeyEvent  # noqa: E402
from kindlecomicconverter.KCC_spread_label import LabelSpreadsDialog  # noqa: E402


class SpreadLabelTest(unittest.TestCase):
    def dialog(self, spreads=None):
        return LabelSpreadsDialog(100, ["a.png", "b.png", "c.png"], list(spreads or []))

    def press(self, dialog, key):
        dialog.keyReleaseEvent(QKeyEvent(key))

    def test_words_are_translated_but_space_reads_the_flag(self):
        dialog = self.dialog()
        self.assertFalse(dialog.is_spread)
        self.assertEqual(dialog.label2.text(), "TR:not a spread")

        self.press(dialog, Qt.Key.Key_Space)
        self.assertTrue(dialog.is_spread)
        self.assertEqual(dialog.spreads, ["a.png"])
        self.assertEqual(dialog.label2.text(), "TR:spread")

        self.press(dialog, Qt.Key.Key_Space)
        self.assertFalse(dialog.is_spread)
        self.assertEqual(dialog.spreads, [])

    def test_arrows_follow_the_list_not_the_label(self):
        dialog = self.dialog(["b.png"])
        self.press(dialog, Qt.Key.Key_Right)
        self.assertEqual(dialog.index, 1)
        self.assertTrue(dialog.is_spread)
        self.press(dialog, Qt.Key.Key_Right)
        self.assertFalse(dialog.is_spread)
        self.press(dialog, Qt.Key.Key_Left)
        self.assertTrue(dialog.is_spread)

    def test_enter_accepts(self):
        dialog = self.dialog()
        self.press(dialog, Qt.Key.Key_Return)
        self.assertTrue(dialog.accepted)


if __name__ == "__main__":
    unittest.main()
