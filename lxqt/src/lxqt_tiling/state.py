"""Estado persistente mínimo del popup (último grupo seleccionado).

Se guarda en `$XDG_CONFIG_HOME/lxqt-tiling/state.json` (por defecto
`~/.config/lxqt-tiling/state.json`). Todo fallo de E/S es no fatal: el
popup siempre debe abrirse, aunque no pueda leer o escribir el estado.
"""

from __future__ import annotations

import json
import os

_APP = "lxqt-tiling"


def _path() -> str:
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, _APP, "state.json")


def load() -> dict:
    try:
        with open(_path(), encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save(data: dict) -> None:
    path = _path()
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        os.replace(tmp, path)
    except Exception:
        pass


def last_category(valid: list[str], default: str) -> str:
    """Último grupo seleccionado, si sigue siendo un grupo válido."""
    key = load().get("last_category")
    return key if isinstance(key, str) and key in valid else default


def set_last_category(key: str) -> None:
    data = load()
    data["last_category"] = key
    save(data)
