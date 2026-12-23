# Código del análisis: aéreo frente a terrestre (ROBOT-D-26-00978)

Generado el 19 de diciembre de 2026. Reproduce todas las cifras de los cinco documentos.

## Requisitos

Python 3.11 o posterior con `pandas`, `numpy`, `scipy`, `statsmodels` y `openpyxl`.
Probado con pandas 3.0.5, numpy 2.5.3, scipy 1.18.1, statsmodels 0.15.0.

## Orden de ejecución

Desde la carpeta que contiene `codigo/` y `resultados/`:

```
python3 codigo/build.py "Gráficas Arts TTA.xlsx" "17.Metanalisis.ipynb" resultados
python3 codigo/scenarios.py resultados      # tarda entre 1 y 2 minutos
python3 codigo/detail.py resultados
python3 codigo/power.py resultados
python3 codigo/candidates.py resultados
python3 codigo/make_xlsx.py resultados Tabla_revisada_TTA.xlsx
```

`build.py` necesita tu Excel y tu notebook originales (no van en este zip). Los demás
pasos solo necesitan `resultados/tabla_canonica.csv`, que sí va incluido, así que puedes
saltarte el primer paso.

## Qué hace cada script

| Script | Qué hace | Salida principal |
|---|---|---|
| `t7.py` | Transcripción manual de la Tabla 7 del manuscrito (63 filas) | se importa |
| `build.py` | Une Tabla 7, Excel y notebook; lista las discrepancias | `tabla_canonica.csv`, `build_log.txt` |
| `doubts.py` | Lista de dudas de codificación (nivel A y B) y líneas de trabajo repetidas | se importa |
| `stats_util.py` | Intervalos de Wilson y Newcombe, phi, factor de Bayes, potencia | se importa |
| `scenarios_lib.py` | Aplica correcciones a la tabla base | se importa |
| `scenarios.py` | Diez escenarios E0 a E9, variantes de "-" e indoor, 4.096 combinaciones de perspectiva, influencia de cada celda | `escenarios_*.csv`, `esc_E*.csv`, `multiverso_perspectiva.csv`, `influencia_una_celda.csv`, `punto_inflexion.csv` |
| `detail.py` | Tablas detalladas, corrección por comparaciones múltiples, análisis por línea de trabajo, comprobación de cifras del manuscrito | `detail_log.txt`, `rango_escenarios.csv` |
| `power.py` | Potencia y diferencia mínima detectable según el número de artículos terrestres | `potencia_*.csv` |
| `candidates.py` | Los 87 títulos de la muestra de OpenAlex con decisión de criba | `candidatos_terrestres.csv` |
| `make_xlsx.py` | Genera el Excel de entrega | `Tabla_revisada_TTA.xlsx` |

## Cómo cambiar la codificación y recalcular

Las correcciones no se aplican sobre la tabla: están en `doubts.py`, en la lista `D`.
Cada línea es `(número de fila, variable, valor nuevo, nivel, motivo)`.

- Para aceptar una duda de nivel B: cambia su `"B"` por `"A"`.
- Para rechazar una corrección de nivel A: cambia su `"A"` por `"B"` o borra la línea.
- Variables: `M1` a `M4` (0 o 1), `aer` (1 aéreo, 0 terrestre), `terr` (`off`, `out`, `uns`, `none`),
  `excl` (candidato a exclusión), `baja` (vuelo a baja altura).

Después vuelve a ejecutar `scenarios.py` y `detail.py`. El escenario E3 es "todas las de nivel A".

## Advertencias

- Ninguna corrección procede de la lectura del texto completo de los artículos: salen del título,
  del abstract (28 consultados) y del propio manuscrito. Son propuestas.
- La codificación de los candidatos terrestres es provisional y la hizo un modelo automático
  leyendo solo el abstract. No sirve como dato del artículo sin revisión tuya.
- Los test de permutación usan semillas fijas (7 y 11); la muestra de OpenAlex, la semilla 61226.
  OpenAlex cambia con el tiempo: una nueva consulta puede devolver otro marco muestral.
