"""The centre notch shrinks a label that is wider than its widest badge (70% of the
poster, less padding) until it fits, instead of drawing it past both ends; a label
that fits keeps the size the notch height gives it."""
import unittest
from unittest import mock

from PIL import Image, ImageDraw

import awards

# A large badge with a large font, so long labels overflow without the fit.
KW = dict(sash_type="info", size_ratio_w=1.60, size_ratio_h=1.35, notch_style="frosted",
          notch_inset=0.0, notch_pad_ratio=0.80, font_size_ratio=0.55)


def _drawn(label, **kw):
    """(ink width, badge width, font size) of the label the frosted notch draws, at 1x."""
    seen = []
    real = awards._notch_label_layer_1x

    def spy(text, size_ss, ss, w, h, ink):
        font = awards._notch_font_at(awards.fonts.label_path(), awards.fonts.shaping(), size_ss)
        box = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), text, font=font)
        seen.append(((box[2] - box[0]) / ss, w, size_ss / ss))
        return real(text, size_ss, ss, w, h, ink)

    with mock.patch.object(awards, "_notch_label_layer_1x", spy):
        awards.draw_award_badge(Image.new("RGBA", (500, 750), (40, 44, 52, 255)), label, **kw)
    return seen[-1]


class NotchLabelFitTests(unittest.TestCase):
    def test_long_labels_fit_inside_the_badge(self):
        for label in ("Nos Cinemas 16 Dez", "Final de Temporada", "Lançamento Digital 16 Dez", "In Cinemas Dec 16"):
            with self.subTest(label=label):
                text_w, badge_w, _ = _drawn(label, **KW)
                self.assertLessEqual(badge_w, 350)
                self.assertLess(text_w, badge_w, f"{label!r} is drawn past the badge")

    def test_short_label_keeps_its_size(self):
        _, _, _, font_size_ss = awards._notch_heights(750, KW["size_ratio_h"], KW["font_size_ratio"], KW["notch_pad_ratio"])
        _, _, drawn_size = _drawn("#1 Hoje", **KW)
        self.assertAlmostEqual(drawn_size, font_size_ss / 3, places=3)

    def test_defaults_unchanged_for_a_label_that_fits(self):
        _, _, _, font_size_ss = awards._notch_heights(750, 1.0, 0.43, 1.0)
        _, _, drawn_size = _drawn("Oscar Winner")
        self.assertAlmostEqual(drawn_size, font_size_ss / 3, places=3)


if __name__ == "__main__":
    unittest.main()
