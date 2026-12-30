"""Definición de las zonas de tiling.

Cada zona se describe con una fracción del área de trabajo del monitor
(fx, fy, fw, fh) en el rango 0..1, más una etiqueta en español.

Desde T8 el popup es el mismo para todos los monitores (57 zonas en
6 categorías: medios, tercios, cuartos, sextos, novenos y dobles) y se
navega en dos pasos. `is_large_monitor` se conserva por compatibilidad
pero `zones_for_monitor` ya no filtra por resolución.

Cuartos reúne 12 zonas: los 4 cuadrantes 2x2 más 4 columnas de 1/4
de ancho a toda altura (una al lado de otra) y 4 filas de 1/4 de alto
a todo ancho (una debajo de otra). En el popup se muestran como 3
bloques 2x2 lado a lado (cuadrantes | verticales | horizontales).

Dobles agrupa 20 zonas en una matriz principal 2x2: arriba-izquierda
los 4 dos-tercios (2x2), arriba-derecha los 4 dos-sextos (2x2),
abajo-izquierda los 6 dos-novenos H (2 columnas x 3 filas) y
abajo-derecha los 6 dos-novenos V (3 columnas x 2 filas).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Zone:
    key: str            # identificador estable
    label: str          # texto mostrado / tooltip
    group: str          # "base" | "extra"
    fx: float           # fracción de origen X (0..1)
    fy: float           # fracción de origen Y (0..1)
    fw: float           # fracción de ancho (0..1)
    fh: float           # fracción de alto (0..1)

    def to_pixels(self, wx: int, wy: int, ww: int, wh: int) -> tuple[int, int, int, int]:
        """Convierte la fracción al rectángulo en píxeles dentro del área
        de trabajo (wx, wy, ww, wh).

        Se redondean los *bordes* (no ancho/alto por separado) para que
        zonas adyacentes queden perfectamente pegadas, sin huecos ni
        solapes de 1 px.
        """
        x0 = wx + round(self.fx * ww)
        y0 = wy + round(self.fy * wh)
        x1 = wx + round((self.fx + self.fw) * ww)
        y1 = wy + round((self.fy + self.fh) * wh)
        return x0, y0, x1 - x0, y1 - y0


# --- Juego base: mitades, cuadrantes 2x2, columnas y filas de 1/4 -----

_BASE: list[Zone] = [
    Zone("left_half",     "Mitad izquierda",          "base", 0,     0,   1 / 2, 1),
    Zone("right_half",    "Mitad derecha",            "base", 1 / 2, 0,   1 / 2, 1),
    Zone("top_half",      "Mitad superior",           "base", 0,     0,   1,     1 / 2),
    Zone("bottom_half",   "Mitad inferior",           "base", 0,     1 / 2, 1,   1 / 2),
    Zone("tl_quarter",    "Cuarto superior izquierdo", "base", 0,    0,   1 / 2, 1 / 2),
    Zone("tr_quarter",    "Cuarto superior derecho",   "base", 1 / 2, 0,  1 / 2, 1 / 2),
    Zone("bl_quarter",    "Cuarto inferior izquierdo", "base", 0,   1 / 2, 1 / 2, 1 / 2),
    Zone("br_quarter",    "Cuarto inferior derecho",   "base", 1 / 2, 1 / 2, 1 / 2, 1 / 2),
    # Cuartos verticales: 4 columnas de 1/4 de ancho, una al lado de otra.
    Zone("quarter_v1",    "Cuarto vertical izquierdo",       "base", 0,     0,   1 / 4, 1),
    Zone("quarter_v2",    "Cuarto vertical medio izquierdo", "base", 1 / 4, 0,   1 / 4, 1),
    Zone("quarter_v3",    "Cuarto vertical medio derecho",   "base", 1 / 2, 0,   1 / 4, 1),
    Zone("quarter_v4",    "Cuarto vertical derecho",         "base", 3 / 4, 0,   1 / 4, 1),
    # Cuartos horizontales: 4 filas de 1/4 de alto, una debajo de otra.
    Zone("quarter_h1",    "Cuarto horizontal superior",        "base", 0, 0,     1, 1 / 4),
    Zone("quarter_h2",    "Cuarto horizontal medio superior",  "base", 0, 1 / 4, 1, 1 / 4),
    Zone("quarter_h3",    "Cuarto horizontal medio inferior",  "base", 0, 1 / 2, 1, 1 / 4),
    Zone("quarter_h4",    "Cuarto horizontal inferior",        "base", 0, 3 / 4, 1, 1 / 4),
]

# --- Juego extra: tercios, sextos y novenos (2.1 .. 2.41) ----------------

_EXTRA: list[Zone] = [
    # Tercios verticales (columnas)
    Zone("left_third",    "Tercio izquierdo",          "extra", 0,     0,     1 / 3, 1),
    Zone("mid_third_v",   "Tercio medio vertical",     "extra", 1 / 3, 0,     1 / 3, 1),
    Zone("right_third",   "Tercio derecho",            "extra", 2 / 3, 0,     1 / 3, 1),
    # Tercios horizontales (filas)
    Zone("top_third",     "Tercio superior",           "extra", 0,     0,     1,     1 / 3),
    Zone("mid_third_h",   "Tercio medio horizontal",   "extra", 0,     1 / 3, 1,     1 / 3),
    Zone("bottom_third",  "Tercio medio inferior",     "extra", 0,     2 / 3, 1,     1 / 3),
    # Sextos (rejilla 3x2)
    Zone("sixth_tl",      "Sexto izquierdo superior",  "extra", 0,     0,     1 / 3, 1 / 2),
    Zone("sixth_tc",      "Sexto central superior",    "extra", 1 / 3, 0,     1 / 3, 1 / 2),
    Zone("sixth_tr",      "Sexto derecho superior",    "extra", 2 / 3, 0,     1 / 3, 1 / 2),
    Zone("sixth_bl",      "Sexto izquierdo inferior",  "extra", 0,     1 / 2, 1 / 3, 1 / 2),
    Zone("sixth_bc",      "Sexto central inferior",    "extra", 1 / 3, 1 / 2, 1 / 3, 1 / 2),
    Zone("sixth_br",      "Sexto derecho inferior",    "extra", 2 / 3, 1 / 2, 1 / 3, 1 / 2),
    # Novenos (rejilla 3x3)
    Zone("ninth_tl",      "Noveno superior izquierdo", "extra", 0,     0,     1 / 3, 1 / 3),
    Zone("ninth_tc",      "Noveno superior central",   "extra", 1 / 3, 0,     1 / 3, 1 / 3),
    Zone("ninth_tr",      "Noveno superior derecho",   "extra", 2 / 3, 0,     1 / 3, 1 / 3),
    Zone("ninth_ml",      "Noveno izquierdo central",  "extra", 0,     1 / 3, 1 / 3, 1 / 3),
    Zone("ninth_c",       "Noveno central",            "extra", 1 / 3, 1 / 3, 1 / 3, 1 / 3),
    Zone("ninth_mr",      "Noveno derecho central",    "extra", 2 / 3, 1 / 3, 1 / 3, 1 / 3),
    Zone("ninth_bl",      "Noveno izquierdo inferior", "extra", 0,     2 / 3, 1 / 3, 1 / 3),
    Zone("ninth_bc",      "Noveno central inferior",   "extra", 1 / 3, 2 / 3, 1 / 3, 1 / 3),
    Zone("ninth_br",      "Noveno derecho inferior",   "extra", 2 / 3, 2 / 3, 1 / 3, 1 / 3),
    # Dos tercios: pares de columnas completas (izquierda+centro, centro+derecha)
    Zone("two_third_l",   "Dos tercios izquierdo y central", "extra", 0,     0,     2 / 3, 1),
    Zone("two_third_r",   "Dos tercios central y derecho",   "extra", 1 / 3, 0,     2 / 3, 1),
    # Dos tercios: pares de filas completas (arriba+centro, centro+abajo)
    Zone("two_third_t",   "Dos tercios superior y central",  "extra", 0,     0,     1, 2 / 3),
    Zone("two_third_b",   "Dos tercios central e inferior",  "extra", 0,     1 / 3, 1, 2 / 3),
    # Dos sextos: pares horizontales dentro de la rejilla 3x2
    Zone("two_sixth_tl",  "Dos sextos izquierdo superior", "extra", 0,     0,     2 / 3, 1 / 2),
    Zone("two_sixth_tr",  "Dos sextos derecho superior",   "extra", 1 / 3, 0,     2 / 3, 1 / 2),
    Zone("two_sixth_bl",  "Dos sextos izquierdo inferior", "extra", 0,     1 / 2, 2 / 3, 1 / 2),
    Zone("two_sixth_br",  "Dos sextos derecho inferior",   "extra", 1 / 3, 1 / 2, 2 / 3, 1 / 2),
    # Dos novenos: pares horizontales dentro de la rejilla 3x3
    Zone("two_ninth_h_tl", "Dos novenos izquierdo y central superior", "extra", 0,     0,     2 / 3, 1 / 3),
    Zone("two_ninth_h_tr", "Dos novenos central y derecho superior",   "extra", 1 / 3, 0,     2 / 3, 1 / 3),
    Zone("two_ninth_h_ml", "Dos novenos izquierdo y central central",  "extra", 0,     1 / 3, 2 / 3, 1 / 3),
    Zone("two_ninth_h_mr", "Dos novenos central y derecho central",    "extra", 1 / 3, 1 / 3, 2 / 3, 1 / 3),
    Zone("two_ninth_h_bl", "Dos novenos izquierdo y central inferior", "extra", 0,     2 / 3, 2 / 3, 1 / 3),
    Zone("two_ninth_h_br", "Dos novenos central y derecho inferior",   "extra", 1 / 3, 2 / 3, 2 / 3, 1 / 3),
    # Dos novenos: pares verticales dentro de la rejilla 3x3
    Zone("two_ninth_v_tl", "Dos novenos superior y central izquierdo", "extra", 0,     0,     1 / 3, 2 / 3),
    Zone("two_ninth_v_tc", "Dos novenos superior y central central",   "extra", 1 / 3, 0,     1 / 3, 2 / 3),
    Zone("two_ninth_v_tr", "Dos novenos superior y central derecho",   "extra", 2 / 3, 0,     1 / 3, 2 / 3),
    Zone("two_ninth_v_bl", "Dos novenos central e inferior izquierdo", "extra", 0,     1 / 3, 1 / 3, 2 / 3),
    Zone("two_ninth_v_bc", "Dos novenos central e inferior central",   "extra", 1 / 3, 1 / 3, 1 / 3, 2 / 3),
    Zone("two_ninth_v_br", "Dos novenos central e inferior derecho",   "extra", 2 / 3, 1 / 3, 1 / 3, 2 / 3),
]


# --- Categorías del popup en dos pasos (T8) ---------------------------------
#
# El popup muestra arriba solo el detalle de la categoría activa y abajo
# una fila de categorías (reemplazo, ancho fijo). Las 57 zonas se reparten
# en 6 categorías; "dobles" agrupa las 20 combinaciones dobles.

CATEGORY_ORDER: list[str] = [
    "medios",
    "tercios",
    "cuartos",
    "sextos",
    "novenos",
    "dobles",
]

CATEGORY_TITLES: dict[str, str] = {
    "medios": "Medios",
    "tercios": "Tercios",
    "cuartos": "Cuartos",
    "sextos": "Sextos",
    "novenos": "Novenos",
    "dobles": "Dobles",
}


def zones_by_category() -> dict[str, list[Zone]]:
    """Reparte las 57 zonas por categoría, sin duplicados ni pérdidas."""
    base = list(_BASE)
    extra = list(_EXTRA)
    return {
        "medios": base[0:4],     # mitades
        "cuartos": base[4:16],   # cuadrantes 2x2 + 4 columnas 1/4 + 4 filas 1/4
        "tercios": extra[0:6],   # tercios verticales + horizontales
        "sextos": extra[6:12],   # sextos 3x2
        "novenos": extra[12:21],  # novenos 3x3
        "dobles": extra[21:41],  # dos tercios / sextos / novenos
    }


def _rows(zones: list[Zone], per_row: int) -> list[list[Zone]]:
    return [zones[i:i + per_row] for i in range(0, len(zones), per_row)]


def _cuartos_blocks(q: list[Zone]) -> list[list[list[list[Zone]]]]:
    """Matriz principal 1x3 de bloques 2x2: cuadrantes | verticales | horiz."""
    quad = [q[0:2], q[2:4]]      # tl,tr / bl,br
    vert = [q[4:6], q[6:8]]      # v1,v2 / v3,v4
    horiz = [q[8:10], q[10:12]]  # h1,h2 / h3,h4
    return [[quad, vert, horiz]]


def _dobles_blocks(d: list[Zone]) -> list[list[list[list[Zone]]]]:
    """Matriz principal 2x2: tercios 2x2, sextos 2x2, novenos-H 2x3, novenos-V 3x2."""
    # Orden en _EXTRA: 0-1 dos tercios vertical, 2-3 horizontal,
    # 4-5 dos sextos sup, 6-7 dos sextos inf, 8-13 dos novenos H,
    # 14-19 dos novenos V.
    thirds = [[d[0], d[1]], [d[2], d[3]]]            # l,r / t,b
    sixths = [[d[4], d[5]], [d[6], d[7]]]            # tl,tr / bl,br
    h_block = [[d[8], d[9]], [d[10], d[11]], [d[12], d[13]]]      # 2 col x 3 fil
    v_block = [[d[14], d[15], d[16]], [d[17], d[18], d[19]]]      # 3 col x 2 fil
    return [[thirds, sixths], [h_block, v_block]]


def category_blocks(key: str) -> list[list[list[list[Zone]]]] | None:
    """Bloques anidados para el detalle compacto con separadores.

    Devuelve la matriz principal (filas x columnas de sectores, cada
    sector una rejilla de filas x celdas) para "cuartos" (1x3 de 2x2)
    y "dobles" (2x2 con 2x2, 2x2, 2x3 y 3x2), o None para las demás
    categorías, que se siguen dibujando como filas simples.
    """
    groups = zones_by_category()
    if key not in groups:
        raise KeyError(f"categoría desconocida: {key!r}")
    if key == "cuartos":
        return _cuartos_blocks(groups["cuartos"])
    if key == "dobles":
        return _dobles_blocks(groups["dobles"])
    return None


def category_rows(key: str) -> list[list[Zone]]:
    """Filas del detalle para una categoría (vista aplanada).

    Medios se parte en 2+2; tercios/sextos/novenos conservan su
    agrupación lógica en filas de 3. Cuartos se aplana desde sus 3
    bloques 2x2 (2 filas de 6) y dobles desde su matriz 2x2
    (filas de 4, 4, 5, 5 y 2); el popup los dibuja como bloques
    anidados con separadores (ver `category_blocks`).
    """
    groups = zones_by_category()
    if key not in groups:
        raise KeyError(f"categoría desconocida: {key!r}")
    if key == "medios":
        return _rows(groups[key], 2)
    if key in ("tercios", "sextos", "novenos"):
        return _rows(groups[key], 3)
    if key == "cuartos":
        (quad, vert, horiz), = _cuartos_blocks(groups["cuartos"])
        return [quad[0] + vert[0] + horiz[0], quad[1] + vert[1] + horiz[1]]
    # Dobles: aplanar la matriz 2x2 por filas visuales.
    (thirds, sixths), (h_block, v_block) = _dobles_blocks(groups["dobles"])
    return [
        thirds[0] + sixths[0],
        thirds[1] + sixths[1],
        h_block[0] + v_block[0],
        h_block[1] + v_block[1],
        list(h_block[2]),
    ]


def categories() -> list[tuple[str, str]]:
    """Pares (clave, título) en el orden de la fila inferior."""
    return [(k, CATEGORY_TITLES[k]) for k in CATEGORY_ORDER]


def is_large_monitor(width: int, height: int) -> bool:
    """Compat: retained; desde T8 el popup es el mismo para todos."""
    return width > 1920 or height > 1080


def zones_for_monitor(width: int, height: int) -> list[Zone]:
    """Desde T8: mismo juego completo (57 zonas) en cualquier monitor."""
    _ = (width, height)
    return list(_BASE) + list(_EXTRA)
