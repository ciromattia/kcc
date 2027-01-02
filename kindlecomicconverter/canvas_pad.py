"""Decide when a page is pasted onto the device canvas (#1576)."""


def should_pad_to_canvas(opt):
    """Return whether a resized page is pasted onto the device canvas.

    CBZ and PDF already do this unless white borders are forced. EPUB and MOBI
    keep their own height unless ``--pad`` is set, so mixed page heights stay
    the default.
    """
    if getattr(opt, "pad", False):
        return True
    return opt.format in ("CBZ", "PDF") and not opt.white_borders
