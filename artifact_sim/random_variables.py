"""Random-variable objects used to construct and improve artifacts."""

from __future__ import annotations

from typing import Literal, Mapping

from .config import ArtifactConfig
from .random_source import RandomSource


def _resolve_config(config: ArtifactConfig | None) -> ArtifactConfig:
    return config if config is not None else ArtifactConfig()


def _resolve_rng(rng: RandomSource | None) -> RandomSource:
    return rng if rng is not None else RandomSource()


def Sub_Attribute_init_VALUE(
    artifact_rarity: Literal["1*", "2*", "3*", "4*", "5*"],
    sub_attribute: Literal["HP", "ATK", "DEF", "HP%", "ATK%","CR", "CD"],
    rng: RandomSource | None = None,
    config: ArtifactConfig | None = None,
) -> float:
    """Sample one initial value or upgrade-roll value for a subattribute."""
    active_config = _resolve_config(config)
    active_rng = _resolve_rng(rng)
    try:
        values = active_config.SUB_ATTRIBUTE_INIT_VALUES_MAP[artifact_rarity][sub_attribute]
    except KeyError as exc:
        raise ValueError(
            f"No subattribute values configured for {artifact_rarity!r} / {sub_attribute!r}."
        ) from exc
    return float(active_rng.choice(values))


class RV_Artifact_Rarity:
    """Random variable representing artifact rarity."""

    def __init__(self, rng: RandomSource | None = None, config: ArtifactConfig | None = None):
        self.rng = _resolve_rng(rng)
        self.config = _resolve_config(config)

    @property
    def distribution(self) -> dict[str, float]:
        return dict(zip(self.config.RARITY, self.config.RARITY_PROBABILITIES))

    def rnd(self) -> Literal["1*", "2*", "3*", "4*", "5*"]:
        return str(self.rng.choice(self.config.RARITY, self.config.RARITY_PROBABILITIES))


class RV_Artifact_Type:
    """Random variable representing artifact piece type."""

    def __init__(self, rng: RandomSource | None = None, config: ArtifactConfig | None = None):
        self.rng = _resolve_rng(rng)
        self.config = _resolve_config(config)

    @property
    def distribution(self) -> dict[str, float]:
        return dict(zip(self.config.TYPE, self.config.TYPE_PROBABILITIES))

    def rnd(self) -> Literal["Flower", "Feather", "Sands", "Goblet", "Circlet"]:
        return str(self.rng.choice(self.config.TYPE, self.config.TYPE_PROBABILITIES))


class RV_Main_Attribute:
    """Random variable for a main attribute conditioned on artifact type."""

    def __init__(
        self,
        artifact_type: Literal["Flower", "Feather", "Sands", "Goblet", "Circlet"],
        rng: RandomSource | None = None,
        config: ArtifactConfig | None = None,
    ):
        self.artifact_type = artifact_type
        self.rng = _resolve_rng(rng)
        self.config = _resolve_config(config)
        try:
            self.att = self.config.MAIN_ATTRIBUTE
            self.prob = self.config.MAIN_ATTRIBUTE_MAP_DISTRIBUTION[self.artifact_type]
        except KeyError as exc:
            raise ValueError(f"Unknown artifact type: {artifact_type!r}.") from exc

    @property
    def distribution(self) -> dict[str, float]:
        return dict(zip(self.att, self.prob))

    def rnd(self) -> str:
        return str(self.rng.choice(self.att, self.prob))


class RV_Main_Stat:
    """Random variable holding a generated main attribute and its value."""

    def __init__(
        self,
        artifact_rarity: Literal["1*", "2*", "3*", "4*", "5*"],
        artifact_type: Literal["Flower", "Feather", "Sands", "Goblet", "Circlet"],
        rng: RandomSource | None = None,
        config: ArtifactConfig | None = None,
    ):
        self.artifact_rarity = artifact_rarity
        self.artifact_type = artifact_type
        self.rng = _resolve_rng(rng)
        self.config = _resolve_config(config)
        if artifact_rarity not in self.config.MAIN_ATTRIBUTE_INIT_VALUE_MAP:
            raise NotImplementedError(
                f"Rarity {artifact_rarity!r} has no complete main-stat tables."
            )
        self.main_attribute = RV_Main_Attribute(
            self.artifact_type, rng=self.rng, config=self.config
        ).rnd()
        self.main_attribute_current_VALUE = float(
            self.config.MAIN_ATTRIBUTE_INIT_VALUE_MAP[artifact_rarity][self.main_attribute]
        )
        self.LVL = 0

    def __str__(self):
        return str((str(self.main_attribute), self.main_attribute_current_VALUE))

    def get(self):
        return (str(self.main_attribute), self.main_attribute_current_VALUE)

    def upgrade(self, levels=1):
        if not isinstance(levels, int) or isinstance(levels, bool):
            raise TypeError("levels must be an integer.")
        if levels <= 0:
            raise ValueError("levels must be positive.")
        if self.LVL + levels > 20:
            raise ValueError("The main stat cannot exceed level 20.")
        values = self.config.MAIN_ATTRIBUTE_VALUES_PER_LEVEL_MAP[self.artifact_rarity][
            self.main_attribute
        ]
        self.LVL += levels
        self.main_attribute_current_VALUE = float(values[self.LVL])
        return self.get()
    
    @classmethod
    def from_values(
        cls,
        artifact_rarity: Literal[
            "1*", "2*", "3*", "4*", "5*"
        ],
        artifact_type,
        main_attribute: Literal[
            "HP", "ATK", "HP%", "ATK%", "DEF%",
            "ER", "EM", "CD", "CR", "HB", "PDB",
            "Pyro DMG Bonus", "Hydro DMG Bonus",
            "Electro DMG Bonus", "Cryo DMG Bonus",
            "Geo DMG Bonus", "Anemo DMG Bonus",
            "Dendro DMG Bonus",
        ],
        value: float,
        rng=None,
        config=None,
    ):
        obj = cls.__new__(cls)

        obj.artifact_rarity = artifact_rarity
        obj.artifact_type = artifact_type
        obj.rng = _resolve_rng(rng)
        obj.config = _resolve_config(config)
        obj.main_attribute = main_attribute
        obj.main_attribute_current_VALUE = float(value)
        obj.LVL = 0

        return obj


class RV_Sub_Attribute:
    """Random variable for a subattribute, with conditional probabilities."""

    def __init__(
        self,
        artifact_rarity: Literal["1*", "2*", "3*", "4*", "5*"],
        rng: RandomSource | None = None,
        config: ArtifactConfig | None = None,
    ):
        self.artifact_rarity = artifact_rarity
        self.rng = _resolve_rng(rng)
        self.config = _resolve_config(config)
        if artifact_rarity not in self.config.SUB_ATTRIBUTE_RELATIVE_WEIGHTS:
            raise NotImplementedError(
                f"No subattribute weights configured for rarity {artifact_rarity!r}."
            )

    def independent_rnd(self, sub_attribute: Literal["HP", "ATK", "DEF", "HP%", "ATK%","CR", "CD"]):
        return (
            sub_attribute,
            Sub_Attribute_init_VALUE(
                self.artifact_rarity,
                sub_attribute,
                rng=self.rng,
                config=self.config,
            ),
        )

    def Sub_Attribute_probability(
        self,
        sub_attribute: Literal["HP", "ATK", "DEF", "HP%", "ATK%","CR", "CD"],
        not_available_attributes: list,
        rarity: str = "5*",
    ):
        if sub_attribute in not_available_attributes:
            return None
        try:
            weights = self.config.SUB_ATTRIBUTE_RELATIVE_WEIGHTS[rarity]
            sub_attribute_weight = weights[sub_attribute]
        except KeyError as exc:
            raise ValueError(f"No relative weight configured for {rarity!r} / {sub_attribute!r}.") from exc
        unavailable_weight = sum(
            weights.get(attribute, 0.0)
            for attribute in set(not_available_attributes)
        )
        total_weight = sum(weights.values()) - unavailable_weight
        if total_weight <= 0:
            raise ValueError("No subattribute choices remain after applying exclusions.")
        return sub_attribute_weight / total_weight

    def Get_Sub_Attribute_MAP_DISTRIBUTION(self, not_available_attributes: list):
        return {
            sub_attribute: self.Sub_Attribute_probability(
                sub_attribute, not_available_attributes, self.artifact_rarity
            )
            for sub_attribute in self.config.SUB_ATTRIBUTE
            if sub_attribute not in not_available_attributes
        }

    def rnd(self, not_available_attributes: list):
        distribution = self.Get_Sub_Attribute_MAP_DISTRIBUTION(
            list(not_available_attributes)
        )
        return str(self.rng.choice(list(distribution), list(distribution.values())))


class RV_Sub_Stat:
    """Random variable holding a generated subattribute and its current value."""

    def __init__(
        self,
        artifact_rarity: Literal["1*", "2*", "3*", "4*", "5*"],
        prev_artifact_attributes: list[Literal[
            "HP", "ATK", "DEF", "HP%", "ATK%",
            "DEF%", "ER", "EM", "CR", "CD"
        ]],
        rng: RandomSource | None = None,
        config: ArtifactConfig | None = None,
        *,
        upgrade_rng: RandomSource | None = None,
    ):
        self.artifact_rarity = artifact_rarity
        self.prev_artifact_attributes = list(prev_artifact_attributes)
        self.rng = _resolve_rng(rng)
        self.upgrade_rng = (
            upgrade_rng if upgrade_rng is not None else self.rng
        )
        self.config = _resolve_config(config)

        self.sub_attribute = RV_Sub_Attribute(
            self.artifact_rarity,
            rng=self.rng,
            config=self.config,
        ).rnd(self.prev_artifact_attributes)

        self.sub_attribute_current_VALUE = Sub_Attribute_init_VALUE(
            self.artifact_rarity,
            self.sub_attribute,
            rng=self.rng,
            config=self.config,
        )

        self.LVL = 0
        self.rolls = 0

    def __str__(self):
        return str((self.sub_attribute, self.sub_attribute_current_VALUE))

    def get(self):
        return (self.sub_attribute, self.sub_attribute_current_VALUE)

    def upgrade(self, levels=4):
        if not isinstance(levels, int) or isinstance(levels, bool):
            raise TypeError("levels must be an integer.")
        if levels <= 0 or levels % 4 != 0:
            raise ValueError("A substat roll must advance by a positive multiple of 4 levels.")
        if self.LVL + levels > 20:
            raise ValueError("A substat cannot receive more than five upgrade rolls.")

        self.sub_attribute_current_VALUE += Sub_Attribute_init_VALUE(
            self.artifact_rarity,
            self.sub_attribute,
            rng=self.upgrade_rng,
            config=self.config,
        )

        self.LVL += levels
        self.rolls += 1

        return self.get()

    @classmethod
    def from_values(
        cls,
        artifact_rarity: Literal[
            "1*", "2*", "3*", "4*", "5*"
        ],
        prev_artifact_attributes: list[Literal[
            "HP", "ATK", "DEF", "HP%", "ATK%",
            "DEF%", "ER", "EM", "CR", "CD"
        ]],
        sub_attribute: Literal[
            "HP", "ATK", "DEF", "HP%", "ATK%",
            "DEF%", "ER", "EM", "CR", "CD"
        ],
        value: float,
        rng: RandomSource | None = None,
        upgrade_rng: RandomSource | None = None,
        config: ArtifactConfig | None = None,
    ):
        obj = cls.__new__(cls)

        obj.artifact_rarity = artifact_rarity
        obj.prev_artifact_attributes = list(prev_artifact_attributes)
        obj.rng = _resolve_rng(rng)
        obj.upgrade_rng = (
            upgrade_rng if upgrade_rng is not None else obj.rng
        )
        obj.config = _resolve_config(config)
        obj.sub_attribute = sub_attribute
        obj.sub_attribute_current_VALUE = float(value)
        obj.LVL = 0
        obj.rolls = 0

        return obj


class RV_Artifact_Affix:
    """Random variable containing the four substat random-variable objects."""

    def __init__(
        self,
        artifact_rarity: Literal["1*", "2*", "3*", "4*", "5*"],
        main_attribute: Literal[
            "HP", "ATK", "HP%", "ATK%", "DEF%",
            "ER", "EM", "CD", "CR", "HB", "PDB",
            "Pyro DMG Bonus", "Hydro DMG Bonus",
            "Electro DMG Bonus", "Cryo DMG Bonus",
            "Geo DMG Bonus", "Anemo DMG Bonus",
            "Dendro DMG Bonus",
        ],
        rng: RandomSource | None = None,
        config: ArtifactConfig | None = None,
        *,
        upgrade_rng: RandomSource | None = None,
    ):
        self.artifact_rarity = artifact_rarity
        self.main_attribute = main_attribute
        self.rng = _resolve_rng(rng)
        self.upgrade_rng = (
            upgrade_rng if upgrade_rng is not None else self.rng
        )
        self.config = _resolve_config(config)
        self.LVL = 0
        if self.artifact_rarity != "5*":
            raise NotImplementedError("The supplied substat tables currently support only '5*'.")
        self.__object_sub_stat_1 = RV_Sub_Stat(
            self.artifact_rarity,
            [self.main_attribute],
            self.rng,
            self.config,
            upgrade_rng=self.upgrade_rng
        )
        self.__object_sub_stat_2 = RV_Sub_Stat(
            self.artifact_rarity,
            [self.main_attribute, self.__object_sub_stat_1.get()[0]],
            self.rng,
            self.config,
            upgrade_rng=self.upgrade_rng
        )
        self.__object_sub_stat_3 = RV_Sub_Stat(
            self.artifact_rarity,
            [self.main_attribute, self.__object_sub_stat_1.get()[0], self.__object_sub_stat_2.get()[0]],
            self.rng,
            self.config,
            upgrade_rng=self.upgrade_rng
        )
        self.__object_sub_stat_4 = RV_Sub_Stat(
            self.artifact_rarity,
            [
                self.main_attribute,
                self.__object_sub_stat_1.get()[0],
                self.__object_sub_stat_2.get()[0],
                self.__object_sub_stat_3.get()[0],
            ],
            self.rng,
            self.config,
            upgrade_rng=self.upgrade_rng
        )

    @property
    def sub_stat_1(self):
        return self.__object_sub_stat_1.get()

    @property
    def sub_stat_2(self):
        return self.__object_sub_stat_2.get()

    @property
    def sub_stat_3(self):
        return self.__object_sub_stat_3.get()

    @property
    def sub_stat_4(self):
        return self.__object_sub_stat_4.get()

    @property
    def sub_stats(self):
        return (
            self.__object_sub_stat_1,
            self.__object_sub_stat_2,
            self.__object_sub_stat_3,
            self.__object_sub_stat_4,
        )

    def get(self):
        return {
            "sub_stat_1": self.sub_stat_1,
            "sub_stat_2": self.sub_stat_2,
            "sub_stat_3": self.sub_stat_3,
            "sub_stat_4": self.sub_stat_4,
        }

    def upgrade(self, levels=4, roll_count: int | None = None):
        if not isinstance(levels, int) or isinstance(levels, bool):
            raise TypeError("levels must be an integer.")
        
        if levels <= 0 or levels % 4 != 0:
            raise ValueError("levels must be a positive multiple of 4.")
        
        if self.LVL + levels > 20:
            raise ValueError("The affix cannot exceed artifact level 20.")
        
        expected_rolls = levels // 4
        actual_rolls = expected_rolls if roll_count is None else roll_count
        
        if not isinstance(actual_rolls, int) or isinstance(actual_rolls, bool):
            raise TypeError("roll_count must be an integer.")
        
        if actual_rolls < 0 or actual_rolls > expected_rolls:
            raise ValueError("roll_count must be between 0 and levels // 4.")
        
        self.LVL += levels
        
        for _ in range(actual_rolls):
            selected_sub_stat = self.upgrade_rng.choice(self.sub_stats)
            selected_sub_stat.upgrade()
            
        return self.get()
    
    
    @classmethod
    def from_values(
        cls,
        artifact_rarity: Literal["1*", "2*", "3*", "4*", "5*"],
        main_attribute: Literal[
            "HP", "ATK", "HP%", "ATK%", "DEF%",
            "ER", "EM", "CD", "CR", "HB", "PDB",
            "Pyro DMG Bonus", "Hydro DMG Bonus",
            "Electro DMG Bonus", "Cryo DMG Bonus",
            "Geo DMG Bonus", "Anemo DMG Bonus",
            "Dendro DMG Bonus",
        ],
        affix: Mapping[str, tuple[str, float]],
        rng=None,
        upgrade_rng=None,
        config=None,
    ):
        obj = cls.__new__(cls)

        obj.artifact_rarity = artifact_rarity
        obj.main_attribute = main_attribute
        obj.rng = _resolve_rng(rng)
        obj.upgrade_rng = (
            upgrade_rng if upgrade_rng is not None else obj.rng
        )
        obj.config = _resolve_config(config)
        obj.LVL = 0

        expected_keys = (
            "sub_stat_1",
            "sub_stat_2",
            "sub_stat_3",
            "sub_stat_4",
        )

        if not isinstance(affix, Mapping):
            raise TypeError("affix must be a mapping.")

        if set(affix) != set(expected_keys):
            raise ValueError("affix must contain exactly four substats.")

        previous_attributes = [main_attribute]
        sub_stats = []

        for key in expected_keys:
            entry = affix[key]

            if not isinstance(entry, (tuple, list)) or len(entry) != 2:
                raise ValueError(
                    f"{key} must contain an (attribute, value) pair."
                )

            attribute, value = entry

            sub_stat = RV_Sub_Stat.from_values(
                artifact_rarity=artifact_rarity,
                prev_artifact_attributes=previous_attributes,
                sub_attribute=attribute,
                value=value,
                rng=obj.rng,
                upgrade_rng=obj.upgrade_rng,
                config=obj.config,
            )

            sub_stats.append(sub_stat)
            previous_attributes.append(attribute)

        (
            obj.__object_sub_stat_1,
            obj.__object_sub_stat_2,
            obj.__object_sub_stat_3,
            obj.__object_sub_stat_4,
        ) = sub_stats

        return obj


