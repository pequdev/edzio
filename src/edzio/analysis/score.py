# src/edzio/analysis/score.py: scoring scales (BRO-200): Nielsen's ten heuristics and severity
# 0–4, ICE and RICE for opportunities.
from __future__ import annotations

HEURISTICS = {
    "H1": ("Visibility of system status", "Widoczność stanu systemu"),
    "H2": ("Match between system and the real world", "Zgodność systemu z rzeczywistością"),
    "H3": ("User control and freedom", "Kontrola i swoboda użytkownika"),
    "H4": ("Consistency and standards", "Spójność i standardy"),
    "H5": ("Error prevention", "Zapobieganie błędom"),
    "H6": ("Recognition rather than recall", "Rozpoznawanie zamiast przypominania"),
    "H7": ("Flexibility and efficiency of use", "Elastyczność i efektywność"),
    "H8": ("Aesthetic and minimalist design", "Estetyka i minimalizm"),
    "H9": ("Help users recognise, diagnose and recover from errors",
           "Rozpoznawanie, diagnozowanie i naprawa błędów"),
    "H10": ("Help and documentation", "Pomoc i dokumentacja"),
}

SEVERITY = {
    0: "not a usability problem",
    1: "cosmetic",
    2: "minor",
    3: "major",
    4: "catastrophe",
}


def ice(impact: float, confidence: float, ease: float) -> float:
    """Each 1–10; the product scaled back to 1–10 by the cube root."""
    for v in (impact, confidence, ease):
        if not 1 <= v <= 10:
            raise ValueError("ICE inputs are 1–10")
    return round((impact * confidence * ease) ** (1 / 3), 2)


def rice(reach: float, impact: float, confidence: float, effort: float) -> float:
    """reach per period, impact 0.25–3, confidence 0–1, effort in person-weeks (> 0)."""
    if effort <= 0 or not 0 <= confidence <= 1:
        raise ValueError("RICE needs effort > 0 and confidence in 0–1")
    return round(reach * impact * confidence / effort, 2)
