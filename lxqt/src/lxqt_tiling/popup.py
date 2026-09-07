"""Ventana emergente con la rejilla de zonas de tiling (dos pasos).

Arriba: fila de categorías (Medios, Tercios, Cuartos, Sextos, Novenos,
Dobles). Abajo: detalle de la categoría activa, que se reemplaza al
pasar el puntero o hacer clic (estilo "Snap Layouts" de Windows 11).
Al hacer clic en una zona se coloca la ventana objetivo en esa zona.
"""

from __future__ import annotations

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gtk  # noqa: E402

from . import placement, wm
from .layouts import CATEGORY_TITLES, Zone, categories, category_blocks, category_rows, zones_for_monitor

_CELL_W = 52
_CELL_H = 34
_PAD = 2


class TilingPopup(Gtk.Window):
    """Popup de zonas para una ventana objetivo concreta."""

    def __init__(self, target, anchor_rect, modal: bool):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.target = target
        self._modal = modal

        self.set_decorated(False)
        self.set_resizable(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.set_type_hint(Gdk.WindowTypeHint.UTILITY)
        self.set_accept_focus(modal)
        self.set_name("lxqt-tiling-popup")

        # Resolución del monitor donde está la ventana -> área de trabajo.
        # Desde T8 el juego es el mismo (57 zonas) en cualquier monitor.
        _mw, _mh, wax, way, waw, wah = wm.monitor_workarea_for_window(target)
        self._workarea = (wax, way, waw, wah)
        _ = zones_for_monitor(_mw, _mh)

        self._cat_buttons: dict[str, Gtk.Button] = {}
        self._active_cat = "medios"
        self._detail: Gtk.Box | None = None
        self._detail_title: Gtk.Label | None = None
        self.add(self._build_ui())
        self._apply_css()

        self.connect("key-press-event", self._on_key)
        if modal:
            self.connect("focus-out-event", lambda *_: (self.destroy(), False)[1])

        self.show_all()
        self._place(anchor_rect)

    # --- construcción de la interfaz -------------------------------------

    def _build_ui(self) -> Gtk.Widget:
        # Dos pasos: fila superior de categorías + detalle reemplazable.
        # Cuartos (3 bloques 2x2) y dobles (matriz 2x2) se dibujan como
        # bloques anidados con separadores; el resto como filas simples.
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        outer.set_border_width(10)
        outer.get_style_context().add_class("tiling-root")

        cat_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        cat_bar.set_halign(Gtk.Align.CENTER)
        for key, title in categories():
            btn = Gtk.Button(label=title)
            btn.set_relief(Gtk.ReliefStyle.NONE)
            btn.set_tooltip_text(title)
            btn.get_style_context().add_class("tiling-cat")
            # Paso 2 por hover y por clic (accesible en touchpad/Super+Z).
            btn.connect("clicked", self._on_category, key)
            btn.connect("enter-notify-event", self._on_category_hover, key)
            cat_bar.add(btn)
            self._cat_buttons[key] = btn
        outer.add(cat_bar)

        outer.add(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))

        self._detail_title = Gtk.Label(xalign=0.0)
        self._detail_title.get_style_context().add_class("tiling-title")
        outer.add(self._detail_title)

        self._detail = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        self._detail.set_halign(Gtk.Align.CENTER)
        outer.add(self._detail)

        self._show_category(self._active_cat)
        return outer

    def _on_category(self, _btn, key: str):
        self._show_category(key)

    def _on_category_hover(self, _w, _event, key: str):
        # Hover despliega sin necesidad de clic; barato e idempotente.
        if key != self._active_cat:
            self._show_category(key)
        return False

    def _show_category(self, key: str):
        self._active_cat = key
        for k, btn in self._cat_buttons.items():
            ctx = btn.get_style_context()
            if k == key:
                ctx.add_class("tiling-cat-active")
            else:
                ctx.remove_class("tiling-cat-active")
        if self._detail_title is not None:
            self._detail_title.set_text(CATEGORY_TITLES.get(key, key))
        if self._detail is not None:
            for child in list(self._detail.get_children()):
                self._detail.remove(child)
            blocks = category_blocks(key)
            if blocks is not None:
                self._render_blocks(blocks)
            else:
                for row in category_rows(key):
                    hbox = Gtk.Box(
                        orientation=Gtk.Orientation.HORIZONTAL, spacing=6
                    )
                    hbox.set_halign(Gtk.Align.CENTER)
                    for zone in row:
                        hbox.add(self._cell(zone))
                    self._detail.add(hbox)
            self._detail.show_all()
            self._clamp_to_monitor()

    def _sector_grid(self, sector: list[list[Zone]]) -> Gtk.Widget:
        grid = Gtk.Grid()
        grid.set_row_spacing(5)
        grid.set_column_spacing(6)
        grid.set_valign(Gtk.Align.START)
        for r, srow in enumerate(sector):
            for c, zone in enumerate(srow):
                grid.attach(self._cell(zone), c, r, 1, 1)
        return grid

    def _render_blocks(self, blocks: list[list[list[list[Zone]]]]):
        """Dibuja la matriz principal con separadores entre sectores."""
        assert self._detail is not None
        for mi, macro_row in enumerate(blocks):
            if mi > 0:
                self._detail.add(
                    Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
                )
            hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            hbox.set_halign(Gtk.Align.CENTER)
            hbox.set_valign(Gtk.Align.START)
            for sj, sector in enumerate(macro_row):
                if sj > 0:
                    hbox.add(
                        Gtk.Separator(orientation=Gtk.Orientation.VERTICAL)
                    )
                hbox.add(self._sector_grid(sector))
            self._detail.add(hbox)

    def _clamp_to_monitor(self):
        """Mantiene el popup entero dentro de un monitor tras cambiar
        de categoría (el detalle de cada categoría mide distinto)."""
        try:
            self.realize()
            win = self.get_window()
            if win is None:
                return
            ox, oy = win.get_position()
            # El tamaño pedido manda: tras reemplazar el detalle, el
            # tamaño real aún puede ser el de la categoría anterior.
            req = self.get_preferred_size()[1]
            pw, ph = self.get_size()
            pw = max(pw, req.width)
            ph = max(ph, req.height)
            x, y = placement.place(ox, oy, pw, ph, wm.all_workareas())
            if (x, y) != (ox, oy):
                self.move(x, y)
        except Exception:
            pass

    def _cell(self, zone: Zone) -> Gtk.Widget:
        btn = Gtk.Button()
        btn.set_relief(Gtk.ReliefStyle.NONE)
        btn.set_tooltip_text(zone.label)
        btn.get_style_context().add_class("tiling-cell")

        area = Gtk.DrawingArea()
        area.set_size_request(_CELL_W, _CELL_H)
        area.connect("draw", self._draw_cell, zone)
        btn.add(area)
        btn.connect("clicked", self._on_pick, zone)
        return btn

    def _draw_cell(self, area, cr, zone: Zone):
        w = area.get_allocated_width()
        h = area.get_allocated_height()
        # Marco del monitor.
        cr.set_line_width(1.0)
        cr.set_source_rgba(0.55, 0.58, 0.62, 0.9)
        cr.rectangle(_PAD + 0.5, _PAD + 0.5, w - 2 * _PAD - 1, h - 2 * _PAD - 1)
        cr.stroke()

        iw = w - 2 * _PAD
        ih = h - 2 * _PAD
        zx = _PAD + zone.fx * iw
        zy = _PAD + zone.fy * ih
        zw = zone.fw * iw
        zh = zone.fh * ih
        # Zona resaltada (azul de acento).
        cr.set_source_rgba(0.227, 0.482, 0.835, 0.92)
        cr.rectangle(zx + 1, zy + 1, max(1, zw - 2), max(1, zh - 2))
        cr.fill()
        return False

    def _apply_css(self):
        css = b"""
        #lxqt-tiling-popup { background: transparent; }
        .tiling-root {
            background-color: rgba(34,36,40,0.98);
            border-radius: 12px;
            border: 1px solid rgba(255,255,255,0.08);
        }
        .tiling-title { color: #c9ccd1; font-size: 11px; font-weight: bold; }
        .tiling-cell { padding: 2px; border-radius: 6px; }
        .tiling-cell:hover { background-color: rgba(255,255,255,0.10); }
        .tiling-cat { color: #c9ccd1; padding: 4px 8px; border-radius: 6px; }
        .tiling-cat:hover { background-color: rgba(255,255,255,0.10); }
        .tiling-cat-active { background-color: rgba(255,255,255,0.16); }
        """
        provider = Gtk.CssProvider()
        provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        # Permite el fondo redondeado translúcido si hay compositor.
        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual is not None:
            self.set_visual(visual)

    # --- posición y eventos ----------------------------------------------

    def _place(self, anchor_rect):
        """Coloca el popup debajo del botón (anchor_rect = x,y,w,h) o, si
        no hay ancla, centrado bajo el borde superior de la ventana.

        La posición resultante se corrige con `placement.place`, de modo
        que el popup queda siempre completo dentro del área de trabajo de
        un único monitor (el de la izquierda si quedaría a caballo)."""
        self.realize()
        req = self.get_preferred_size()[1]
        pw, ph = self.get_size()
        pw = max(pw, req.width)
        ph = max(ph, req.height)
        if anchor_rect is not None:
            ax, ay, aw, ah = anchor_rect
            x = ax + aw // 2 - pw // 2
            y = ay + ah + 4
        else:
            fx, fy, fw, _fh = self.target.get_geometry()
            x = fx + fw // 2 - pw // 2
            y = fy + 40
        # Nunca parcialmente fuera de pantalla: si la posición deseada
        # cruza dos monitores, el popup entra entero en el de la izquierda.
        x, y = placement.place(x, y, pw, ph, wm.all_workareas())
        self.move(x, y)

    def _on_key(self, _w, event):
        if event.keyval == Gdk.KEY_Escape:
            self.destroy()
        return False

    def _on_pick(self, _btn, zone: Zone):
        x, y, w, h = zone.to_pixels(*self._workarea)
        wm.apply_zone(self.target, x, y, w, h)
        self.destroy()

    def contains_pointer(self, px: int, py: int) -> bool:
        """True si el puntero está sobre el popup (para el modo hover)."""
        win = self.get_window()
        if win is None:
            return False
        ox, oy = win.get_position()
        pw, ph = self.get_size()
        return ox <= px < ox + pw and oy <= py < oy + ph
