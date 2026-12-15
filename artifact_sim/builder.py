
from enum import Enum

from math import isclose, isfinite
from typing import Literal
from .literal import MainStat, SubStat, Affix
from .artifact import Artifact
from .config import ArtifactConfig

def _enum_value(value):
    return value.value if isinstance(value, Enum) else value

class ArtifactBuilder:

    def __init__(self, config=None):
        self.config = config if config is not None else ArtifactConfig()

    def _validate_probability(self, value, label):
        if value <= 0:
            raise ValueError(
                f"{label} is not available in the configured distribution."
            )

    def _validate_value(self, value, allowed_values, label):
        try:
            numeric_value = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{label} must be numeric.") from exc

        if not isfinite(numeric_value):
            raise ValueError(f"{label} must be finite.")

        for allowed_value in allowed_values:
            if isclose(
                numeric_value,
                float(allowed_value),
                rel_tol=0,
                abs_tol=1e-9,
            ):
                return float(allowed_value)

        raise ValueError(
            f"{label} is not an allowed configured value."
        )
   
    def build(
        self,
        rarity: Literal["1*", "2*", "3*", "4*", "5*"],
        type: Literal["Flower", "Feather", "Sands", "Goblet", "Circlet"],
        main_stat: MainStat,
        affix: Affix,
        last_substat_state: bool,
        upgrade_seed=None,
        artifact_class=Artifact,
    ) -> Artifact:

        rarity = _enum_value(rarity)
        type = _enum_value(type)
        last_substat_state = _enum_value(last_substat_state)
        
        if not isinstance(main_stat, MainStat):
            raise TypeError("main_stat must be a MainStat instance.")

        main_attribute = _enum_value(main_stat.attribute)
        main_value = main_stat.value

        if not isinstance(affix, Affix):
            raise TypeError("affix must be an Affix instance.")

        expected_affix_keys = (
            "sub_stat_1",
            "sub_stat_2",
            "sub_stat_3",
            "sub_stat_4",
        )

        normalized_affix = {}

        for key in expected_affix_keys:
            sub_stat = getattr(affix, key)

            if sub_stat is None:
                raise ValueError(f"{key} cannot be empty.")
            
            if not isinstance(sub_stat, SubStat):
                raise TypeError(f"{key} must be a SubStat instance.")

            normalized_affix[key] = (
                _enum_value(sub_stat.attribute),
                sub_stat.value,
            )

        config = self.config
        config.validate()

        if rarity not in config.RARITY:
            raise ValueError(f"Unknown rarity: {rarity}")

        rarity_index = config.RARITY.index(rarity)

        self._validate_probability(
            config.RARITY_PROBABILITIES[rarity_index],
            "Rarity",
        )

        required_maps = (
            config.MAIN_ATTRIBUTE_INIT_VALUE_MAP,
            config.MAIN_ATTRIBUTE_VALUES_PER_LEVEL_MAP,
            config.SUB_ATTRIBUTE_INIT_VALUES_MAP,
            config.SUB_ATTRIBUTE_RELATIVE_WEIGHTS,
        )

        if any(rarity not in mapping for mapping in required_maps):
            raise NotImplementedError(
                f"Rarity {rarity} has incomplete data."
            )

        if type not in config.TYPE:
            raise ValueError(f"Unknown artifact type: {type}")

        type_index = config.TYPE.index(type)

        self._validate_probability(
            config.TYPE_PROBABILITIES[type_index],
            "Artifact type",
        )

        if main_attribute not in config.MAIN_ATTRIBUTE:
            raise ValueError(
                f"Unknown main attribute: {main_attribute}"
            )

        main_index = config.MAIN_ATTRIBUTE.index(main_attribute)

        main_probability = config.MAIN_ATTRIBUTE_MAP_DISTRIBUTION[
            type
        ][main_index]

        self._validate_probability(
            main_probability,
            "Main attribute",
        )

        expected_main_value = config.MAIN_ATTRIBUTE_INIT_VALUE_MAP[
            rarity
        ][main_attribute]

        main_value = self._validate_value(
            main_value,
            [expected_main_value],
            "Main stat value",
        )

        selected_attributes = set()
        validated_affix = {}

        for key in expected_affix_keys:
            attribute, value = normalized_affix[key]

            if attribute not in config.SUB_ATTRIBUTE:
                raise ValueError(
                    f"Unknown subattribute: {attribute}"
                )

            if attribute == main_attribute or attribute in selected_attributes:
                raise ValueError(
                    f"Duplicate or incompatible subattribute: {attribute}"
                )

            weight = config.SUB_ATTRIBUTE_RELATIVE_WEIGHTS[
                rarity
            ][attribute]

            self._validate_probability(
                weight,
                f"Subattribute {attribute}",
            )

            allowed_values = config.SUB_ATTRIBUTE_INIT_VALUES_MAP[
                rarity
            ][attribute]

            value = self._validate_value(
                value,
                allowed_values,
                f"{attribute} value",
            )

            selected_attributes.add(attribute)
            validated_affix[key] = (attribute, value)

        if not isinstance(last_substat_state, bool):
            raise TypeError("last_substat_state must be bool.")

        if last_substat_state not in config.LAST_SUBSTAT_STATE:
            raise ValueError(
                "Unsupported last substat state."
            )

        state_index = config.LAST_SUBSTAT_STATE.index(
            last_substat_state
        )

        self._validate_probability(
            config.LAST_SUBSTAT_STATE_PROBABILITIES[state_index],
            "Last substat state",
        )

        return artifact_class._from_validated_values(
            rarity=rarity,
            type=type,
            main_stat=(main_attribute, main_value),
            affix=validated_affix,
            last_substat_state=last_substat_state,
            config=config,
            upgrade_seed=upgrade_seed,
        )


    def available_main_stats(self, artifact_type: Literal["Flower", "Feather", "Sands", "Goblet", "Circlet"]):
        if artifact_type not in self.config.TYPE:
            raise ValueError(
                f"Unknown artifact type: {artifact_type}"
            )

        probabilities = self.config.MAIN_ATTRIBUTE_MAP_DISTRIBUTION[
            artifact_type
        ]

        return [
            attribute
            for attribute, probability in zip(
                self.config.MAIN_ATTRIBUTE,
                probabilities,
            )
            if probability > 0
        ]
    def upgrade(self, artifact: Artifact, levels: int = 4) -> Artifact:
        if not isinstance(artifact, Artifact):
            raise TypeError("artifact must be an Artifact instance.")

        return artifact.upgrade(levels)

    def available_sub_stats(
        self,
        rarity: Literal[
            "1*", "2*", "3*", "4*", "5*"
        ],
        main_attribute: Literal[
            "HP", "ATK", "HP%", "ATK%", "DEF%",
            "ER", "EM", "CD", "CR", "HB", "PDB",
            "Pyro DMG Bonus", "Hydro DMG Bonus",
            "Electro DMG Bonus", "Cryo DMG Bonus",
            "Geo DMG Bonus", "Anemo DMG Bonus",
            "Dendro DMG Bonus",
        ],
        selected=(),
    ):
        if rarity not in self.config.SUB_ATTRIBUTE_RELATIVE_WEIGHTS:
            raise NotImplementedError(
                f"No subattribute weights configured for {rarity}."
            )

        weights = self.config.SUB_ATTRIBUTE_RELATIVE_WEIGHTS[rarity]
        excluded = set(selected) | {main_attribute}

        return [
            attribute
            for attribute in self.config.SUB_ATTRIBUTE
            if attribute not in excluded and weights[attribute] > 0
        ]
