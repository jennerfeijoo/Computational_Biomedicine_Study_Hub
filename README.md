# Computational Biomedicine Study Hub

Offline-first desktop study companion for the MSc in Computational Biomedicine at the University of Southern Denmark.

The application combines concise theory, worked examples, executable code, guided practice, objective assessment, persistent revision, written-response preparation, and retrieval-ready tutor material. Academic content is authored in Spanish, English, and Danish while preserving language-independent assessment identities.

## Abrir en Windows

Abre **Abrir-Study-Hub.cmd** con doble clic. Consulta la [guía de Windows](GUIA_WINDOWS.md) para la instalación, la práctica sin conexión, la comprobación de archivos de R y la copia del progreso.

## Study workflows

- Open any course from Home to resume the last module and section. Coverage counts distinct bank questions answered, independently from mastery.
- Use the glossary and flashcards to review localized concepts across 45 modules. Ollama can add cards to the local collection.
- Under Assessments, all four course workflows remain available alongside mixed practice. Select one or more modules to sample the 940-question offline bank or use optional generation.
- Under BMB830, switch between the [12 English oral questions and the 47 R exercises](docs/bmb830-exam-2026.md). The exercise viewer preserves the supplied solutions and 52 figures. It can hide solutions and save notes and review status per exercise.

## Current implementation

### Completed course content

- **DM857 — Introduction to Programming**
  - 14 modules with [Python practice and Sandpile oral rehearsal](docs/dm857-study.md)
  - Python foundations, control flow, functions, data structures, recursion, trees, abstract data types, object-oriented programming, scientific libraries, testing, debugging, and software quality
  - persistent five-milestone project-and-report preparation workflow
- **DM847 — Introduction to Bioinformatics**
  - 10 modules with [nine oral topics and a pancreatic islet rehearsal](docs/dm847-oral-2026.md)
  - Eight trilingual guided cases cover drift and HWE (M01), GWAS (M03), BLAST (M04), motif discovery (M08), network inference and enrichment (M09), single cells and classifiers (M10). These cases are separate from the graded bank.
  - molecular information, ontologies and databases, sequence scoring, pairwise alignment, hidden Markov models, suffix arrays and BWT, bacterial genetics, motif discovery, biological networks, and omics learning
  - persistent open-response and essay studio with one authored task per module

### BMB830 implementation in progress

- **BMB830 — Biostatistics in R I**
  - 12 complete modules
  - R objects and reproducible workflows
  - data quality, descriptive statistics, and scientific visualization
  - probability, sampling, and reference distributions
  - estimation, standard errors, and confidence intervals
  - hypothesis tests, type I and II errors, power, and effect sizes
  - independent, paired, and multi-group comparisons with assumptions and multiplicity control
  - correlation, association versus causation, and simple linear regression
  - confidence intervals for conditional means and individual prediction intervals
  - multiple regression, design matrices, adjusted coefficients, factors, reference levels, confounding, and collinearity
  - interactions, effect modification, group-specific slopes, centring, polynomial terms, and nested-model comparison
  - residual diagnostics, heteroscedasticity, leverage, Cook's distance, sensitivity analysis, information leakage, and out-of-sample validation
  - multivariate matrices, centring, scaling, distances, PCA, scores, loadings, explained variance, hierarchical clustering, and stability analysis
  - individual synthetic proteomics case with provenance, p-greater-than-n quality control, missingness, filtering, imputation, batch assessment, leakage-safe feature screening, and reproducible reporting
  - 192 stable objective-bank questions
  - optional editable R laboratories executed through a locally installed `Rscript`
  - conservative audit against the active public SDU specification and a separate master-level readiness matrix

The authored modules cover multivariate methods and a synthetic proteomics case. The oral simulator supports timed rehearsal and self-checks. External exercise files remain separate from the offline reader.

BMB830 does not include a group project, role allocation, collaborative submission, or group presentation. The public course description recommends discussion during exercise sessions but publishes an individual oral examination rather than a group-project assessment. All Study Hub activities for this course are individually completable.

### BMB831 authored course complete

- **BMB831 — Biostatistics in R II**
  - 9 complete trilingual modules
  - relational and longitudinal data engineering using Synthea as one bounded synthetic case
  - omics matrix quality control, normalization, differential modeling, multiplicity, multivariate analysis, and advanced visualization
  - versioned public transcriptomics and proteomics source contracts with snapshot and transition auditing
  - computational protein characterization using sequence, domain, annotation, experimental-structure, and predicted-structure evidence boundaries
  - biological interpretation through identifier mapping, universes, enrichment, pathways, networks, redundancy, and circularity checks
  - publication appraisal and a persistent ten-section individual English-report studio
  - 144 stable objective-bank questions
  - 18 editable deterministic base-R laboratories
  - [four public source contracts](docs/public-omics-snapshots.md) for Bioconductor airway, GEO GSE305298, UCSC Xena and ProteomeXchange PXD000001
  - conservative public audit: 14 covered, 1 partial attendance requirement, and 0 academic-content gaps

Synthea does not define the BMB831 curriculum and is never described as real-patient or omics evidence. Public datasets are registered as identifiable sources rather than bundled as mutable remote content. The application is academically complete against the active public description, but it cannot certify the official 80% tutorial participation threshold, reproduce private itslearning exercises or grading rubrics, or assign an official grade.

### Registered first-semester courses

- **DM857** — Introduction to Programming
- **DM847** — Introduction to Bioinformatics
- **BMB830** — Biostatistics in R I
- **BMB831** — Biostatistics in R II

## Main capabilities

- Immediate language switching between **ES**, **EN**, and **DK**
- Stable question and answer identities across translations
- Lazy construction of course modules and reader sections
- Guided practice, executable Python challenges, executable R examples, and objective assessments
- Persistent objective evidence, confidence, spaced review, and error notebook
- Resumable adaptive-review sessions across courses
- Persistent DM857 project-and-report preparation with repository evidence
- Persistent DM847 open responses and essay drafts
- Reproducible local Synthea snapshot inspection and patient-table derivation
- Optional local Ollama support for:
  - scientific-content review of open answers
  - writing revision that preserves the learner's valid ideas
  - thesis, structure, and draft development for essays
- Automated validation of content, localization, executable examples, UI behavior, persistence, and assessment integrity

## Individual oral-reasoning preparation

The application does not depend on speech recognition or attempt to grade pronunciation, fluency, or audio automatically. Oral preparation is instead decomposed into individually useful, inspectable activities:

- timed answer outlines;
- thesis–evidence–limitation structures;
- code, table, and figure interpretation;
- follow-up questions that change assumptions or data conditions;
- concise explanations of model choice, diagnostics, uncertainty, and validity threats;
- optional self-recording outside the application using prompts exported from the Study Hub.

The first BMB831 module includes a no-audio oral-explanation exercise: the learner writes a 90-second reasoning outline, receives a reference structure, and can later verbalize the same argument independently. This approach trains scientific reasoning without pretending that typed text is an official oral examination.

## Local tutor model

The preferred and default Ollama model is:

```text
qwen3.5:9b-q8_0
```

Install Ollama separately and pull the model:

```bash
ollama pull qwen3.5:9b-q8_0
```

The application connects to the local Ollama API at:

```text
http://localhost:11434/api
```

Connection settings are validated in the application. Preferences are stored only after the user selects **Save**.

DM847 written feedback is generated from the authorised tutor documents of the selected module. Source identifiers are preserved with the response. Ollama may identify omissions or suggest revisions, but it does not assign an official grade, declare mastery, or modify deterministic learning progress. Learner drafts and the latest feedback remain in local sidecar storage.

## Local R laboratories

BMB830 and BMB831 worked examples can be edited and executed when `Rscript` is available on the local `PATH`. The runner uses `Rscript --vanilla`, a temporary working directory, a hard timeout, bounded output, and a conservative policy that rejects file, network, external-process, package-installation, dynamic-evaluation, and native-code capabilities.

R is optional. Without `Rscript`, all theory, worked code, expected output, practice, and objective assessment remain available; attempting to run a laboratory produces an explicit local-runtime message.

## Local Synthea workflow

Inspect an extracted snapshot before analysis:

```bash
cb-synthea-inspect data/synthea/csv --manifest artifacts/synthea-manifest.json
```

Build a deterministic one-row-per-patient table:

```bash
cb-synthea-build-patient-table data/synthea/csv \
  --output artifacts/synthea_patient_table.csv \
  --metadata artifacts/synthea_patient_table.metadata.json \
  --window-days 365 \
  --train-percent 70 \
  --validation-percent 15 \
  --test-percent 15
```

The current table defines each patient's index date as the latest encounter start and derives event features only from the half-open interval `[index_date - window_days, index_date)`. It does not yet define a clinical outcome. See `docs/synthea_patient_table.md` for the complete contract, limitations, and reproducibility rules.

## Requirements

- Python 3.11 or 3.12
- A desktop environment capable of running Qt 6
- R with `Rscript` on `PATH` only when executable BMB830 or BMB831 laboratories are required
- Ollama only when local tutor or written-feedback support is required

## Installation

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/jennerfeijoo/Computational_Biomedicine_Study_Hub.git
cd Computational_Biomedicine_Study_Hub
python -m venv .venv
```

Activate the environment.

### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
```

### Linux or macOS

```bash
source .venv/bin/activate
```

Install the application and development dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Run the application

```bash
cb-study-hub
```

Alternative:

```bash
python -m computational_biomedicine_study_hub.application
```

## Quality checks

Run the same checks used by GitHub Actions:

```bash
ruff check .
ruff format --check .
mypy
pytest
```

GitHub Actions validates the project independently with Python 3.11 and Python 3.12.

For headless Linux execution, including CI:

```bash
QT_QPA_PLATFORM=offscreen pytest
```

## Project structure

```text
src/computational_biomedicine_study_hub/
├── content/        # Academic models and course modules
├── courses/        # Course registration and course-page construction
├── datasets/       # Synthea contracts, manifests, and analytical-table builders
├── i18n/           # Locale resolution, UI copy, and language control
├── integrations/   # Optional local services such as Ollama
├── learning/       # Practice, assessment, review, execution, and learner-state models
├── storage/        # SQLite and atomic local sidecar persistence
├── tutoring/       # Authored retrieval, diagnostics, and bounded model prompts
└── ui/             # PySide6 application shell, pages, and widgets

tests/              # Unit, content-integrity, localization, persistence, and UI tests
```

## Design principles

- **Offline-first:** essential academic material remains available without internet access.
- **Strictly trilingual:** completed content must exist in Spanish, English, and Danish without silent fallback.
- **Course-aware:** courses share the application shell but may use different academic structures.
- **Stable assessment identity:** deterministic grading uses internal IDs rather than translated visible text.
- **Model-bounded:** Ollama provides grounded assistance but cannot replace deterministic assessment or mutate mastery automatically.
- **Learner-owned writing:** edits invalidate feedback attached to older text, and drafts remain stored locally.
- **Conservative local execution:** editable Python and R laboratories run with explicit time, output, and capability boundaries.
- **Synthetic-data honesty:** Synthea is useful for reproducible technical practice but is not real-patient or omics evidence.
- **Individual assessment focus:** group presentation workflows are intentionally excluded; oral reasoning is prepared through structured individual drills rather than fabricated audio grading.
- **Lazy UI construction:** heavy readers are created only when selected.
- **Testable:** content and interface behavior are protected by automated regression tests.
- **Incremental:** new courses and features are added through reviewable pull requests.

## Development status

Active development. DM857 and DM847 provide authored course sequences. DM857 requires local Python for file, scientific and testing labs and independent project practice. DM847 also needs independent coding practice and real-data validation before using it as a sole study resource. BMB830 contains twelve complete modules covering foundations through an individual high-dimensional proteomics case. BMB831 is authored-course complete with nine modules covering advanced omics analysis, public-source workflow contracts, protein characterization, biological interpretation, publication appraisal, and a persistent individual English-report studio. Only official attendance certification and equivalence with private itslearning materials remain outside the application's evidence model. Course-wide export and automated profile backups remain under development.
