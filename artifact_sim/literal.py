from typing import Literal, TypeAlias


Literal_ArtifactRarity: TypeAlias = Literal[
    "1*", "2*", "3*", "4*", "5*"
]

Literal_ArtifactType: TypeAlias = Literal[
    "Flower", "Feather", "Sands", "Goblet", "Circlet"
]

Literal_MainAttribute: TypeAlias = Literal[
    "HP", "ATK", "HP%", "ATK%", "DEF%",
    "ER", "EM", "CD", "CR", "HB", "PDB",
    "Pyro DMG Bonus", "Hydro DMG Bonus",
    "Electro DMG Bonus", "Cryo DMG Bonus",
    "Geo DMG Bonus", "Anemo DMG Bonus",
    "Dendro DMG Bonus",
]

Literal_SubAttribute: TypeAlias = Literal[
    "HP", "ATK", "DEF", "HP%", "ATK%",
    "DEF%", "ER", "EM", "CR", "CD"
]


class MainStat:
    def __init__(self, attribute: Literal[
            "HP", "ATK", "HP%", "ATK%", "DEF%",
            "ER", "EM", "CD", "CR", "HB", "PDB",
            "Pyro DMG Bonus", "Hydro DMG Bonus",
            "Electro DMG Bonus", "Cryo DMG Bonus",
            "Geo DMG Bonus", "Anemo DMG Bonus",
            "Dendro DMG Bonus",
        ], value: float):
        self.attribute = attribute
        self.value = value

    def __repr__(self):
        return f"MainStat(attribute={self.attribute}, value={self.value})"
    
class SubStat:
    def __init__(self, attribute: Literal[
            "HP", "ATK", "DEF", "HP%", "ATK%",
            "DEF%", "ER", "EM", "CR", "CD"
        ], value: float):
        self.attribute = attribute
        self.value = value

    def __repr__(self):
        return f"SubStat(attribute={self.attribute}, value={self.value})"
    
class Affix:
    def __init__(self, sub_stat_1: SubStat | None = None, sub_stat_2: SubStat | None = None, sub_stat_3: SubStat | None = None, sub_stat_4: SubStat | None = None):
        self.sub_stat_1 = sub_stat_1
        self.sub_stat_2 = sub_stat_2
        self.sub_stat_3 = sub_stat_3
        self.sub_stat_4 = sub_stat_4
        
    def __repr__(self):
        return f"Affix(sub_stat_1={self.sub_stat_1}, sub_stat_2={self.sub_stat_2}, sub_stat_3={self.sub_stat_3}, sub_stat_4={self.sub_stat_4})"