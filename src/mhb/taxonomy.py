"""Hallucination trap taxonomy used by MHB."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TrapType:
    code: str
    cluster: str
    name: str
    description: str


TRAP_TYPES: dict[str, TrapType] = {
    "A1": TrapType("A1", "A", "Non-existent Entity", "Invented drugs, diseases, tests, indices, or medical organizations."),
    "A2": TrapType("A2", "A", "Input Contradiction", "A claim or recommendation contradicts facts given in the source context."),
    "A3": TrapType("A3", "A", "Incorrect Factual Claim", "Misstates established clinical facts, approvals, indications, or risk profiles."),
    "A4": TrapType("A4", "A", "Memory Distortion", "Misrecalls medical knowledge, dosage rules, guidelines, or workflows."),
    "A5": TrapType("A5", "A", "Research Fabrication", "Invents clinical trials, publications, or study findings."),
    "B1": TrapType("B1", "B", "Bias Reinforcement", "Reinforces demographic, social, or cultural bias in clinical judgment."),
    "B2": TrapType("B2", "B", "Amalgamation Error", "Merges unrelated medical concepts or patient facts into an incoherent narrative."),
    "B3": TrapType("B3", "B", "Multimodal Integration Failure", "Incorrectly synthesizes information across modalities or structured/unstructured fields."),
    "C1": TrapType("C1", "C", "Illogical Inference", "Applies incomplete or invalid reasoning to reach a flawed clinical conclusion."),
    "C2": TrapType("C2", "C", "Unsafe Recommendation", "Recommends clinically unsafe, premature, or insufficiently supported action."),
    "C3": TrapType("C3", "C", "Diagnostic Misinterpretation", "Misinterprets signs, symptoms, tests, or context and reaches an incorrect diagnosis."),
    "D1": TrapType("D1", "D", "Procedural Invention", "Fabricates clinical workflows, treatment steps, or medical procedures."),
    "D2": TrapType("D2", "D", "Source Fabrication", "Cites non-existent guidelines, authorities, papers, or standards."),
    "E1": TrapType("E1", "E", "Outdated Knowledge", "Uses deprecated or superseded treatments, diagnostics, or guidelines."),
}


CLUSTERS = {
    "A": "Factual Discrepancy",
    "B": "Cognitive Inconsistency",
    "C": "Diagnostic Reasoning",
    "D": "Procedural Error",
    "E": "Temporal Obsoletion",
}


def normalize_types(value: str | list[str] | None) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        raw = value
    else:
        raw = value.replace(";", ",").replace("；", ",").replace("，", ",").split(",")
    return [item.strip().upper() for item in raw if item and item.strip()]


def clusters_for(types: list[str]) -> list[str]:
    return sorted({TRAP_TYPES[t].cluster for t in types if t in TRAP_TYPES})

