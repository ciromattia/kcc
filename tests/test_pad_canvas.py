"""EPUB pages keep their own height unless --pad is set (#1576)."""
from types import SimpleNamespace

from kindlecomicconverter.canvas_pad import should_pad_to_canvas


def _opt(**values):
    base = {"format": "EPUB", "pad": False, "white_borders": False}
    base.update(values)
    return SimpleNamespace(**base)


def test_epub_is_not_padded_by_default():
    assert should_pad_to_canvas(_opt()) is False


def test_pad_flag_pads_epub_and_mobi():
    assert should_pad_to_canvas(_opt(pad=True)) is True
    assert should_pad_to_canvas(_opt(format="MOBI", pad=True)) is True


def test_cbz_and_pdf_keep_padding_unless_white_borders():
    assert should_pad_to_canvas(_opt(format="CBZ")) is True
    assert should_pad_to_canvas(_opt(format="PDF")) is True
    assert should_pad_to_canvas(_opt(format="CBZ", white_borders=True)) is False
    assert should_pad_to_canvas(_opt(format="PDF", white_borders=True, pad=True)) is True
