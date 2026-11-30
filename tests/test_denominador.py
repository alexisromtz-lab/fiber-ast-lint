"""The census is a denominator, and half of it used to be invisible.

Measured 2026-11-29 over a tree whose only two modules lived under ``.venv/lib``
and ``build/``: both carried a lossy projection, and the report read ``UNIVERSO
VACIO: sin modulos .py`` over them. Exit code ``2`` was already right; the
sentence was not, and ``CENSO archivos=0 fallas=0`` never said that a filter,
not the tree, had emptied the universe. These are the readers of that half.
"""
from __future__ import annotations

import json

from fiber_ast_lint.cli import construir, main
from fiber_ast_lint.detect import RC_CANDIDATO, RC_CONSERVACION, RC_OK, RC_VACIO

PROYECTA_CON_PERDIDA = '''
def cargar(filas):
    d = {}
    for f in filas:
        d[f["email"].lower()] = f
    return d
'''

LIMPIO = '''
def suma(a, b):
    return a + b
'''


def _escribe(raiz, rel: str, fuente: str):
    p = raiz / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(fuente, encoding="utf-8")
    return p


def _solo_bajo_filtros(tmp_path):
    """Dos modulos reales, ninguno medible: el caso que decia "sin modulos"."""
    _escribe(tmp_path, ".venv/lib/paquete.py", PROYECTA_CON_PERDIDA)
    _escribe(tmp_path, "build/otro.py", PROYECTA_CON_PERDIDA)
    return tmp_path


def test_un_filtro_que_traga_la_poblacion_no_afirma_que_no_habia(tmp_path, capsys):
    raiz = _solo_bajo_filtros(tmp_path)

    codigo = main([str(raiz)])
    err = capsys.readouterr().err

    assert codigo == RC_VACIO, "universo vacio sigue siendo 2, nunca 0"
    assert "0 medidos de 2 .py" in err, err
    assert "omitidos por filtro" in err, err
    assert "sin modulos" not in err, (
        "habia dos modulos: el mensaje no puede decir que no habia ninguno")


def test_el_censo_publica_lo_que_omitio(tmp_path, capsys):
    raiz = _solo_bajo_filtros(tmp_path)

    main([str(raiz)])
    out = capsys.readouterr().out

    assert "CENSO archivos=0" in out and "omitidos=2" in out, out


def test_el_json_declara_el_denominador_completo(tmp_path, capsys):
    raiz = tmp_path / "mixto"
    _escribe(raiz, "app/limpio.py", LIMPIO)
    _escribe(raiz, "build/otro.py", PROYECTA_CON_PERDIDA)
    _escribe(raiz, ".venv/lib/paquete.py", PROYECTA_CON_PERDIDA)

    main([str(raiz), "--json"])
    d = json.loads(capsys.readouterr().out)

    assert d["archivos_medidos"] == 1, d["archivos_medidos"]
    assert d["archivos_omitidos"] == 2, d["archivos_omitidos"]
    assert d["omitidos_por"] == {"build": 1, ".venv": 1}, d["omitidos_por"]
    assert d["archivos"] == d["archivos_medidos"], "la llave vieja no se mueve"


def test_un_fichero_pedido_por_su_nombre_no_lo_filtra_su_ruta(tmp_path, capsys):
    """``fiber-ast-lint .venv/lib/x.py`` mide: la ruta la eligio el lector."""
    raiz = _solo_bajo_filtros(tmp_path)
    explicito = raiz / ".venv" / "lib" / "paquete.py"

    codigo = main([str(explicito)])
    out = capsys.readouterr().out

    assert codigo == RC_CANDIDATO, "un fichero explicito es un universo de uno"
    assert "CENSO archivos=1" in out and "omitidos=0" in out, out


def test_el_denominador_no_inventa_omitidos_en_un_arbol_limpio(tmp_path):
    raiz = tmp_path / "limpio"
    _escribe(raiz, "app/limpio.py", LIMPIO)

    d = construir(str(raiz), interproc=False)

    assert d["archivos"] == 1
    assert d["omitidos"] == 0
    assert d["omitidos_por"] == {}

    assert main([str(raiz)]) == RC_OK


def test_el_denominador_cierra_con_las_fallas_del_lector(tmp_path, capsys):
    """``|U| = medidos + omitidos + fallas``: lo que hace auditable el denominador.

    Un modulo que no compila no es medido ni omitido, y hasta aqui se caia de las
    dos columnas: el informe podia cuadrar consigo mismo y no con el arbol. El
    tercer sumando se lee del informe, no se despeja restando.
    """
    raiz = tmp_path / "roto"
    _escribe(raiz, "app/limpio.py", LIMPIO)
    _escribe(raiz, "app/roto.py", "def (:\n")
    _escribe(raiz, ".venv/lib/paquete.py", PROYECTA_CON_PERDIDA)

    codigo = main([str(raiz), "--json"])
    d = json.loads(capsys.readouterr().out)
    en_disco = len(list(raiz.rglob("*.py")))

    assert codigo == RC_CONSERVACION, "un fichero roto no es un universo vacio"
    assert d["fallas"] == 1, d["fallas"]
    assert d["archivos_medidos"] + d["archivos_omitidos"] + d["fallas"] == en_disco == 3
