"""Lógica del popup en dos pasos, sin Gtk (T8 + compactación por bloques)."""

import unittest

from xfce_tiling.layouts import (
    CATEGORY_ORDER,
    categories,
    category_blocks,
    category_rows,
    zones_by_category,
    zones_for_monitor,
)


class PopupLogicTests(unittest.TestCase):
    def test_same_popup_for_all_monitors(self):
        small = zones_for_monitor(1366, 768)
        large = zones_for_monitor(2560, 1440)
        self.assertEqual(len(small), 57)
        self.assertEqual(len(large), 57)
        self.assertEqual([z.key for z in small], [z.key for z in large])

    def test_category_counts(self):
        groups = zones_by_category()
        self.assertEqual(
            sorted(groups), ["cuartos", "dobles", "medios", "novenos", "sextos", "tercios"]
        )
        self.assertEqual(len(groups["medios"]), 4)
        self.assertEqual(len(groups["tercios"]), 6)
        self.assertEqual(len(groups["cuartos"]), 12)
        self.assertEqual(len(groups["sextos"]), 6)
        self.assertEqual(len(groups["novenos"]), 9)
        self.assertEqual(len(groups["dobles"]), 20)

    def test_no_duplicates_nor_losses(self):
        groups = zones_by_category()
        all_keys = [z.key for zones in groups.values() for z in zones]
        self.assertEqual(len(all_keys), 57)
        self.assertEqual(len(set(all_keys)), 57)
        monitor_keys = {z.key for z in zones_for_monitor(1920, 1080)}
        self.assertEqual(set(all_keys), monitor_keys)

    def test_category_order(self):
        self.assertEqual(
            CATEGORY_ORDER, ["medios", "tercios", "cuartos", "sextos", "novenos", "dobles"]
        )
        self.assertEqual([k for k, _t in categories()], CATEGORY_ORDER)

    def test_rows_cover_category_and_total(self):
        groups = zones_by_category()
        total = 0
        for key, zones in groups.items():
            rows = category_rows(key)
            flat = [z.key for row in rows for z in row]
            self.assertEqual(sorted(flat), sorted(z.key for z in zones), key)
            for row in rows:
                self.assertGreater(len(row), 0, key)
            total += len(flat)
        self.assertEqual(total, 57)

    def test_row_widths_compact(self):
        # Simples: medios 2+2, tercios/sextos 3+3, novenos 3+3+3.
        self.assertEqual([len(r) for r in category_rows("medios")], [2, 2])
        self.assertEqual([len(r) for r in category_rows("tercios")], [3, 3])
        self.assertEqual([len(r) for r in category_rows("sextos")], [3, 3])
        self.assertEqual([len(r) for r in category_rows("novenos")], [3, 3, 3])
        # Compactos: cuartos 3 bloques 2x2 lado a lado; dobles 4+4+5+5+2.
        self.assertEqual([len(r) for r in category_rows("cuartos")], [6, 6])
        self.assertEqual([len(r) for r in category_rows("dobles")], [4, 4, 5, 5, 2])

    def test_cuartos_blocks_structure_and_order(self):
        blocks = category_blocks("cuartos")
        assert blocks is not None
        self.assertEqual(len(blocks), 1)          # 1 fila principal
        self.assertEqual(len(blocks[0]), 3)       # 3 sectores
        for sector in blocks[0]:
            self.assertEqual([len(r) for r in sector], [2, 2])
        flat_blocks = [z.key for row in blocks for sec in row for r in sec for z in r]
        groups = zones_by_category()
        self.assertEqual(sorted(flat_blocks), sorted(z.key for z in groups["cuartos"]))
        # Izquierda cuadrantes en esquinas, centro verticales, derecha horizontales.
        self.assertEqual(
            [z.key for z in blocks[0][0][0] + blocks[0][0][1]],
            ["tl_quarter", "tr_quarter", "bl_quarter", "br_quarter"],
        )
        self.assertEqual(
            [z.key for z in blocks[0][1][0] + blocks[0][1][1]],
            ["quarter_v1", "quarter_v2", "quarter_v3", "quarter_v4"],
        )
        self.assertEqual(
            [z.key for z in blocks[0][2][0] + blocks[0][2][1]],
            ["quarter_h1", "quarter_h2", "quarter_h3", "quarter_h4"],
        )
        # La vista aplanada concatena los 3 bloques por fila visual.
        rows = category_rows("cuartos")
        self.assertEqual(
            [z.key for z in rows[0]],
            ["tl_quarter", "tr_quarter",
             "quarter_v1", "quarter_v2", "quarter_h1", "quarter_h2"],
        )
        self.assertEqual(
            [z.key for z in rows[1]],
            ["bl_quarter", "br_quarter",
             "quarter_v3", "quarter_v4", "quarter_h3", "quarter_h4"],
        )

    def test_dobles_blocks_structure_and_order(self):
        blocks = category_blocks("dobles")
        assert blocks is not None
        self.assertEqual(len(blocks), 2)          # 2 filas principales
        self.assertEqual([len(r) for r in blocks], [2, 2])  # 2 sectores por fila
        (thirds, sixths), (h_block, v_block) = blocks
        self.assertEqual([len(r) for r in thirds], [2, 2])
        self.assertEqual([len(r) for r in sixths], [2, 2])
        self.assertEqual([len(r) for r in h_block], [2, 2, 2])  # 2 col x 3 fil
        self.assertEqual([len(r) for r in v_block], [3, 3])     # 3 col x 2 fil
        flat_blocks = [z.key for row in blocks for sec in row for r in sec for z in r]
        groups = zones_by_category()
        self.assertEqual(sorted(flat_blocks), sorted(z.key for z in groups["dobles"]))
        self.assertEqual(
            [z.key for z in thirds[0] + thirds[1]],
            ["two_third_l", "two_third_r", "two_third_t", "two_third_b"],
        )
        self.assertEqual(
            [z.key for z in sixths[0] + sixths[1]],
            ["two_sixth_tl", "two_sixth_tr", "two_sixth_bl", "two_sixth_br"],
        )
        self.assertEqual(
            [z.key for z in h_block[0] + h_block[1] + h_block[2]],
            ["two_ninth_h_tl", "two_ninth_h_tr", "two_ninth_h_ml",
             "two_ninth_h_mr", "two_ninth_h_bl", "two_ninth_h_br"],
        )
        self.assertEqual(
            [z.key for z in v_block[0] + v_block[1]],
            ["two_ninth_v_tl", "two_ninth_v_tc", "two_ninth_v_tr",
             "two_ninth_v_bl", "two_ninth_v_bc", "two_ninth_v_br"],
        )
        rows = category_rows("dobles")
        self.assertEqual(
            [z.key for z in rows[2]],
            ["two_ninth_h_tl", "two_ninth_h_tr",
             "two_ninth_v_tl", "two_ninth_v_tc", "two_ninth_v_tr"],
        )
        self.assertEqual([z.key for z in rows[4]], ["two_ninth_h_bl", "two_ninth_h_br"])

    def test_blocks_none_for_simple_categories(self):
        for key in ("medios", "tercios", "sextos", "novenos"):
            self.assertIsNone(category_blocks(key), key)

    def test_unknown_category_raises(self):
        with self.assertRaises(KeyError):
            category_rows("inexistente")
        with self.assertRaises(KeyError):
            category_blocks("inexistente")


if __name__ == "__main__":
    unittest.main()
