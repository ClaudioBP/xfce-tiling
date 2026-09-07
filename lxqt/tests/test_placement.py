"""Colocación del popup: nunca parcialmente fuera, y monitor izquierdo."""

import unittest

from lxqt_tiling.placement import choose_workarea, clamp_to_workarea, place

# Dos monitores lado a lado, con panel superior de 28 px en el izquierdo.
LEFT = (0, 28, 1920, 1052)
RIGHT = (1920, 0, 1920, 1080)
TWO = [LEFT, RIGHT]

# Monitores apilados en vertical.
TOP = (0, 0, 1920, 1080)
BOTTOM = (0, 1080, 1920, 1080)
STACK = [TOP, BOTTOM]

POPUP = (600, 400)


class ChooseWorkareaTests(unittest.TestCase):
    def test_fully_inside_returns_its_own_monitor(self):
        self.assertEqual(choose_workarea(2000, 100, *POPUP, TWO), RIGHT)
        self.assertEqual(choose_workarea(100, 100, *POPUP, TWO), LEFT)

    def test_straddling_two_monitors_picks_the_left_one(self):
        self.assertEqual(choose_workarea(1700, 100, *POPUP, TWO), LEFT)

    def test_stacked_monitors_pick_the_upper_one(self):
        self.assertEqual(choose_workarea(0, 900, *POPUP, STACK), TOP)

    def test_outside_every_monitor_picks_the_closest(self):
        self.assertEqual(choose_workarea(5000, 100, *POPUP, TWO), RIGHT)
        self.assertEqual(choose_workarea(-3000, 100, *POPUP, TWO), LEFT)

    def test_no_monitors(self):
        self.assertIsNone(choose_workarea(0, 0, *POPUP, []))


class ClampTests(unittest.TestCase):
    def test_respects_margin_and_workarea(self):
        # El panel superior (y=28) también se respeta.
        self.assertEqual(clamp_to_workarea(-100, 0, *POPUP, LEFT), (4, 32))
        self.assertEqual(
            clamp_to_workarea(1900, 1000, *POPUP, LEFT), (1920 - 600 - 4, 28 + 1052 - 400 - 4)
        )

    def test_popup_larger_than_workarea_aligns_top_left(self):
        tiny = (0, 0, 300, 200)
        self.assertEqual(clamp_to_workarea(50, 50, 600, 400, tiny), (4, 4))


class PlaceTests(unittest.TestCase):
    def _fits_in_one(self, x, y, pw, ph, areas):
        for ax, ay, aw, ah in areas:
            if ax <= x and ay <= y and x + pw <= ax + aw and y + ph <= ay + ah:
                return True
        return False

    def test_straddling_moves_entirely_into_left_monitor(self):
        x, y = place(1700, 100, *POPUP, TWO)
        self.assertEqual((x, y), (1920 - 600 - 4, 100))
        self.assertTrue(self._fits_in_one(x, y, *POPUP, TWO))

    def test_never_partially_offscreen(self):
        cases = [
            (-500, -500), (1700, 100), (1900, 1050), (3800, 900),
            (0, 0), (2500, 400), (5000, 5000),
        ]
        for cx, cy in cases:
            x, y = place(cx, cy, *POPUP, TWO)
            self.assertTrue(self._fits_in_one(x, y, *POPUP, TWO), (cx, cy, x, y))

    def test_position_untouched_when_already_fine(self):
        self.assertEqual(place(2000, 100, *POPUP, TWO), (2000, 100))

    def test_no_monitors_leaves_position(self):
        self.assertEqual(place(10, 20, *POPUP, []), (10, 20))


if __name__ == "__main__":
    unittest.main()
