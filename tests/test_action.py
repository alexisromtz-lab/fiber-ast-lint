"""The action is a published surface, so its pin has a reader.

`action.yml` runs the tag it names, which means the tag is the instrument. A README
that shows `@v0.6.1` next to an action that defaults to `v0.7.0` would teach two
different instruments with one example, and the reader who copies the wrong one gets
a different binary than the one this repository measured. `tests/test_readme.py`
already holds the README to `__version__`; this file holds the action to it, and holds
the README's demo to the action's own defaults.
"""

from __future__ import annotations

import re
from pathlib import Path

from fiber_ast_lint import __version__

RAIZ = Path(__file__).resolve().parents[1]
ETIQUETA = re.compile(r"@v(\d+\.\d+\.\d+)")


def _default_del_input(texto: str, nombre: str) -> str:
    bloque = texto.split(f"\n  {nombre}:\n", 1)[1]
    hallado = re.search(r"^\s+default: (.+)$", bloque, flags=re.M)
    assert hallado, f"la entrada {nombre} no declara default"
    return hallado.group(1).strip()


def test_el_action_cita_la_version_del_arbol():
    """El pin del action es un ``default``, no un ``@``: la URL lo compone ``${TAG}``.

    Se lee la entrada, no cualquier semver suelto: un comentario con una version
    vieja al lado no puede satisfacer este lector.
    """
    texto = (RAIZ / "action.yml").read_text(encoding="utf-8")
    assert _default_del_input(texto, "version") == f"v{__version__}", (
        f"action.yml fija '{_default_del_input(texto, 'version')}' y el arbol es {__version__}")
    citados = {m.group(1) for m in ETIQUETA.finditer(texto)}
    assert not citados, (
        f"action.yml no debe fijar la version con @v (viaja por ${{TAG}}): cita {sorted(citados)}")


def test_el_action_no_instala_nada_en_el_runner():
    texto = (RAIZ / "action.yml").read_text(encoding="utf-8")
    codigo = [l for l in texto.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    assert any("using: composite" in l for l in codigo)
    assert any("astral-sh/setup-uv" in l for l in codigo)
    assert any("uvx --from" in l for l in codigo)
    # `pip install` would build a second copy of the binary beside the one the tag
    # names, and the step would then measure whichever one won the PATH.
    assert not any("pip install" in l for l in codigo)


def test_el_readme_ensena_el_action_que_existe():
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    demo = f"- uses: alexisromtz-lab/fiber-ast-lint@v{__version__}"
    assert demo in readme, f"el README no muestra {demo!r}"
    for entrada in ("ruta", "argumentos", "version"):
        assert f"`{entrada}`" in readme, f"el README no nombra la entrada {entrada!r}"


def test_las_entradas_del_action_son_las_que_el_codigo_lee():
    """An input nobody reads is decoration; an input the shell interpolates is a hole."""
    texto = (RAIZ / "action.yml").read_text(encoding="utf-8")
    for nombre in ("ruta", "argumentos", "version"):
        assert re.search(rf"^  {nombre}:$", texto, flags=re.M), f"falta la entrada {nombre}"
    # The three must travel by environment: `${{ inputs.* }}` inside `run:` is the
    # documented injection path, and the pin would stop being data.
    cuerpo = texto.split("run:", 1)[1]
    assert "${{ inputs." not in cuerpo
    for var in ("${RUTA}", "${ARGS}", "${TAG}"):
        assert var in cuerpo, f"{var} no llega a la linea de comando"
