"""Small executable transfer tasks for the 2026 programming course."""

from dataclasses import replace

from ..localized_models import LocalizedLearningModule, LocalizedWorkedExample
from .authoring import example, t

_CASES = {
    "dm857.m04": example(
        "m04.project.decorator",
        ("Decoradores y None", "Decorators and None", "Dekoratorer og None"),
        ("Borra return dentro de wrapped. ¿Qué cambia?",
         "Remove return inside wrapped. What changes?",
         "Fjern return i wrapped. Hvad ændrer sig?"),
        (("El decorador recibe una función y devuelve otra.",
          "The decorator takes a function and returns another.",
          "Dekoratoren tager en funktion og returnerer en anden."),),
        """def checked(fn):
    def wrapped(n):
        if n < 0:
            raise ValueError(n)
        return fn(n)
    return wrapped

@checked
def grains(n):
    return 4 * n

print(grains(0), grains(2))""",
        "0 8",
        ("@checked equivale aquí a grains = checked(grains). Sin return se pierde incluso el cero válido y se obtiene None.",
         "@checked here means grains = checked(grains). Without return even the valid zero becomes None.",
         "@checked svarer her til grains = checked(grains). Uden return bliver selv et gyldigt nul til None."),
    ),
    "dm857.m06": example(
        "m06.project.corner",
        ("Una esquina", "A corner", "Et hjørne"),
        ("Predice la pérdida en una esquina de 2 × 3. Prueba después 1 × 1.",
         "Predict the loss at a 2 × 3 corner. Then try 1 × 1.",
         "Forudsig tabet i et hjørne på 2 × 3. Prøv så 1 × 1."),
        (("Crea filas independientes y valida los límites antes de indexar.",
          "Build independent rows and check bounds before indexing.",
          "Lav uafhængige rækker og tjek grænser før indeksering."),),
        """rows, cols = 2, 3
grid = [[0] * cols for _ in range(rows)]
grid[0][0] = 4
grid[0][0] -= 4
lost = 0
for r, c in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
    if 0 <= r < rows and 0 <= c < cols:
        grid[r][c] += 1
    else:
        lost += 1
print(grid, lost)
assert sum(map(sum, grid)) + lost == 4""",
        "[[0, 1, 0], [1, 0, 0]] 2",
        ("En 1 × 1 se pierden cuatro. Un índice negativo válido enviaría arena al lado opuesto.",
         "A 1 × 1 loses four. A valid negative index would send sand to the opposite side.",
         "Et 1 × 1 felt mister fire. Et gyldigt negativt indeks ville sende sand til den modsatte side."),
    ),
    "dm857.m11": example(
        "m11.project.stack",
        ("Entradas repetidas", "Duplicate entries", "Dubletter på stakken"),
        ("Un nodo solo tiene cuatro aristas al sumidero. ¿Cuántas veces cae con nueve granos?",
         "One node has only four sink edges. How often does it topple with nine grains?",
         "En knude har kun fire kanter til afløbet. Hvor mange gange vælter den med ni korn?"),
        (("Distingue extraer un índice de efectuar una caída.",
          "Distinguish popping an index from toppling a node.",
          "Skeln mellem at fjerne et indeks og at vælte en knude."),),
        """heights = [9]
pending = [0, 0, 0]
events = []
while pending:
    v = pending.pop()
    while heights[v] >= 4:
        heights[v] -= 4
        events.append(v)
print(heights, events)""",
        "[1] [0, 0]",
        ("La primera extracción resuelve ambas caídas. Las demás ya no hacen nada. Prueba pending = [0] y cambia while por if.",
         "The first pop handles both topplings. Later pops do nothing. Try pending = [0] and replace the inner while with if.",
         "Første udtagning klarer begge væltninger. Resten gør intet. Prøv pending = [0] og erstat den indre while med if."),
    ),
    "dm857.m12": example(
        "m12.project.node",
        ("Propiedad calculada", "Computed property", "Beregnet egenskab"),
        ("¿Qué cambia al pasar de una cuadrícula a un grafo?",
         "What changes when moving from a grid to a graph?",
         "Hvad ændrer sig fra gitter til graf?"),
        (("Cuenta vecinos y aristas al sumidero por separado.",
          "Count neighbours and sink edges separately.",
          "Tæl naboer og kanter til afløbet hver for sig."),),
        """from dataclasses import dataclass

@dataclass
class Links:
    neighbours: tuple
    sink_edges: int

    @property
    def threshold(self):
        return len(self.neighbours) + self.sink_edges

    @classmethod
    def corner(cls):
        return cls((1, 3), 2)

print(Links.corner().threshold, Links((1,), 1).threshold)""",
        "4 2",
        ("cls construye la instancia. La propiedad calcula el umbral al leerlo. Añade validación para rechazar cero aristas o pérdidas negativas.",
         "cls constructs the instance. The property computes the threshold on access. Add checks for zero edges or negative sink counts.",
         "cls opretter objektet. Egenskaben beregner tærsklen ved læsning. Afvis nul kanter eller et negativt antal afløbskanter."),
    ),
    "dm857.m13": example(
        "m13.project.matrix",
        ("Matriz de redistribución", "Redistribution matrix", "Omfordelingsmatrix"),
        ("Dos nodos unidos tienen una salida cada uno. Calcula h − Lq.",
         "Two connected nodes have one sink edge each. Compute h − Lq.",
         "To forbundne knuder har hver én afløbskant. Beregn h − Lq."),
        (("La diagonal es el umbral y −1 representa una conexión. q cuenta caídas.",
          "The diagonal is the threshold and −1 denotes a link. q counts topplings.",
          "Diagonalen er tærsklen og −1 er en kant. q tæller væltninger."),),
        """h = [3, 0]
L = [[2, -1], [-1, 2]]
q = [1, 0]
delta = [sum(a*b for a, b in zip(row, q)) for row in L]
after = [x-d for x, d in zip(h, delta)]
print(delta, after, sum(h)-sum(after))""",
        "[2, -1] [1, 1] 1",
        ("La primera columna resta dos al origen y añade uno al vecino. Se pierde uno. Comprueba q = [1, 1] con h = [3, 1].",
         "The first column removes two at the source and adds one next door. One is lost. Check q = [1, 1] with h = [3, 1].",
         "Første søjle fjerner to ved kilden og giver naboen ét. Ét går tabt. Prøv q = [1, 1] med h = [3, 1]."),
    ),
    "dm857.m14": example(
        "m14.project.ratios",
        ("Mediciones comparables", "Comparable timings", "Sammenlignelige tider"),
        ("Con tiempos ficticios en ms, estima el crecimiento al duplicar la entrada.",
         "Estimate growth on doubling input with fictional times in ms.",
         "Anslå væksten ved fordobling med fiktive tider i ms."),
        (("Usa el mínimo de tres repeticiones independientes por tamaño.",
          "Use the minimum of three independent runs per size.",
          "Brug minimum af tre uafhængige målinger pr. størrelse."),),
        """runs = [[3, 2, 4], [9, 8, 10], [34, 33, 32]]
best = [min(group) for group in runs]
print(best, [b/a for a, b in zip(best, best[1:])])""",
        "[2, 8, 32] [4.0, 4.0]",
        ("Compatible con crecimiento cuadrático en la variable duplicada. No lo demuestra. Recrea la pila antes de cronometrar solo relax.",
         "Consistent with quadratic growth in the doubled variable, not proof. Rebuild the pile before timing relax alone.",
         "Foreneligt med kvadratisk vækst i den fordoblede variabel, men intet bevis. Genskab bunken før du kun måler relax."),
    ),
}

_LOCAL = {
    "read-nonempty-lines", "parse-csv", "write-summary", "stack-class",
    "bounded-buffer", "m11.bg.e01", "validated-counter", "temperature-property",
    "iterable-collection", "composition", "m12.bg.e01", "array-standardization",
    "broadcast-centering", "dataframe-filter", "safe-merge", "reproducible-plot",
    "m13.bg.e01", "m14.e01", "m14.e02", "m14.e03", "m14.e04",
}


def _label(item: LocalizedWorkedExample) -> LocalizedWorkedExample:
    if item.example_id not in _LOCAL:
        return item
    p = item.problem
    return replace(item, problem=t(
        "Python local · Fuera del laboratorio integrado. " + p.spanish,
        "Local Python · Outside the built-in lab. " + p.english,
        "Lokal Python · Uden for det indbyggede laboratorium. " + p.danish,
    ))


def extend(module: LocalizedLearningModule) -> LocalizedLearningModule:
    """Keep old examples in order and append the module's transfer task."""
    items = tuple(_label(item) for item in module.worked_examples)
    if module.module_id in _CASES:
        items += (_CASES[module.module_id],)
    return replace(module, worked_examples=items)
