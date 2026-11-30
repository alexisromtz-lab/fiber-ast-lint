# Oráculo externo — 29-Nov-2026

Qué mide este archivo: si el denominador que el censo publica es el universo real, sobre
poblaciones que ya están en disco. Dos lectores independientes por fila: el del artefacto
(`archivos_medidos` + `archivos_omitidos`, medido por `cli._omitidos`) y un `os.walk` que sólo
ignora `.git`. Si los dos discrepan, la fila está mal: el árbol manda, no el informe.

## Lo que no se midió, y la causa medida

Los seis repositorios que el plan nombra — `tiangolo/sqlmodel`, `litestar-org/litestar`,
`prefecthq/prefect`, `encode/databases`, `strawberry-graphql/strawberry`,
`fastapi-users/fastapi-users` — quedan **`NO_MEDIDO` por red**, no por falta de instrumento.
Cuatro sondas `curl` del 29-Nov-2026 entre las 12:10 y las 12:30, con la máquina además cargada
por un build ajeno (`/private/tmp/venv-build`, ~130 % de CPU entre VS Code y el runtime):

| sonda | velocidad medida |
|---|---|
| `codeload.github.com` (tarball de un repo) | 6,9 KB/s |
| `raw.githubusercontent.com` (un archivo) | 21 KB/s |
| `pypi.org/simple/` (índice) | 28 B/s |
| `api.github.com` (metadatos) | 253 B/s |

Un `git clone --depth 1` de `tiangolo/sqlmodel` llegó a 2,2 MB en 14 min (~0,4 KB/s de media).
Con ese enlace, clonar seis árboles es un turno perdido, no una medición. **No se convierte en
cero**: se reproduce cuando el enlace se recupere, con el mismo binario y el mismo comando:

```bash
mkdir -p /tmp/oraculo-fiber && cd /tmp/oraculo-fiber
for r in tiangolo/sqlmodel litestar-org/litestar prefecthq/prefect \
         encode/databases strawberry-graphql/strawberry fastapi-users/fastapi-users; do
  git clone --depth 1 "https://github.com/$r.git" "$(basename "$r")"
done
for d in */; do
  uvx --from git+https://github.com/alexisromtz-lab/fiber-ast-lint@v0.7.0 \
      fiber-ast-lint "$d" --json \
    | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["archivos_medidos"], d["archivos_omitidos"], d["omitidos_por"])'
done
```

## Población A — doce ruedas publicadas (instalado, sin `.venv`)

Artefactos de PyPI, huella verificada antes de medir. Aquí el filtro no tiene nada que tragar:
`omitidos = 0` en las doce filas, y coincide con el `os.walk`.

| rueda | existe | medido | omitido | formas nombradas | s |
|---|---|---|---|---|---|
| astroid 4.3.4 | 97 | 97 | 0 | `SELECCION_COLUMNA_BUCLE` 5 | 9,9 |
| black 26.10.1 | 42 | 42 | 0 | `SELECCION_COLUMNA_BUCLE` 2 | 14,7 |
| dill 0.4.1 | 46 | 46 | 0 | — | 8,3 |
| flake8 7.5.0 | 33 | 33 | 0 | `SELECCION_COLUMNA_BUCLE` 1 | 5,3 |
| isort 9.0.2 | 45 | 45 | 0 | `PROYECCION_ARRIBA_CON_PERDIDA` 2 · `PROYECCION_VISIBLE` 2 | 8,2 |
| jsonschema 4.26.0 | 37 | 37 | 0 | — | 9,1 |
| mypy 2.4.1 | 336 | 336 | 0 | `SELECCION_COLUMNA_BUCLE` 24 · `PROYECCION_ARRIBA_CON_PERDIDA` 2 | 175,9 |
| platformdirs 4.14.8 | 15 | 15 | 0 | — | 3,1 |
| pydantic 2.14.4 | 106 | 106 | 0 | `SELECCION_COLUMNA_BUCLE` 10 | 34,6 |
| pyflakes 4.1.0 | 23 | 23 | 0 | — | 3,6 |
| pylint 4.1.4 | 189 | 189 | 0 | `SELECCION_COLUMNA_BUCLE` 2 | 50,8 |
| tomlkit 0.15.3 | 12 | 12 | 0 | `SELECCION_COLUMNA_BUCLE` 1 | 5,0 |
| **suma** | **981** | **981** | **0** | SCB 45 · otras 6 | 328,5 |

En las doce ruedas `medido == find`, así que la identidad de la sección siguiente obliga
`fallas = 0`; no se mide ahí porque no hay nada que medir, y no se presenta como medición.

## Población B — checkouts con `.venv`: la mitad que el filtro tira

Aquí sí hay denominador escondido, y es la mayoría del árbol. Antes de 0.7.0 el informe decía
`archivos=0` y callaba las dos cifras que lo explican.

La columna `find` es el lector independiente del artefacto (`find <árbol> -name '*.py' | wc -l`,
sin exclusiones, así que incluye `__pycache__` y `.git` como los incluye `_fuentes`). La tabla
cierra: **`find` = medidos + omitidos + fallas**, sin resto.

| checkout | `find` | medido | omitido | fallas | traga | qué segmento |
|---|---|---|---|---|---|---|
| fiber-ast-lint | 536 | 60 | 476 | 0 | 88,8 % | `.venv` 466 · `build` 10 |
| free-claude-code | 3 890 | 295 | 3 589 | 6 | 92,3 % | `.venv` 3 589 |
| frontera-runner | 496 | 21 | 475 | 0 | 96,0 % | `.venv` 466 · `build` 9 |
| **suma** | **4 922** | **376** | **4 540** | **6** | 92,2 % | — |

Los seis módulos que no compilan en `free-claude-code` son la razón de que exista el tercer
sumando: sin él la fila sumaba 3 884 contra 3 890 en el árbol, y el informe cuadraba consigo
mismo. `fiber-ast-lint` y `frontera-runner` se midieron dos veces con el mismo resultado.

`platino-labs` (16 GB, 63 772 `.py`) y `litellm-ttl` (7,0 GB, 9 051 `.py` elegibles) quedan
`NO_MEDIDO` en este turno: la corrida se detuvo a los cuatro minutos sin publicar fila, y el
primer árbol es de otra pestaña. Reproducible con el comando de arriba; no se publica cifra,
porque no hay cifra.

## Adjudicación: qué candidato es colisión y qué no

De los 45 `SELECCION_COLUMNA_BUCLE` de la población A se adjudicaron 15 (33 %), por lectura del
sitio, no por el nombre de la forma.

| locus | veredicto | por qué |
|---|---|---|
| `astroid/nodes/node_classes.py:890,904,919` | sin pérdida | la gramática prohíbe dos parámetros con el mismo nombre: la clave es inyectiva |
| `astroid/nodes/node_classes.py:1784,1789` | sin pérdida | la clave es un nodo AST, no un valor: identidad, cada ocurrencia distinta |
| `black/parsing.py:113,132` | sin pérdida | ramas excluyentes del mismo `try`: sólo una escribe |
| `tomlkit/container.py:151` | sin pérdida | recorre `self._map`, que ya es un mapa: sus claves son únicas por construcción |
| `pylint/pyreverse/writer.py:77` | sin pérdida | `fig_id` es único por módulo |
| `pylint/checkers/stdlib.py:904` | pérdida benigna | repetir `@x` escribe el mismo par `(nodo, HIGH)`: la clave repetida no cambia el valor |
| `flake8/plugins/finder.py:327` | **colisión real** | `entry_name` viene de `importlib.metadata`: dos distribuciones registran el mismo nombre en `flake8.report` y la segunda pisa la primera sin aviso |
| `pydantic/v1/env_settings.py:194,204,206,209` | **colisión real** | `field.alias` lo declara el usuario y pydantic v1 no comprueba que dos campos no compartan alias: el segundo pisa al primero en `d` |

Cinco de quince son pérdida —cuatro loci de un mismo peligro y uno de otro—, diez no lo son. La
tasa no se extrapola a los treinta restantes: quedan `NO_MEDIDO`, y un candidato sin adjudicar no
es un defecto ni una falsa alarma.

## Cómo se reproduce una fila

```bash
cd /Users/marlene/fiber-ast-lint
PYTHONPATH=src .venv/bin/python -m fiber_ast_lint.cli /tmp/censo-replay/astroid-4.3.4 --json |
  python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["archivos_medidos"], d["archivos_omitidos"], d["omitidos_por"])'
# 97 0 {}
```

El `os.walk` que verifica la fila, en una línea:

```bash
find /tmp/censo-replay/astroid-4.3.4 -name '*.py' -not -path '*/.git/*' | wc -l   # 97
```

Ruedas y árboles de esta corrida en `/tmp/censo-replay` (doce ruedas, huella verificada): directorio
de trabajo, no se versiona. Lo versionado es la tabla y el comando que la recalcula.
