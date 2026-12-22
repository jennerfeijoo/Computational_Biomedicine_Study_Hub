# DM857 / DS830 · Python y defensa individual de Sandpile

## Cómo comprobar si puedes trabajar sin ayuda

Haz una primera pasada sin soluciones. Predice la salida en papel, escribe una versión desde un archivo vacío y cambia un requisito. Anota qué prueba falló, por qué y qué cambiaste. Repite al día siguiente sin consultar tu primera solución.

| Módulos | Tarea de salida | Comprueba tu respuesta |
|---|---|---|
| 01–03 | Lee una orden con dos enteros y rechaza dimensiones inválidas antes de modificar el estado. | Prueba una entrada vacía, un cero, un decimal y dos enteros positivos. Una orden inválida debe permitir reintentar. |
| 04–05 | Separa el análisis del texto de la operación. Devuelve una pareja o lanza ValueError. | Distingue el índice 0 de None. Completa m04.p02 y m05.p04 en Práctica. |
| 06–07 | Construye una cuadrícula y un diccionario de frecuencias de alturas. | Cambiar una celda no altera otra fila. La suma de frecuencias es filas × columnas. Haz m06.p04, m06.p07 y m07.p04. |
| 08 | Importa enteros de un CSV y notifica la fila errónea. | Prueba una celda vacía y un archivo inexistente. Distingue ValueError de FileNotFoundError. |
| 09–10 | Cuenta hojas a mano y con recursión. | Haz m09.p04 y m10.p04. Una raíz sola tiene una hoja. Explica por qué un grafo con ciclos requiere controlar las revisitas en una búsqueda. |
| 11–12 | Sustituye una estrategia de relajación sin modificar el modelo. | La pila de trabajo admite duplicados. Explica por qué descartar para siempre un nodo visitado sería incorrecto aquí. |
| 13–14 | Comprueba el balance con una matriz pequeña y escribe pruebas independientes. | Una segunda relajación sin añadir granos devuelve (0, 0). Distingue contadores acumulados y resultados por llamada. |

En Ejemplos, busca los casos de decoradores, esquina, pila, propiedad, matriz y mediciones. Las siete prácticas de la tabla tienen pruebas visibles y ocultas. Estas comprueban resultados en casos concretos. Justifica además cómo funciona tu algoritmo y qué coste tiene.

## Laboratorio local

Los ejemplos marcados **Python local** requieren un intérprete fuera del laboratorio integrado. Trabaja en una carpeta de práctica vacía. En Windows puedes usar `py -3.11` si tienes esa versión instalada, o `python` desde el entorno del Hub. Para ejemplos científicos instala las bibliotecas indicadas por sus imports en un entorno virtual. Los ejemplos de pytest se ejecutan guardándolos en un archivo test_ejemplo.py y usando `python -m pytest -q`. Algunos fragmentos requieren preparar datos, rutas o módulos auxiliares.

Para la fase 2 usa **unittest**. Prueba primero este ejercicio independiente. Guarda el bloque en test_balance.py y ejecuta `python -m unittest -v` en la misma carpeta.

```python
import unittest


def conserved(before: list[int], after: list[int], lost: int) -> bool:
    """Check mass across one relaxation with no new input."""
    return sum(before) == sum(after) + lost


class BalanceTests(unittest.TestCase):
    def test_corner(self) -> None:
        self.assertTrue(conserved([4, 0, 0, 0], [0, 1, 1, 0], 2))

    def test_missing_loss(self) -> None:
        self.assertFalse(conserved([4], [0], 0))

    def test_mass_alone_is_insufficient(self) -> None:
        self.assertTrue(conserved([4], [4], 0))
        self.assertFalse(all(h < 4 for h in [4]))
```

Cambia el signo + por −. Predice qué prueba falla. La primera detecta el error, mientras que las otras dos usan pérdida cero. Añade una prueba que detecte una distribución equivocada con masa correcta. En una cuadrícula 2 × 2, [0, 2, 0, 0] también conserva la masa con dos pérdidas, pero viola la regla de reparto.

### CSV y HDF5 como práctica complementaria de M08

Guarda esta muestra en alturas.csv y léela con el módulo csv. El encabezado contiene nombres y las celdas llegan como texto.

```csv
node,height
0,3
1,0
```

```python
import csv

with open("alturas.csv", newline="", encoding="utf-8") as source:
    heights = []
    for line, row in enumerate(csv.DictReader(source), start=2):
        try:
            heights.append(int(row["height"]))
        except (ValueError, TypeError) as error:
            raise ValueError(f"Fila {line}") from error
print(heights)
```

Salida esperada [3, 0]. Cambia la última fila a 1,x para provocar ValueError en la fila 3. Un encabezado sin height produce KeyError. Añade una validación de encabezado y otra para rechazar negativos. El gestor with cierra el archivo incluso si se propaga una excepción.

En HDF5, los grupos organizan conjuntos de datos con forma y tipo. Con h5py instalado localmente, añade el siguiente bloque. El modo x protege un archivo existente. Usa un nombre nuevo si repites la prueba.

```python
import h5py

with h5py.File("practice.h5", "x") as store:
    group = store.create_group("run")
    group.create_dataset("height", data=heights)
with h5py.File("practice.h5", "r") as store:
    values = store["run/height"]
    print(values.shape, values[:1].tolist())
```

Espera (2,) y [3]. Explica por qué leer una porción puede ser preferible a cargar todo el conjunto. Reserva h5py y las bibliotecas científicas para ejercicios externos al proyecto.

## Del tablero al grafo

1. **Fase 1.** En una cuadrícula 3 × 3 coloca cuatro granos en el centro. El recorrido por filas visita 0, 1, 2, 3, 4 y, tras la caída, reanuda en 1 y llega hasta 8. Son 13 inspecciones de barrido. Quedan granos en 1, 3, 5 y 7. Explica por qué volver solo al oeste puede omitir el norte.
2. **Fase 2.** En una cuadrícula 3 × 4, la fila 1 y columna 2 dan el índice 6 y la posición gráfica (2, 1). Sus vecinos son 2, 5, 7 y 10. En general, el barrido vuelve al mínimo entre el propio índice y todos los vecinos. En un grafo aleatorio puede retroceder mucho más.
3. **Responsabilidades.** Node conoce índices y descuenta el umbral. Devuelve la pérdida. Relaxer tiene acceso a los demás nodos y reparte. Sandpile acumula resultados y entrega copias de las listas a la vista. Comprueba que cambiar una lista de vecinos devuelta no cambie el modelo. El umbral es el grado incluyendo las salidas. Rechaza un nodo sin aristas o con salidas negativas.
4. **Polimorfismo.** Relaxer hereda de ABC. Declara name con @property encima de @abstractmethod y relax como método abstracto. ScanRelaxer y StackRelaxer cumplen la misma interfaz. Explica por qué una subclase sin relax no puede instanciarse. Distingue la fábrica @classmethod que recibe cls de un método que modifica self.
5. **Equivalencia.** Crea dos pilas independientes con idénticas entradas. Compara alturas, caídas, pérdidas y estabilidad. En 1 × 1 con nueve granos deben quedar uno, dos caídas y ocho pérdidas. Conecta cada nodo al sumidero mediante algún camino para garantizar la terminación. El orden de ejecución puede variar.

### Experimento y defensa

- Cuenta por separado visitas del barrido, pasada inicial de la pila, extracciones y comprobaciones locales de inestabilidad. Define qué cuentas antes de comparar. En 3 × 3 con cuatro granos centrales hay nueve visitas iniciales de la pila y una extracción. Ningún vecino se vuelve inestable.
- Cronometra solo relax con time.perf_counter(). Reconstruye y carga el modelo antes de cada repetición. Conserva el mínimo de tres tiempos por condición. Registra también las caídas y divide cada medida por la anterior.
- Fija el lado en 61 y usa 500, 1000, 2000 y 4000 granos. Luego fija 1000 granos y usa lados 31, 61 y 121. Duplicar el lado casi cuadruplica el número de nodos. Una pasada lineal en nodos es cuadrática en el lado. Comprueba si el patrón cabe sin tocar los bordes.
- Compara tiempo de scan dividido por tiempo de stack en 61 × 61 con 1000 granos y en el grafo aleatorio de 2000 nodos, grado medio 6, semilla 1 y 500 granos. Relaciona el resultado medido con los saltos de índice. Identifica el equipo usado.
- Prepara dos tablas con razones, dos gráficos con ambas estrategias y los dos factores de ralentización. Ensaya explicar en inglés una decisión, una prueba que podría refutarla y una limitación. Cambia en directo >= por > y localiza la prueba que falla al alcanzar exactamente el umbral.

Para la entrega de fase 2 revisa el enunciado original. El informe en inglés tiene un máximo de ocho páginas, debe poder imprimirse en blanco y negro e incluir diagrama de clases, diseño, pruebas, resultados y una observación del grafo. Documenta las interfaces y tipos. Usa la biblioteca estándar y el paquete suministrado sin modificar. Matplotlib se limita a sandpile_cli.py y experiment.py.

## Alcance y fuentes

Revisión de la secuencia DM857 en 22b50ac. Contenía 120 bloques conceptuales, 78 ejemplos, 173 prácticas y 404 preguntas del banco. De los ejemplos en español, 57 coincidieron con su salida y 21 quedaron fuera del ejecutor integrado. La ampliación aporta seis ejemplos ejecutables y eleva de dos a siete los retos con pruebas visibles y ocultas. Las cifras describen cobertura, no dominio individual.

Base docente de otoño de 2026: presentación DM857/DS830, matriz de evaluación, Phase 1, Phase 2 §§2–8, presentación de objetos y apuntes sobre clases, dataclasses, decoradores, comprensiones, recursión, None, excepciones, CSV y HDF5. Texto de referencia de Gries, Campbell y Montojo, *Practical Programming*, edición Python 3.6, especialmente diseño de funciones, algoritmos, búsqueda, ordenación y pruebas. La versión de Python para ejecutar el Hub es 3.11 o posterior.

Consulta técnica: [unittest](https://docs.python.org/3/library/unittest.html), [ABC](https://docs.python.org/3/library/abc.html) y [h5py](https://docs.h5py.org/en/stable/quick.html). Esta guía no sustituye los archivos suministrados ni acredita equivalencia con todas las hojas semanales.
