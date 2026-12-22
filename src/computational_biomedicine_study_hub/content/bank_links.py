"""Curated assessment links, separate from the full practice/assessment catalog."""

from __future__ import annotations

from collections import defaultdict
from functools import lru_cache

from ..i18n import AppLocale
from ..learning.activity_types import ActivityType
from .bmb_bank_links import BMB_BANK_LINKS
from .dm_bank_links import DM_BANK_LINKS
from .models import AssessmentItem, LearningModule
from .objective_links import DM847_M01_OBJECTIVE_LINKS, ObjectiveLink, ObjectiveLinkCatalog
from .python_bank_links import PYTHON_BANK_LINKS
from .transfer_bmb import CASES as BMB_CASES
from .transfer_dm847 import CASES as BIOINFO_CASES
from .transfer_dm857 import CASES as PYTHON_CASES

_CASES = {**BMB_CASES, **BIOINFO_CASES, **PYTHON_CASES}


def _case_id(module_id: str, objective_id: str) -> str:
    return f"{module_id}.transfer.{objective_id}"


# Each of these reviewed extensions has one dedicated question and objective.
# Do not auto-link additional questions just because their suffix looks familiar.
_BOOK_MODULES = {
    "dm857": (1, 2, 3, 4, 5, 7, 8, 10, 11, 12, 13),
    "dm847": (2, 3, 4, 5, 6, 7, 8, 9, 10),
    "bmb830": (3, 4, 5, 6, 7, 8, 9, 10, 11, 12),
    "bmb831": (2, 3, 4, 5, 6, 7, 8, 9),
}


def _build_catalogs() -> dict[str, ObjectiveLinkCatalog]:
    groups: dict[str, list[ObjectiveLink]] = defaultdict(list)
    for mapping in (DM_BANK_LINKS, PYTHON_BANK_LINKS, BMB_BANK_LINKS):
        for item, objective in mapping.items():
            module = item.partition(".bank.")[0]
            groups[module].append(ObjectiveLink(item, (objective,)))
    for course, ordinals in _BOOK_MODULES.items():
        for ordinal in ordinals:
            module = f"{course}.m{ordinal:02}"
            groups[module].append(ObjectiveLink(f"{module}.book.001", (f"m{ordinal:02}.bg.o1",)))
    original = DM847_M01_OBJECTIVE_LINKS
    groups[original.module_id].extend(
        link
        for link in original.links
        if ".bank." in link.activity_id or ".book." in link.activity_id
    )
    for module, objective in _CASES:
        groups[module].append(ObjectiveLink(_case_id(module, objective), (objective,)))
    return {key: ObjectiveLinkCatalog(key, tuple(links)) for key, links in groups.items()}


_CATALOGS = _build_catalogs()


def bank_links_for_module(module_id: str) -> ObjectiveLinkCatalog | None:
    """Return explicit graded links. An unlinked activity only counts for practice."""
    return _CATALOGS.get(module_id)


@lru_cache(maxsize=135)
def transfer_cases(module_id: str, locale: AppLocale) -> tuple[AssessmentItem, ...]:
    """Keep the same question and option identities in all three languages."""
    language = {AppLocale.SPANISH_SPAIN: 0, AppLocale.ENGLISH: 1, AppLocale.DANISH_DENMARK: 2}[
        locale
    ]
    items = []
    for (module, objective), translations in _CASES.items():
        if module != module_id:
            continue
        prompt, answer, alternative, other, explanation = translations[language]
        items.append(
            AssessmentItem(
                item_id=_case_id(module, objective),
                activity_type=ActivityType.MULTIPLE_CHOICE,
                prompt=prompt,
                options=(answer, alternative, other),
                correct_answers=(answer,),
                explanation=explanation,
            )
        )
    return tuple(items)


def linked_supplements(module: LearningModule, locale: AppLocale) -> tuple[AssessmentItem, ...]:
    """Use additional reading questions and cases in focused assessment and review."""
    links = bank_links_for_module(module.module_id)
    if links is None:
        return ()
    readings = tuple(item for item in module.assessment_items if links.objectives_for(item.item_id))
    return readings + transfer_cases(module.module_id, locale)
