"""Batch simulation and descriptive statistics."""

from __future__ import annotations

from collections import Counter
from statistics import fmean
from typing import Any, Iterable

from .artifact import Artifact
from .generator import ArtifactGenerator


class SimulationEngine:
    """Generate batches of artifacts and summarize their resulting states."""

    def __init__(self, generator: ArtifactGenerator | None = None):
        self.generator = generator if generator is not None else ArtifactGenerator()

    def run(self, quantity: int, target_level: int = 20) -> list[Artifact]:
        """Generate ``quantity`` artifacts and upgrade each to ``target_level``."""
        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise TypeError("quantity must be an integer.")
        if quantity < 0:
            raise ValueError("quantity cannot be negative.")
        if not isinstance(target_level, int) or isinstance(target_level, bool):
            raise TypeError("target_level must be an integer.")
        if target_level not in (0, 4, 8, 12, 16, 20):
            raise ValueError("target_level must be 0, 4, 8, 12, 16, or 20.")

        artifacts = []
        for _ in range(quantity):
            artifact = self.generator.generate()
            if target_level:
                self.generator.upgrade(artifact, levels=target_level)
            artifacts.append(artifact)
        return artifacts

    @staticmethod
    def summarize(artifacts: Iterable[Artifact]) -> dict[str, Any]:
        """Return counts, empirical frequencies, and numeric averages."""
        items = list(artifacts)
        rarity_counts = Counter(item.rarity for item in items)
        type_counts = Counter(item.type for item in items)
        main_stat_counts = Counter(item.main_stat[0] for item in items)
        sub_stat_counts = Counter(
            attribute
            for item in items
            for attribute, value in item.affix.values()
        )
        visible_sub_stat_counts = Counter(
            attribute
            for item in items
            for attribute, value in item.visible_affix.values()
        )
        unlocked_count = sum(item.last_substat_state for item in items)

        def frequencies(counts: Counter) -> dict[str, float]:
            total = sum(counts.values())
            return {key: value / total for key, value in counts.items()} if total else {}

        return {
            "artifact_count": len(items),
            "rarity_counts": dict(rarity_counts),
            "rarity_frequencies": frequencies(rarity_counts),
            "type_counts": dict(type_counts),
            "type_frequencies": frequencies(type_counts),
            "main_stat_counts": dict(main_stat_counts),
            "main_stat_frequencies": frequencies(main_stat_counts),
            "sub_stat_counts": dict(sub_stat_counts),
            "sub_stat_frequencies": frequencies(sub_stat_counts),
            "visible_sub_stat_counts": dict(visible_sub_stat_counts),
            "visible_sub_stat_frequencies": frequencies(visible_sub_stat_counts),
            "fourth_substat_unlocked_count": unlocked_count,
            "fourth_substat_unlocked_frequency": unlocked_count / len(items) if items else 0.0,
            "mean_artifact_level": fmean(item.LVL for item in items) if items else 0.0,
            "mean_main_stat_value": fmean(item.main_stat[1] for item in items) if items else 0.0,
        }
