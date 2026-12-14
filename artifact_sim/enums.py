
from enum import Enum


class ArtifactRarity(str, Enum):
    ONE_STAR = "1*"
    TWO_STAR = "2*"
    THREE_STAR = "3*"
    FOUR_STAR = "4*"
    FIVE_STAR = "5*"


class ArtifactType(str, Enum):
    FLOWER = "Flower"
    FEATHER = "Feather"
    SANDS = "Sands"
    GOBLET = "Goblet"
    CIRCLET = "Circlet"


class MainAttribute(str, Enum):
    HP = "HP"
    ATK = "ATK"
    HP_PERCENT = "HP%"
    ATK_PERCENT = "ATK%"
    DEF_PERCENT = "DEF%"
    ER = "ER"
    EM = "EM"
    CD = "CD"
    CR = "CR"
    HB = "HB"
    PDB = "PDB"

    PYRO_DMG_BONUS = "Pyro DMG Bonus"
    HYDRO_DMG_BONUS = "Hydro DMG Bonus"
    ELECTRO_DMG_BONUS = "Electro DMG Bonus"
    CRYO_DMG_BONUS = "Cryo DMG Bonus"
    GEO_DMG_BONUS = "Geo DMG Bonus"
    ANEMO_DMG_BONUS = "Anemo DMG Bonus"
    DENDRO_DMG_BONUS = "Dendro DMG Bonus"


class SubAttribute(str, Enum):
    HP = "HP"
    ATK = "ATK"
    DEF = "DEF"
    HP_PERCENT = "HP%"
    ATK_PERCENT = "ATK%"
    DEF_PERCENT = "DEF%"
    ER = "ER"
    EM = "EM"
    CR = "CR"
    CD = "CD"


class LastSubstatState(Enum):
    UNLOCKED = True
    LOCKED = False
