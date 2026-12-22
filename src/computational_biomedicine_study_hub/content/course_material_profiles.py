"""Course-level learning arcs grounded in the authored semester material.

The profiles are deliberately small, portable summaries.  They retain source
provenance without embedding local filesystem paths or distributing the source
documents themselves.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..i18n import AppLocale
from .localized_models import LocalizedText


@dataclass(frozen=True, slots=True)
class CourseMaterialProfile:
    """Validated trilingual overview of one course's authored learning arc."""

    course_code: str
    module_count: int
    learning_arc: tuple[LocalizedText, ...]
    source_summary: LocalizedText
    assessment_focus: LocalizedText
    source_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        if not self.course_code.strip() or self.course_code != self.course_code.strip().upper():
            raise ValueError("Course material profiles require a normalized uppercase code.")
        if self.module_count < 1:
            raise ValueError("Course material profiles require at least one module.")
        if len(self.learning_arc) != 3:
            raise ValueError("Course material profiles require exactly three learning-arc stages.")
        normalized_sources = tuple(source.strip().casefold() for source in self.source_ids)
        if any(not source for source in normalized_sources):
            raise ValueError("Course material profile source IDs cannot be empty.")
        if len(normalized_sources) != len(set(normalized_sources)):
            raise ValueError("Course material profile source IDs must be unique.")

    def arc_for(self, locale: AppLocale | str) -> tuple[str, ...]:
        """Return all learning-arc stages in the requested locale."""
        return tuple(stage.for_locale(locale) for stage in self.learning_arc)


def _text(spanish: str, english: str, danish: str) -> LocalizedText:
    return LocalizedText(spanish=spanish, english=english, danish=danish)


COURSE_MATERIAL_PROFILES: dict[str, CourseMaterialProfile] = {
    "DM857": CourseMaterialProfile(
        course_code="DM857",
        module_count=14,
        learning_arc=(
            _text(
                "Modelar problemas concretos",
                "Model concrete problems",
                "Modellér konkrete problemer",
            ),
            _text(
                "Implementar y probar soluciones en Python",
                "Implement and test solutions in Python",
                "Implementér og test løsninger i Python",
            ),
            _text(
                "Defender decisiones y demostrar dominio del código",
                "Defend decisions and demonstrate code ownership",
                "Forsvar valg og demonstrér ejerskab over koden",
            ),
        ),
        source_summary=_text(
            "Presentación del curso, ejercicios semanales y proyecto sandpile",
            "Course presentation, weekly exercises and sandpile project",
            "Kursuspræsentation, ugeøvelser og sandpile-projekt",
        ),
        assessment_focus=_text(
            "Proyecto en grupo, trabajo semanal y defensa oral",
            "Group project, weekly work and oral defence",
            "Gruppeprojekt, ugentligt arbejde og mundtligt forsvar",
        ),
        source_ids=(
            "dm857-course-presentation-fall-2026",
            "dm857-weekly-exercise-sets-01-09",
            "dm857-sandpile-project-evaluation-criteria",
        ),
    ),
    "DM847": CourseMaterialProfile(
        course_code="DM847",
        module_count=10,
        learning_arc=(
            _text(
                "Biología molecular y análisis de secuencias",
                "Molecular biology and sequence analysis",
                "Molekylærbiologi og sekvensanalyse",
            ),
            _text(
                "Modelos probabilísticos, ómicas, GWAS y redes",
                "Probabilistic models, omics, GWAS and networks",
                "Probabilistiske modeller, omics, GWAS og netværk",
            ),
            _text(
                "Proyecto reproducible e interpretación oral",
                "Reproducible project and oral interpretation",
                "Reproducerbart projekt og mundtlig fortolkning",
            ),
        ),
        source_summary=_text(
            "Introducción del curso, clases temáticas y ejercicios de bioinformática",
            "Course introduction, thematic lectures and bioinformatics exercises",
            "Kursusintroduktion, temaforelæsninger og bioinformatikøvelser",
        ),
        assessment_focus=_text(
            "Portafolio de proyecto y examen oral",
            "Project portfolio and oral examination",
            "Projektportfolio og mundtlig eksamen",
        ),
        source_ids=(
            "dm847-lecture-01-fall-2026",
            "dm847-thematic-lecture-deck",
            "dm847-exercises-and-solutions",
        ),
    ),
    "BMB830": CourseMaterialProfile(
        course_code="BMB830",
        module_count=12,
        learning_arc=(
            _text(
                "Diseño, réplicas y calidad de datos",
                "Design, replicates and data quality",
                "Design, replikater og datakvalitet",
            ),
            _text(
                "Inferencia, regresión y análisis multivariante",
                "Inference, regression and multivariate analysis",
                "Inferens, regression og multivariat analyse",
            ),
            _text(
                "Problema → método → supuestos → interpretación",
                "Problem → method → assumptions → interpretation",
                "Problem → metode → antagelser → fortolkning",
            ),
        ),
        source_summary=_text(
            "Guía teórica completa y preguntas del examen oral",
            "Complete theory guide and oral-examination questions",
            "Komplet teoriguide og spørgsmål til den mundtlige eksamen",
        ),
        assessment_focus=_text(
            "Doce preguntas orales con énfasis en supuestos y fiabilidad",
            "Twelve oral questions focused on assumptions and reliability",
            "Tolv mundtlige spørgsmål med fokus på antagelser og pålidelighed",
        ),
        source_ids=(
            "bmb830-complete-theory-guide-english",
            "bmb830-oral-examination-question-set",
        ),
    ),
    "BMB831": CourseMaterialProfile(
        course_code="BMB831",
        module_count=9,
        learning_arc=(
            _text(
                "Metadatos y datos ómicos públicos",
                "Metadata and public omics data",
                "Metadata og offentlige omics-data",
            ),
            _text(
                "Flujos reproducibles en R",
                "Reproducible workflows in R",
                "Reproducerbare workflows i R",
            ),
            _text(
                "Proteómica, metabolómica y RNA-seq",
                "Proteomics, metabolomics and RNA-seq",
                "Proteomik, metabolomik og RNA-seq",
            ),
        ),
        source_summary=_text(
            "Aspectos generales de ómicas y flujos reproducibles con datos públicos",
            "General omics principles and reproducible public-data workflows",
            "Generelle omics-principper og reproducerbare workflows med offentlige data",
        ),
        assessment_focus=_text(
            "De repositorios públicos a análisis e interpretación multiómica reproducibles",
            "From public repositories to reproducible multi-omics analysis and interpretation",
            "Fra offentlige arkiver til reproducerbar multi-omics-analyse og fortolkning",
        ),
        source_ids=(
            "bmb831-omics-data-analysis-general-aspects",
            "bmb831-public-omics-data-reproducible-workflows",
        ),
    ),
}


def validate_course_material_profiles(
    profiles: dict[str, CourseMaterialProfile] = COURSE_MATERIAL_PROFILES,
) -> None:
    """Reject key/profile mismatches before the dashboard is rendered."""
    for key, profile in profiles.items():
        if key != profile.course_code:
            raise ValueError(
                f"Course material profile key {key!r} does not match {profile.course_code!r}."
            )


validate_course_material_profiles()

__all__ = [
    "COURSE_MATERIAL_PROFILES",
    "CourseMaterialProfile",
    "validate_course_material_profiles",
]
