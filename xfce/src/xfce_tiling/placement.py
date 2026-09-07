"""Colocación del popup: siempre entero dentro de un único monitor.

Reglas acordadas con el usuario:

* El popup nunca puede quedar parcialmente fuera de la pantalla.
* Si la posición deseada lo dejaría repartido entre dos o más monitores,
  se elige el monitor de la izquierda (menor X; a igual X, el de arriba)
  de entre los que solapa, y se desplaza el popup hasta que quepa entero
  en él.
* Se trabaja con el área de trabajo (`get_workarea`), no con la
  geometría física, para no quedar tapado por paneles ni docks.

Módulo puro (sin Gtk/Gdk) para poder probarlo sin sesión gráfica.
"""

from __future__ import annotations

MARGIN = 4

Rect = tuple[int, int, int, int]  # (x, y, w, h)


def _overlap(x: int, y: int, pw: int, ph: int, area: Rect) -> int:
    ax, ay, aw, ah = area
    ow = min(x + pw, ax + aw) - max(x, ax)
    oh = min(y + ph, ay + ah) - max(y, ay)
    return ow * oh if ow > 0 and oh > 0 else 0


def _distance2(x: int, y: int, pw: int, ph: int, area: Rect) -> int:
    ax, ay, aw, ah = area
    cx, cy = x + pw // 2, y + ph // 2
    dx, dy = cx - (ax + aw // 2), cy - (ay + ah // 2)
    return dx * dx + dy * dy


def choose_workarea(
    x: int, y: int, pw: int, ph: int, workareas: list[Rect]
) -> Rect | None:
    """Monitor en el que debe caber el popup colocado en (x, y).

    De los monitores que el popup solaparía se devuelve el de la
    izquierda. Si no solapa ninguno (posición fuera de todo escritorio),
    se devuelve el más cercano por distancia entre centros.
    """
    if not workareas:
        return None
    touched = [a for a in workareas if _overlap(x, y, pw, ph, a) > 0]
    if touched:
        return min(touched, key=lambda a: (a[0], a[1]))
    return min(workareas, key=lambda a: _distance2(x, y, pw, ph, a))


def clamp_to_workarea(
    x: int, y: int, pw: int, ph: int, area: Rect, margin: int = MARGIN
) -> tuple[int, int]:
    """Mete (x, y) dentro de `area` dejando `margin` de aire.

    Si el popup es más grande que el área se alinea con su esquina
    superior izquierda: se prioriza ver el principio del contenido.
    """
    ax, ay, aw, ah = area
    lo_x, hi_x = ax + margin, ax + aw - pw - margin
    lo_y, hi_y = ay + margin, ay + ah - ph - margin
    nx = lo_x if hi_x < lo_x else min(max(x, lo_x), hi_x)
    ny = lo_y if hi_y < lo_y else min(max(y, lo_y), hi_y)
    return nx, ny


def place(
    x: int, y: int, pw: int, ph: int, workareas: list[Rect], margin: int = MARGIN
) -> tuple[int, int]:
    """Posición final del popup: entero dentro de un solo monitor."""
    area = choose_workarea(x, y, pw, ph, workareas)
    if area is None:
        return x, y
    return clamp_to_workarea(x, y, pw, ph, area, margin)
