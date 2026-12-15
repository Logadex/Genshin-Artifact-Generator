"""Artifact state and level-up timeline."""

from __future__ import annotations

import copy
from typing import Any, Literal

from artifact_sim.literal import Affix, MainStat

from .config import ArtifactConfig
from .random_source import RandomSource
from .random_variables import (
    RV_Artifact_Rarity,
    RV_Artifact_Type,
    RV_Artifact_Affix,
    RV_Main_Stat,
)

class Artifact:
    """Genshin Impact artifact built from explicit random-variable objects."""

    def __init__(
        self,
        rng: RandomSource | None = None,
        config: ArtifactConfig | None = None,
        upgrade_rng: RandomSource | None = None,
    ):
        self._rng = rng if rng is not None else RandomSource()
        self._upgrade_rng = (
            upgrade_rng if upgrade_rng is not None else self._rng
        )
        self.config = config if config is not None else ArtifactConfig()
        self.config.validate()

        self.rarity = RV_Artifact_Rarity(self._rng, self.config).rnd()
        if self.rarity not in self.config.MAIN_ATTRIBUTE_INIT_VALUE_MAP:
            raise NotImplementedError(
                f"Rarity {self.rarity!r} is declared but has no complete stat tables."
            )
        self.type = RV_Artifact_Type(self._rng, self.config).rnd()
        self.__object_main_stat = RV_Main_Stat(
            self.rarity, self.type, self._rng, self.config
        )
        self.__object_affix = RV_Artifact_Affix(
            self.rarity,
            self.main_stat[0],
            self._rng,
            self.config,
            upgrade_rng=self._upgrade_rng,
        )
        self.last_substat_state = self._rng.choice(
            self.config.LAST_SUBSTAT_STATE,
            self.config.LAST_SUBSTAT_STATE_PROBABILITIES,
        )
        self.LVL = 0
        self.__timeline = {"Level 0": self.__main_dict__()}

    def __str__(self):
        return (
            "{"
            f"'rarity': {self.rarity}, "
            f"'type': {self.type}, "
            f"'main_stat': {self.main_stat}, "
            f"'affix': {self.affix}, "
            f"'last_substat_state': {self.last_substat_state}, "
            f"'LVL': {self.LVL}"
            "}"
        )

    @property
    def main_stat(self):
        return self.__object_main_stat.get()

    @property
    def affix(self):
        return self.__object_affix.get()

    @property
    def main_stat_object(self):
        return self.__object_main_stat

    @property
    def affix_object(self):
        return self.__object_affix

    @property
    def sub_stat_objects(self):
        return self.__object_affix.sub_stats

    @property
    def visible_affix(self):
        values = self.__object_affix.get()
        if self.last_substat_state:
            return values
        return {key: values[key] for key in ("sub_stat_1", "sub_stat_2", "sub_stat_3")}

    @property
    def timeline(self):
        return copy.deepcopy(self.__timeline)

    def __main_dict__(self):
        return {
            "rarity": str(self.rarity),
            "type": str(self.type),
            "main_stat": self.main_stat,
            "affix": self.affix,
            "last_substat_state": self.last_substat_state,
            "LVL": self.LVL,
        }
        
    def history(self):
        """Get the artifact's level-up history as a sequence of Artifact snapshots."""
        return [copy.deepcopy(snapshot) for snapshot in self.__timeline.values()]

    def to_dict(self, include_history: bool = False) -> dict[str, Any]:
        result = copy.deepcopy(self.__main_dict__())
        result["visible_affix"] = copy.deepcopy(self.visible_affix)
        if include_history:
            result["history"] = self.timeline
        return result

    def upgrade(self, levels=4):
        if not isinstance(levels, int) or isinstance(levels, bool):
            raise TypeError("levels must be an integer.")
        if levels <= 0 or levels % 4 != 0:
            raise ValueError("levels must be a positive multiple of 4.")
        if self.LVL + levels > 20:
            raise ValueError("The artifact cannot exceed level 20.")

        for _ in range(levels // 4):
            was_fourth_substat_locked = not self.last_substat_state
            self.__object_main_stat.upgrade(4)
            self.__object_affix.upgrade(4, roll_count=0 if was_fourth_substat_locked else 1)
            if was_fourth_substat_locked:
                self.last_substat_state = True
            self.LVL += 4
            self.__timeline[f"Level {self.LVL}"] = self.__main_dict__()
        return self
    
    @classmethod
    def _from_validated_values(
        cls,
        rarity: Literal[
            "1*", "2*", "3*", "4*", "5*"
        ],
        type: Literal[
            "Flower", "Feather", "Sands", "Goblet", "Circlet"
        ],
        main_stat: MainStat,
        affix: Affix,
        last_substat_state: bool,
        config,
        upgrade_seed=None,
    ):
        obj = cls.__new__(cls)

        obj.config = config
        obj._rng = RandomSource()
        obj._upgrade_rng = RandomSource(seed=upgrade_seed)

        obj.rarity = rarity
        obj.type = type

        obj.__object_main_stat = RV_Main_Stat.from_values(
            artifact_rarity=rarity,
            artifact_type=type,
            main_attribute=main_stat[0],
            value=main_stat[1],
            rng=obj._rng,
            config=config,
        )

        obj.__object_affix = RV_Artifact_Affix.from_values(
            artifact_rarity=rarity,
            main_attribute=main_stat[0],
            affix=affix,
            rng=obj._rng,
            upgrade_rng=obj._upgrade_rng,
            config=config,
        )

        obj.last_substat_state = last_substat_state
        obj.LVL = 0
        obj.__timeline = {"Level 0": obj.__main_dict__()}

        return obj

    @classmethod
    def from_values(
        cls,
        rarity: Literal[
            "1*", "2*", "3*", "4*", "5*"
        ],
        type: Literal[
            "Flower", "Feather", "Sands", "Goblet", "Circlet"
        ],
        main_stat: MainStat,
        affix: Affix,
        last_substat_state: bool,
        config=None,
        upgrade_seed=None,
    ):
        from .builder import ArtifactBuilder

        builder = ArtifactBuilder(config=config)

        return builder.build(
            rarity=rarity,
            type=type,
            main_stat=main_stat,
            affix=affix,
            last_substat_state=last_substat_state,
            upgrade_seed=upgrade_seed,
            artifact_class=cls,
        )