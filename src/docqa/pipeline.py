"""Check one document end to end, as plain Python.

Phase 5 turns these steps into a LangGraph workflow. Writing them as ordinary
functions first makes each step easy to test, and shows what LangGraph adds.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from docqa.config import Settings
from docqa.guardrails import BlockedFinding, InputError, check_paragraph_limit, evidence_check, validate_input
from docqa.llm_client import CallBudgetExceeded, LLMClient, LLMUnavailableError
from docqa.models import Document, Finding
from docqa.parser import parse_docx
from docqa.skills.llm import LLM_SKILLS
from docqa.skills.llm.base import LLMSkillError
from docqa.skills.rules import run_rules


@dataclass
class CheckResult:
    document: str
    findings: list[Finding]
    blocked: list[BlockedFinding] = field(default_factory=list)
    failed_skills: dict[str, str] = field(default_factory=dict)  # skill -> reason

    @property
    def partial(self) -> bool:
        """True when some skill did not run, so the report may be missing issues."""
        return bool(self.failed_skills)


def load_document(path: Path, settings: Settings) -> Document:
    validate_input(path, settings.limits)
    try:
        doc = parse_docx(path)
    except Exception as error:  # python-docx raises many kinds of error on broken files
        raise InputError("The .docx file could not be read.") from error
    check_paragraph_limit(doc, settings.limits)
    return doc


def run_llm_skills(doc: Document, client: LLMClient | None,
                   settings: Settings) -> tuple[list[Finding], dict[str, str]]:
    findings: list[Finding] = []
    failed: dict[str, str] = {}
    if client is None:
        return [], {skill: "LLM not configured; rules-only report" for skill in LLM_SKILLS}

    for skill, check in LLM_SKILLS.items():
        if failed and any("unavailable" in reason for reason in failed.values()):
            failed[skill] = "skipped: LLM unavailable"  # no point retrying a down API per skill
            continue
        try:
            findings.extend(check(doc, client, settings.prompt_versions[skill]))
        except LLMUnavailableError as error:
            failed[skill] = f"LLM unavailable: {error}"
        except (LLMSkillError, CallBudgetExceeded) as error:
            failed[skill] = str(error)
    return findings, failed


def check_document(path: str | Path, settings: Settings, client: LLMClient | None) -> CheckResult:
    """Raises InputError for files that cannot be checked; otherwise always returns a
    result, falling back to rules only if the LLM skills fail."""
    doc = load_document(Path(path), settings)
    rule_findings = run_rules(doc, settings.house_style)
    llm_findings, failed = run_llm_skills(doc, client, settings)
    kept, blocked = evidence_check(doc, rule_findings + llm_findings)
    return CheckResult(document=doc.name, findings=kept, blocked=blocked, failed_skills=failed)
