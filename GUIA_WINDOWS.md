# Abrir Study Hub en Windows

## Primera apertura

1. Instala Python 3.12 o 3.11 de 64 bits con el lanzador `py` si aún no lo tienes.
2. Abre la carpeta de la versión corregida que contiene `pyproject.toml`. Si usas el ZIP, extráelo antes.
3. Haz doble clic en **Abrir-Study-Hub.cmd**. La primera vez prepara el entorno local `.venv` e instala PySide6. Necesitas internet para esa instalación. Deja abierta la consola mientras estudias.
4. En las siguientes sesiones vuelve a hacer doble clic en el mismo archivo. Puedes crear un acceso directo en el escritorio sin mover el archivo de su carpeta.

## Dónde estudiar

- **Ruta de aprendizaje → Practicar este objetivo** abre preguntas sobre la competencia indicada. El selector de la pestaña Evaluación permite trabajar cualquier objetivo del módulo. En cada pregunta elige tu respuesta e indica tu confianza antes de comprobarla.
- **Inicio → Objetivos con aciertos espaciados** cuenta objetivos en los que has acertado dos actividades diferentes con 24 horas o más de separación, sin pistas ni solución. Es un historial de recuperaciones, no una calificación. La repetición correcta de una misma pregunta en menos de 24 horas queda registrada sin aumentar la estimación ni aplazar el repaso.
- **Inicio → Materiales de clase** busca en la carpeta local de la asignatura por nombre y tema. Puedes cambiar la carpeta raíz. Los nombres permiten estimar el tema y ocultar posibles soluciones. Revisa cada documento antes de usarlo.
- **Repaso** combina los objetivos vencidos y permite retomar la sesión. Al cambiar las actividades de un objetivo, una sesión a medias de la versión anterior puede dejar de ser compatible. Los intentos registrados se conservan.

- **Inicio** permite reanudar la última sección de cada curso. El contador registra preguntas distintas contestadas en el banco del curso y la práctica mixta sin conexión. Repetir una pregunta no aumenta el contador. Es una medida de práctica, independiente del dominio y las notas.
- **Evaluaciones → BMB830 → Examen oral** conserva las 12 preguntas en inglés y añade práctica del temario. Sortea una pregunta, inicia el cronómetro y explica tu respuesta. El aviso cambia a los 7 y 10 minutos. Después puedes consultar la guía sin IA. La guía es orientativa.
- **Evaluaciones → BMB830 → R · 47 ejercicios** abre las preguntas, soluciones y 52 figuras sin conexión. Intenta primero el ejercicio y activa **Mostrar solución** para contrastar tu respuesta. Las notas, la visibilidad de la solución y la casilla **Revisado** se guardan por ejercicio. El visor muestra resultados del documento original y no ejecuta su código.
- **Evaluaciones → Práctica mixta** permite seleccionar módulos de una asignatura. Pulsa **Practicar sin conexión** para combinar preguntas del banco. Se recuerda la sesión en curso por asignatura, en el idioma en el que comenzó. Iniciar otra tanda del mismo curso reemplaza la tanda activa y mantiene los intentos registrados.
- **Tarjetas de memoria** permite repasar conceptos sin descargar un modelo. **Glosario** busca palabras con o sin tildes y abre el módulo relacionado.

## Instalación manual y comprobaciones

Abre PowerShell en la carpeta de la aplicación. Estos comandos no requieren activar scripts de PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\Abrir-Study-Hub.cmd --check
.\.venv\Scripts\python.exe -m computational_biomedicine_study_hub.application
```

Si tienes Python 3.11, utiliza `py -3.11`. Si el lanzador muestra un error de instalación, ejecuta los comandos de uno en uno para ver el mensaje completo. Si copiaste un entorno virtual desde otro equipo, cambia el nombre de la carpeta `.venv` y vuelve a abrir el lanzador.

## R y archivos de clase opcionales

Abre **Comprobar-R.cmd** para comprobar los nueve paquetes y las cinco matrices de BMB830. El diagnóstico reconoce una biblioteca opcional `.Rlib` dentro de la carpeta de la aplicación y la biblioteca de tu versión de R en Windows. Solo modifica las rutas de búsqueda durante la comprobación. Puedes pasarle otra ruta a la carpeta EXERCISES como primer argumento. Para estudiar con una consola de R desde la carpeta de la aplicación, ejecuta `if (dir.exists(".Rlib")) .libPaths(c(normalizePath(".Rlib"), .libPaths()))`.

Los laboratorios integrados ejecutan ejemplos breves y editables de R base y Python. Para trabajos que requieran paquetes científicos, archivos o proyectos completos, utiliza tu entorno de confianza. Revisa antes el código externo. Los límites de la aplicación no aíslan código hostil.

Los ejemplos ejecutables de los módulos de bioestadística necesitan R con `Rscript` en la variable PATH. Para comprobar los archivos de los ejercicios de clase, sustituye la ruta de ejemplo por la carpeta que contiene los CSV y el auxiliar de R.

```powershell
Rscript --version
Rscript --vanilla .\tools\check_bmb830.R "D:\MSC_COMPUTATIONAL_BIOMEDICINE\CURSOS\Biostatistics R I\EXERCISES"
```

El diagnóstico revisa nueve paquetes, dimensiones y valores ausentes de cinco tablas, y la presencia de `FcmClustPEst.R`. No ejecuta el auxiliar. El archivo `DataTable.csv` usa tabuladores y dos filas de encabezado. Los ejercicios 7.4 y 7.5 usan un CSV con cuatro columnas **Control** y cuatro **Treatment 1**. Confirma los metadatos antes de dar significado biológico a esas etiquetas.

Si faltan paquetes para practicar por tu cuenta en R, instala solo los necesarios desde la consola de R. El siguiente ejemplo prepara los dos paquetes de Bioconductor usados en los ejercicios 6.2, 6.3 y 7.3.

```r
if (!requireNamespace("BiocManager", quietly = TRUE)) install.packages("BiocManager")
BiocManager::install(c("Mfuzz", "preprocessCore"), update = FALSE, ask = FALSE)
```

## Tutor opcional

En **Configuración** selecciona un modelo de conversación disponible y pulsa **Guardar**. Si falta el modelo predeterminado en el servidor local, el tutor intenta usar `qwen3:14b` o `qwen3:8b` si ya están instalados. Los modelos de vectores conocidos, como `bge-m3`, se excluyen del selector de conversación. Las explicaciones generadas requieren comprobación y no modifican tu dominio. No necesitas descargar modelos para las sesiones de evaluación, práctica local o repaso.

Con Ollama instalado, ejecuta `ollama list` en PowerShell. Si no hay modelos, la generación de respuestas y la revisión con IA no estarán disponibles. Puedes descargar el modelo sugerido con `ollama pull qwen3.5:9b-q8_0` si tienes espacio y memoria suficientes. En **Configuración** pulsa **Reconectar**, selecciona un modelo de conversación disponible y pulsa **Guardar**. Para trabajar localmente deja la dirección en `http://127.0.0.1:11434/api`.

## Actualizar sin perder el progreso

Cierra la aplicación antes de actualizar o copiar el perfil. Usa la misma cuenta de Windows. La carpeta del proyecto y `.venv` se pueden reemplazar sin borrar el perfil.

- En el Explorador abre `%APPDATA%\Jenner Feijoo\Computational Biomedicine Study Hub`. Copia la carpeta completa a un lugar privado. Incluye las bases SQLite, el diario, los trabajos, los archivos JSON y los laboratorios.
- Los ajustes, la ubicación de lectura y algunos borradores se conservan también en el Registro de Windows. Para guardar una copia privada en Documentos ejecuta el siguiente comando en PowerShell.

```powershell
reg.exe export "HKCU\Software\Jenner Feijoo\Computational Biomedicine Study Hub" "$env:USERPROFILE\Documents\StudyHub-$(Get-Date -Format yyyyMMdd-HHmmss).reg"
```

No subas estas copias al repositorio. Antes de restaurar, guarda el estado actual. Con la aplicación cerrada, recupera la carpeta de datos y abre únicamente el archivo `.reg` de tu propia copia si necesitas restaurar los ajustes. Importarlo puede reemplazar valores más recientes.

Si usaste Git y no tienes cambios locales, abre PowerShell en la carpeta del proyecto y ejecuta lo siguiente.

```powershell
git switch main
git pull --ff-only origin main
.\.venv\Scripts\python.exe -m pip install -e .
.\Abrir-Study-Hub.cmd
```

Si usaste el ZIP, extrae la nueva versión en otra carpeta y abre su lanzador.
