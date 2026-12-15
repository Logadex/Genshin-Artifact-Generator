"""Batch simulation and descriptive statistics."""
from __future__ import annotations

import random

from collections import Counter
from statistics import fmean
from typing import Any, Iterable

from .literal import MainStat, SubStat, Affix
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

    
    def run_upgrades(
        self,
        artifact: Artifact,
        quantity: int,
        target_level: int = 20,
        upgrade_seed=None,
    ) -> list[Artifact]:

        if not isinstance(artifact, Artifact):
            raise TypeError("artifact must be an Artifact instance.")

        if artifact.LVL != 0:
            raise ValueError("The base artifact must be at level 0.")

        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise TypeError("quantity must be an integer.")

        if quantity < 0:
            raise ValueError("quantity cannot be negative.")

        if not isinstance(target_level, int) or isinstance(target_level, bool):
            raise TypeError("target_level must be an integer.")

        if target_level not in (0, 4, 8, 12, 16, 20):
            raise ValueError("Invalid target level.")

        seed_source = random.Random(upgrade_seed)

        base_main_stat = MainStat(
            attribute=artifact.main_stat[0],
            value=artifact.main_stat[1],
        )

        base_affix = Affix(
            sub_stat_1=SubStat(
                attribute=artifact.affix["sub_stat_1"][0],
                value=artifact.affix["sub_stat_1"][1],
            ),
            sub_stat_2=SubStat(
                attribute=artifact.affix["sub_stat_2"][0],
                value=artifact.affix["sub_stat_2"][1],
            ),
            sub_stat_3=SubStat(
                attribute=artifact.affix["sub_stat_3"][0],
                value=artifact.affix["sub_stat_3"][1],
            ),
            sub_stat_4=SubStat(
                attribute=artifact.affix["sub_stat_4"][0],
                value=artifact.affix["sub_stat_4"][1],
            ),
        )

        results = []

        for _ in range(quantity):
            trial_seed = seed_source.getrandbits(64)

            trial_artifact = Artifact.from_values(
                rarity=artifact.rarity,
                type=artifact.type,
                main_stat=base_main_stat,
                affix=base_affix,
                last_substat_state=artifact.last_substat_state,
                config=artifact.config,
                upgrade_seed=trial_seed,
            )

            if target_level:
                trial_artifact.upgrade(target_level)

            results.append(trial_artifact)

        return results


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

    @staticmethod
    def summarize_upgrades(artifacts: Iterable[Artifact]) -> dict[str, Any]:
        items = list(artifacts)

        if not items:
            return {
                "artifact_count": 0,
                "total_upgrade_rolls": 0,
                "rows": [],
            }

        roll_counts = Counter()
        hit_counts = Counter()
        final_values = {}
        levels = Counter()

        for artifact in items:
            levels[artifact.LVL] += 1

            for sub_stat in artifact.sub_stat_objects:
                attribute = sub_stat.sub_attribute

                roll_counts[attribute] += sub_stat.rolls

                final_values.setdefault(attribute, []).append(
                    sub_stat.sub_attribute_current_VALUE
                )

                if sub_stat.rolls > 0:
                    hit_counts[attribute] += 1

        total_rolls = sum(roll_counts.values())
        rows = []

        for attribute, rolls in roll_counts.items():
            rows.append({
                "attribute": attribute,
                "total_rolls": rolls,
                "roll_share": rolls / total_rolls if total_rolls else 0.0,
                "mean_rolls_per_artifact": rolls / len(items),
                "trials_with_roll": hit_counts[attribute],
                "trial_hit_rate": hit_counts[attribute] / len(items),
                "mean_final_value": fmean(final_values[attribute]),
            })

        rows.sort(key=lambda row: (-row["total_rolls"], row["attribute"]))

        return {
            "artifact_count": len(items),
            "total_upgrade_rolls": total_rolls,
            "level_counts": dict(levels),
            "rows": rows,
        }
        
    
    @staticmethod
    def format_summary(summary: dict[str, Any]) -> str:
        if summary["artifact_count"] == 0:
            return "No artifacts to summarize."

        lines = [
            "=" * 55,
            "ARTIFACT SIMULATION SUMMARY".center(55),
            "=" * 55,
            f"Artifacts: {summary['artifact_count']:,}",
            f"Mean artifact level: {summary['mean_artifact_level']:.2f}",
            (
                "Fourth substat unlocked: "
                f"{summary['fourth_substat_unlocked_count']:,} "
                f"({summary['fourth_substat_unlocked_frequency']:.2%})"
            ),
        ]

        def add_section(title, count_key, frequency_key):
            counts = summary[count_key]
            frequencies = summary[frequency_key]

            if not counts:
                return

            lines.extend([
                "",
                title,
                "-" * 55,
                f"{'Attribute':<26}{'Count':>12}{'Share':>12}",
            ])

            for name in sorted(counts, key=lambda key: -counts[key]):
                lines.append(
                    f"{name:<26}{counts[name]:>12,}"
                    f"{frequencies[name]:>11.2%}"
                )

        add_section(
            "ARTIFACT TYPES",
            "type_counts",
            "type_frequencies",
        )

        add_section(
            "MAIN ATTRIBUTES",
            "main_stat_counts",
            "main_stat_frequencies",
        )

        add_section(
            "GENERATED SUBATTRIBUTES",
            "sub_stat_counts",
            "sub_stat_frequencies",
        )

        add_section(
            "VISIBLE SUBATTRIBUTES",
            "visible_sub_stat_counts",
            "visible_sub_stat_frequencies",
        )

        lines.append("=" * 55)

        return "\n".join(lines)


    @staticmethod
    def format_upgrade_summary(summary: dict[str, Any]) -> str:
        if summary["artifact_count"] == 0:
            return "No upgrade results to summarize."

        lines = [
            "=" * 100,
            "ARTIFACT UPGRADE SIMULATION".center(100),
            "=" * 100,
            f"Experiments: {summary['artifact_count']:,}",
            f"Total substat upgrade rolls: {summary['total_upgrade_rolls']:,}",
            f"Final levels: {summary['level_counts']}",
            "",
            (
                f"{'Substat':<12}"
                f"{'Rolls':>10}"
                f"{'Roll Share':>13}"
                f"{'Avg/Runs':>12}"
                f"{'Hit Runs':>12}"
                f"{'Hit Rate':>12}"
                f"{'Mean Value':>14}"
            ),
            "-" * 100,
        ]

        for row in summary["rows"]:
            lines.append(
                f"{row['attribute']:<12}"
                f"{row['total_rolls']:>10,}"
                f"{row['roll_share']:>12.2%}"
                f"{row['mean_rolls_per_artifact']:>12.3f}"
                f"{row['trials_with_roll']:>12,}"
                f"{row['trial_hit_rate']:>11.2%}"
                f"{row['mean_final_value']:>14.3f}"
            )

        lines.append("=" * 100)

        return "\n".join(lines)