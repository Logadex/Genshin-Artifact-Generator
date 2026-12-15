import copy

RARITY = ['1*', '2*', '3*', '4*', '5*']
RARITY_PROBABILITIES = [0, 0, 0, 0, 1.0]

TYPE = ['Flower', 'Feather', 'Sands', 'Goblet', 'Circlet']
TYPE_PROBABILITIES = [0.2, 0.2, 0.2, 0.2, 0.2]

NON_EDB_ATTRIBUTE = ["HP", "ATK", "HP%", "ATK%", "DEF%", "ER", "EM", "CD", "CR", "HB","PDB"]
EDB_ATTRIBUTE = ["Pyro DMG Bonus", "Hydro DMG Bonus", "Electro DMG Bonus", "Cryo DMG Bonus", "Geo DMG Bonus", "Anemo DMG Bonus", "Dendro DMG Bonus"]
MAIN_ATTRIBUTE = NON_EDB_ATTRIBUTE + EDB_ATTRIBUTE

SUB_ATTRIBUTE = ["HP", "ATK", "DEF", "HP%", "ATK%", "DEF%", "ER", "EM", "CR", "CD"]

MAIN_ATTRIBUTE_VALUES_PER_LEVEL_MAP = {
    "5*": {
        "HP": [717, 920, 1123, 1326, 1530, 1733, 1936, 2139, 2342, 2545, 2749, 2952, 3155, 3358, 3561, 3764, 3967, 4171, 4374, 4577, 4780],

        "ATK": [47, 60, 73, 86, 100, 113, 126, 139, 152, 166, 179, 192, 205, 219, 232, 245, 258, 272, 285, 298, 311],

        "HP%": [7.0, 9.0, 11.0, 12.9, 14.9, 16.9, 18.9, 20.9, 22.8, 24.8, 26.8, 28.8, 30.8, 32.8, 34.7, 36.7, 38.7, 40.7, 42.7, 44.6, 46.6],

        "ATK%": [7.0, 9.0, 11.0, 12.9, 14.9, 16.9, 18.9, 20.9, 22.8, 24.8, 26.8, 28.8, 30.8, 32.8, 34.7, 36.7, 38.7, 40.7, 42.7, 44.6, 46.6],

        "DEF%": [8.7, 11.2, 13.7, 16.2, 18.6, 21.1, 23.6, 26.1, 28.6, 31.0, 33.5, 36.0, 38.5, 40.9, 43.4, 45.9, 48.4, 50.8, 53.3, 55.8, 58.3],

        "PDB": [8.7, 11.2, 13.7, 16.2, 18.6, 21.1, 23.6, 26.1, 28.6, 31.0, 33.5, 36.0, 38.5, 40.9, 43.4, 45.9, 48.4, 50.8, 53.3, 55.8, 58.3],

        "Pyro DMG Bonus": [7.0, 9.0, 11.0, 12.9, 14.9, 16.9, 18.9, 20.9, 22.8, 24.8, 26.8, 28.8, 30.8, 32.8, 34.7, 36.7, 38.7, 40.7, 42.7, 44.6, 46.6],
        
        "Hydro DMG Bonus": [7.0, 9.0, 11.0, 12.9, 14.9, 16.9, 18.9, 20.9, 22.8, 24.8, 26.8, 28.8, 30.8, 32.8, 34.7, 36.7, 38.7, 40.7, 42.7, 44.6, 46.6],
        
        "Electro DMG Bonus": [7.0, 9.0, 11.0, 12.9, 14.9, 16.9, 18.9, 20.9, 22.8, 24.8, 26.8, 28.8, 30.8, 32.8, 34.7, 36.7, 38.7, 40.7, 42.7, 44.6, 46.6],
        
        "Cryo DMG Bonus": [7.0, 9.0, 11.0, 12.9, 14.9, 16.9, 18.9, 20.9, 22.8, 24.8, 26.8, 28.8, 30.8, 32.8, 34.7, 36.7, 38.7, 40.7, 42.7, 44.6, 46.6],
        
        "Geo DMG Bonus": [7.0, 9.0, 11.0, 12.9, 14.9, 16.9, 18.9, 20.9, 22.8, 24.8, 26.8, 28.8, 30.8, 32.8, 34.7, 36.7, 38.7, 40.7, 42.7, 44.6, 46.6],
        
        "Anemo DMG Bonus": [7.0, 9.0, 11.0, 12.9, 14.9, 16.9, 18.9, 20.9, 22.8, 24.8, 26.8, 28.8, 30.8, 32.8, 34.7, 36.7, 38.7, 40.7, 42.7, 44.6, 46.6],
        
        "Dendro DMG Bonus": [7.0, 9.0, 11.0, 12.9, 14.9, 16.9, 18.9, 20.9, 22.8, 24.8, 26.8, 28.8, 30.8, 32.8, 34.7, 36.7, 38.7, 40.7, 42.7, 44.6, 46.6],

        "EM": [28.0, 35.9, 43.8, 51.8, 59.7, 67.6, 75.5, 83.5, 91.4, 99.3, 107.2, 115.2, 123.1, 131.0, 138.9, 146.9, 154.8, 162.7, 170.6, 178.6, 186.5],

        "ER": [7.8, 10.0, 12.2, 14.4, 16.6, 18.8, 21.0, 23.2, 25.4, 27.6, 29.8, 32.0, 34.2, 36.4, 38.6, 40.8, 43.0, 45.2, 47.4, 49.6, 51.8],

        "CR": [4.7, 6.0, 7.3, 8.6, 9.9, 11.3, 12.6, 13.9, 15.2, 16.6, 17.9, 19.2, 20.5, 21.8, 23.2, 24.5, 25.8, 27.1, 28.4, 29.8, 31.1],

        "CD": [9.3, 12.0, 14.6, 17.3, 19.9, 22.5, 25.2, 27.8, 30.5, 33.1, 35.7, 38.4, 41.0, 43.7, 46.3, 49.0, 51.6, 54.2, 56.9, 59.5, 62.2],

        "HB": [5.4, 6.9, 8.4, 10.0, 11.5, 13.0, 14.5, 16.1, 17.6, 19.1, 20.6, 22.1, 23.7, 25.2, 26.7, 28.2, 29.8, 31.3, 32.8, 34.3, 35.9]
    }
}

LAST_SUBSTAT_STATE = [True, False]
LAST_SUBSTAT_STATE_PROBABILITIES = [0.5, 0.5]

def _Main_Attribute_init_VALUE(rarity: str, main_attribute: str):
    if rarity == "5*":
        if main_attribute == "HP":
            return 717.0
        if main_attribute == "ATK":
            return 47.0
        if main_attribute == "HP%" or main_attribute == "ATK%":
            return 7.0
        if main_attribute == "DEF%":
            return 8.7
        if main_attribute == "ER": 
            return 7.8
        if main_attribute == "EM":
            return 28.0        
        if main_attribute == "CD":
            return 9.3
        if main_attribute == "CR":
            return 4.7
        if main_attribute == "HB":
            return 5.4
        if main_attribute == "PDB":
            return 8.7
        if main_attribute in EDB_ATTRIBUTE:
            return 7.0
        
def BUILD_MAIN_ATTRIBUTE_INIT_VALUE_MAP():
    global MAIN_ATTRIBUTE_INIT_VALUE_MAP
    MAIN_ATTRIBUTE_INIT_VALUE_MAP = {}
    for rarity in ["5*"]:
        MAIN_ATTRIBUTE_INIT_VALUE_MAP[rarity] = {}
        for main_attribute in MAIN_ATTRIBUTE:
            MAIN_ATTRIBUTE_INIT_VALUE_MAP[rarity][main_attribute] = _Main_Attribute_init_VALUE(rarity, main_attribute)

def BUILD_MAIN_ATTRIBUTE_MAP_DISTRIBUTION():
    global MAIN_ATTRIBUTE_MAP_DISTRIBUTION
    MAIN_ATTRIBUTE_MAP_DISTRIBUTION = {}
    for artifact_type in TYPE:
        NON_EDB_ATTRIBUTE_PROBABILITIES = [0.0 for i in NON_EDB_ATTRIBUTE]
        EDB_ATTRIBUTE_PROBABILITIES = [0.0 for i in EDB_ATTRIBUTE]
        if artifact_type == "Flower":
            NON_EDB_ATTRIBUTE_PROBABILITIES[0] = 1.0
        if artifact_type == "Feather":
            NON_EDB_ATTRIBUTE_PROBABILITIES[1] = 1.0
        if artifact_type == "Sands":
            NON_EDB_ATTRIBUTE_PROBABILITIES[2] = 0.2668
            NON_EDB_ATTRIBUTE_PROBABILITIES[3] = 0.2666
            NON_EDB_ATTRIBUTE_PROBABILITIES[4] = 0.2666
            NON_EDB_ATTRIBUTE_PROBABILITIES[5] = 0.10
            NON_EDB_ATTRIBUTE_PROBABILITIES[6] = 0.10
        if artifact_type == "Goblet":
            NON_EDB_ATTRIBUTE_PROBABILITIES[2] = 0.1925
            NON_EDB_ATTRIBUTE_PROBABILITIES[3] = 0.1925
            NON_EDB_ATTRIBUTE_PROBABILITIES[4] = 0.19
            NON_EDB_ATTRIBUTE_PROBABILITIES[6] = 0.025
            NON_EDB_ATTRIBUTE_PROBABILITIES[10] = 0.05
            EDB_ATTRIBUTE_PROBABILITIES = [0.05 for i in EDB_ATTRIBUTE]
        if artifact_type == "Circlet":
            NON_EDB_ATTRIBUTE_PROBABILITIES[2] = 0.22
            NON_EDB_ATTRIBUTE_PROBABILITIES[3] = 0.22
            NON_EDB_ATTRIBUTE_PROBABILITIES[4] = 0.22
            NON_EDB_ATTRIBUTE_PROBABILITIES[6] = 0.04
            NON_EDB_ATTRIBUTE_PROBABILITIES[7] = 0.1
            NON_EDB_ATTRIBUTE_PROBABILITIES[8] = 0.1
            NON_EDB_ATTRIBUTE_PROBABILITIES[9] = 0.1
        
        prob = NON_EDB_ATTRIBUTE_PROBABILITIES + EDB_ATTRIBUTE_PROBABILITIES
        MAIN_ATTRIBUTE_MAP_DISTRIBUTION[artifact_type] = prob



def _Sub_Attribute_init_VALUES(rarity: str, sub_attribute: str):
    """Maps rarity and sub_attribute to possible initial values"""
    if rarity == "5*":
        if sub_attribute == "HP":
            return [209.13, 239.0, 268.88, 298.75]
        if sub_attribute == "ATK":
            return [13.62, 15.56, 17.51, 19.45]
        if sub_attribute == "DEF":
            return [16.20, 18.52, 20.83, 23.15]
        if sub_attribute == "HP%":
            return [4.08, 4.66, 5.25, 5.83]
        if sub_attribute == "ATK%":
            return [4.08, 4.66, 5.25, 5.83]
        if sub_attribute == "DEF%":
            return [5.10, 5.83, 6.56, 7.29]
        if sub_attribute == "ER": 
            return [4.53, 5.18, 5.83, 6.48]
        if sub_attribute == "EM":
            return [16.32, 18.65, 20.98, 23.31]
        if sub_attribute == "CD":
            return [5.44, 6.22, 6.99, 7.77]
        if sub_attribute == "CR":
            return [2.72, 3.11, 3.50, 3.89]

def BUILD_SUB_ATTRIBUTE_INIT_VALUES_MAP():
    """Builds the GLOBAL constant (dict) containing rarity-sub_attribute-possible_values mapping"""    
    global SUB_ATTRIBUTE_INIT_VALUES_MAP
    SUB_ATTRIBUTE_INIT_VALUES_MAP = {}
    for rarity in ["5*"]:
        SUB_ATTRIBUTE_INIT_VALUES_MAP[rarity] = {}
        for sub_attribute in SUB_ATTRIBUTE:
            SUB_ATTRIBUTE_INIT_VALUES_MAP[rarity][sub_attribute] = _Sub_Attribute_init_VALUES(rarity, sub_attribute)



def _Sub_Attribute_relative_weights(rarity: str, sub_attribute: str):
    if rarity == "5*":
        if sub_attribute in ["HP", "ATK", "DEF"]:
            return 6.0
        if sub_attribute in ["HP%", "ATK%", "DEF%", "ER", "EM"]:
            return 4.0
        if sub_attribute in ["CD", "CR"]:
            return 3.0
    

def BUILD_SUB_ATTRIBUTE_RELATIVE_WEIGHTS():
    global SUB_ATTRIBUTE_RELATIVE_WEIGHTS
    global SUB_ATTRIBUTE_TOTAL_RELATIVE_WEIGHTS
    SUB_ATTRIBUTE_TOTAL_RELATIVE_WEIGHTS = 0
    SUB_ATTRIBUTE_RELATIVE_WEIGHTS = {}
    for rarity in ["5*"]:
        SUB_ATTRIBUTE_RELATIVE_WEIGHTS[rarity] = {}
        for sub_attribute in SUB_ATTRIBUTE:
            SUB_ATTRIBUTE_RELATIVE_WEIGHTS[rarity][sub_attribute] = _Sub_Attribute_relative_weights(rarity, sub_attribute)
            SUB_ATTRIBUTE_TOTAL_RELATIVE_WEIGHTS += SUB_ATTRIBUTE_RELATIVE_WEIGHTS[rarity][sub_attribute]

def __ContantsBuild__():
    BUILD_MAIN_ATTRIBUTE_INIT_VALUE_MAP()
    BUILD_MAIN_ATTRIBUTE_MAP_DISTRIBUTION()

    BUILD_SUB_ATTRIBUTE_INIT_VALUES_MAP()
    BUILD_SUB_ATTRIBUTE_RELATIVE_WEIGHTS()


__ContantsBuild__()




class _RollValueNamespace:

    def __init__(self, values):
        self._values = values

    @property
    def ROLL_1(self) -> float:
        return self._values[0]

    @property
    def ROLL_2(self) -> float:
        return self._values[1]

    @property
    def ROLL_3(self) -> float:
        return self._values[2]

    @property
    def ROLL_4(self) -> float:
        return self._values[3]

    def __getitem__(self, index):
        return self._values[index]

    def __len__(self):
        return len(self._values)

    def __iter__(self):
        return iter(self._values)


class _SubAttributeInitNamespace:

    def __init__(self, values):
        self._values = values

    def _get(self, attribute):
        return _RollValueNamespace(self._values[attribute])

    @property
    def HP(self) -> _RollValueNamespace:
        return self._get("HP")

    @property
    def ATK(self) -> _RollValueNamespace:
        return self._get("ATK")

    @property
    def DEF(self) -> _RollValueNamespace:
        return self._get("DEF")

    @property
    def HP_PERCENT(self) -> _RollValueNamespace:
        return self._get("HP%")

    @property
    def ATK_PERCENT(self) -> _RollValueNamespace:
        return self._get("ATK%")

    @property
    def DEF_PERCENT(self) -> _RollValueNamespace:
        return self._get("DEF%")

    @property
    def ER(self) -> _RollValueNamespace:
        return self._get("ER")

    @property
    def EM(self) -> _RollValueNamespace:
        return self._get("EM")

    @property
    def CR(self) -> _RollValueNamespace:
        return self._get("CR")

    @property
    def CD(self) -> _RollValueNamespace:
        return self._get("CD")


class _MainAttributeInitNamespace:

    def __init__(self, values):
        self._values = values

    def _get(self, attribute):
        return self._values[attribute]

    @property
    def HP(self) -> float:
        return self._get("HP")

    @property
    def ATK(self) -> float:
        return self._get("ATK")

    @property
    def HP_PERCENT(self) -> float:
        return self._get("HP%")

    @property
    def ATK_PERCENT(self) -> float:
        return self._get("ATK%")

    @property
    def DEF_PERCENT(self) -> float:
        return self._get("DEF%")

    @property
    def ER(self) -> float:
        return self._get("ER")

    @property
    def EM(self) -> float:
        return self._get("EM")

    @property
    def CD(self) -> float:
        return self._get("CD")

    @property
    def CR(self) -> float:
        return self._get("CR")

    @property
    def HB(self) -> float:
        return self._get("HB")

    @property
    def PDB(self) -> float:
        return self._get("PDB")

    @property
    def PYRO_DMG_BONUS(self) -> float:
        return self._get("Pyro DMG Bonus")

    @property
    def HYDRO_DMG_BONUS(self) -> float:
        return self._get("Hydro DMG Bonus")

    @property
    def ELECTRO_DMG_BONUS(self) -> float:
        return self._get("Electro DMG Bonus")

    @property
    def CRYO_DMG_BONUS(self) -> float:
        return self._get("Cryo DMG Bonus")

    @property
    def GEO_DMG_BONUS(self) -> float:
        return self._get("Geo DMG Bonus")

    @property
    def ANEMO_DMG_BONUS(self) -> float:
        return self._get("Anemo DMG Bonus")

    @property
    def DENDRO_DMG_BONUS(self) -> float:
        return self._get("Dendro DMG Bonus")


class _SubAttributeRarityNamespace:

    def __init__(self, values):
        self._values = values

    @property
    def FIVE_STARS(self) -> _SubAttributeInitNamespace:
        return _SubAttributeInitNamespace(self._values["5*"])


class _MainAttributeRarityNamespace:

    def __init__(self, values):
        self._values = values

    @property
    def FIVE_STARS(self) -> _MainAttributeInitNamespace:
        return _MainAttributeInitNamespace(self._values["5*"])



class ArtifactConfig:
    """Mutable, independent copy of the artifact configuration."""

    _FIELDS = (
        "RARITY",
        "RARITY_PROBABILITIES",
        "TYPE",
        "TYPE_PROBABILITIES",
        "NON_EDB_ATTRIBUTE",
        "EDB_ATTRIBUTE",
        "MAIN_ATTRIBUTE",
        "SUB_ATTRIBUTE",
        "MAIN_ATTRIBUTE_VALUES_PER_LEVEL_MAP",
        "MAIN_ATTRIBUTE_INIT_VALUE_MAP",
        "MAIN_ATTRIBUTE_MAP_DISTRIBUTION",
        "SUB_ATTRIBUTE_INIT_VALUES_MAP",
        "SUB_ATTRIBUTE_RELATIVE_WEIGHTS",
        "SUB_ATTRIBUTE_TOTAL_RELATIVE_WEIGHTS",
        "LAST_SUBSTAT_STATE",
        "LAST_SUBSTAT_STATE_PROBABILITIES",
    )

    def __init__(self, **overrides):
        for name in self._FIELDS:
            setattr(self, name, copy.deepcopy(globals()[name]))
        unknown = set(overrides).difference(self._FIELDS)
        if unknown:
            names = ", ".join(sorted(unknown))
            raise TypeError(f"Unknown configuration field(s): {names}")
        for name, value in overrides.items():
            setattr(self, name, copy.deepcopy(value))

    def copy(self):
        """Return an independent copy of this configuration."""
        return ArtifactConfig(**{name: getattr(self, name) for name in self._FIELDS})

    def validate(self):
        """Validate probability distributions and the supported data scope."""
        _validate_probability_pair(self.RARITY, self.RARITY_PROBABILITIES, "rarity")
        _validate_probability_pair(self.TYPE, self.TYPE_PROBABILITIES, "artifact type")
        for artifact_type in self.TYPE:
            if artifact_type not in self.MAIN_ATTRIBUTE_MAP_DISTRIBUTION:
                raise ValueError(f"Missing main-stat distribution for {artifact_type!r}.")
            _validate_probability_pair(
                self.MAIN_ATTRIBUTE,
                self.MAIN_ATTRIBUTE_MAP_DISTRIBUTION[artifact_type],
                f"main stat for {artifact_type}",
            )
        for rarity, probability in zip(self.RARITY, self.RARITY_PROBABILITIES):
            if probability > 0 and rarity not in self.MAIN_ATTRIBUTE_INIT_VALUE_MAP:
                raise NotImplementedError(
                    f"Rarity {rarity!r} has no complete value tables. "
                    "The supplied source data currently supports only '5*'."
                )
        _validate_probability_pair(
            self.LAST_SUBSTAT_STATE,
            self.LAST_SUBSTAT_STATE_PROBABILITIES,
            "last substat state",
        )

        if any(not isinstance(state, bool) for state in self.LAST_SUBSTAT_STATE):
            raise ValueError("Last substat states must be booleans.")
        return True

    @property
    def SubAttributeInitValue(self) -> _SubAttributeRarityNamespace:
        return _SubAttributeRarityNamespace(
            self.SUB_ATTRIBUTE_INIT_VALUES_MAP
        )


    @property
    def MainAttributeInitValue(self) -> _MainAttributeRarityNamespace:
        return _MainAttributeRarityNamespace(
            self.MAIN_ATTRIBUTE_INIT_VALUE_MAP
        )

def _validate_probability_pair(items, probabilities, label):
    if len(items) != len(probabilities):
        raise ValueError(f"The {label} items and probabilities must have equal lengths.")
    if not items:
        raise ValueError(f"The {label} distribution cannot be empty.")
    if any(value < 0 for value in probabilities):
        raise ValueError(f"The {label} probabilities cannot be negative.")
    if sum(probabilities) <= 0:
        raise ValueError(f"The {label} probabilities must have a positive sum.")
    if abs(sum(probabilities) - 1.0) > 1e-9:
        raise ValueError(f"The {label} probabilities must sum to 1.0.")


__all__ = [
    "RARITY",
    "RARITY_PROBABILITIES",
    "TYPE",
    "TYPE_PROBABILITIES",
    "NON_EDB_ATTRIBUTE",
    "EDB_ATTRIBUTE",
    "MAIN_ATTRIBUTE",
    "SUB_ATTRIBUTE",
    "MAIN_ATTRIBUTE_VALUES_PER_LEVEL_MAP",
    "MAIN_ATTRIBUTE_INIT_VALUE_MAP",
    "MAIN_ATTRIBUTE_MAP_DISTRIBUTION",
    "SUB_ATTRIBUTE_INIT_VALUES_MAP",
    "SUB_ATTRIBUTE_RELATIVE_WEIGHTS",
    "SUB_ATTRIBUTE_TOTAL_RELATIVE_WEIGHTS",
    "BUILD_MAIN_ATTRIBUTE_INIT_VALUE_MAP",
    "BUILD_MAIN_ATTRIBUTE_MAP_DISTRIBUTION",
    "BUILD_SUB_ATTRIBUTE_INIT_VALUES_MAP",
    "BUILD_SUB_ATTRIBUTE_RELATIVE_WEIGHTS",
    "LAST_SUBSTAT_STATE",
    "LAST_SUBSTAT_STATE_PROBABILITIES",
    "__ContantsBuild__",
    "ArtifactConfig",
]
