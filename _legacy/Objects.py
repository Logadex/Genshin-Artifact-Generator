import numpy as np

from typing import Literal
from _legacy.Constants import *

class RV_Artifact_Rarity:
    
    def __init__(self):
        """Random Variable. Artifact Rarity"""
        pass
    
    @property
    def distribution(self):
        """Returns a dictionary containing the artifact rarity distribution."""
        return {RARITY[i]: RARITY_PROBABILITIES[i] for i in range(5)}
    
    def rnd(self)->Literal['1*', '2*', '3*', '4*', '5*']:
        """
            Returns a random artifact rarity. The distribution is previously defined.
        """
        rarity = np.random.choice(RARITY, p=RARITY_PROBABILITIES)
        return str(rarity)

class RV_Artifact_Type:
    
    def __init__(self):
        """Random Variable. Artifact Type"""
        pass
    
    @property
    def distribution(self):
        """Returns a dictionary containing the artifact type distribution."""
        return {TYPE[i]: TYPE_PROBABILITIES[i] for i in range(5)}
    
    def rnd(self)->Literal['Flower', 'Feather', 'Sands', 'Goblet', 'Circlet']: #This rnd is the only one needed if RV_Artifact_Rarity and RV_Artifact_Type are independent
        """
            Returns a random artifact type. The distribution is previously defined.
        """
        type = np.random.choice(TYPE, p=TYPE_PROBABILITIES)
        return str(type)


class RV_Main_Attribute:
    
    def __init__(self, artifact_type: Literal['Flower', 'Feather', 'Sands', 'Goblet', 'Circlet']):
        """Random Variable. Artifact Main Attribute.
        
        Args:
            artifact_type (str): The Artifact Type. Its required to generate the main attribute, since the random variable depends on it.
        
        """
        self.artifact_type = artifact_type
        self.att = MAIN_ATTRIBUTE
        self.prob = MAIN_ATTRIBUTE_MAP_DISTRIBUTION[self.artifact_type]
        
    @property
    def distribution(self):
        """Returns a dictionary containing the artifact main attribute distribution."""
        return {self.att[i]: self.prob[i] for i in range(len(self.att))}
    
    def rnd(self)-> Literal["HP", "ATK", "HP%", "ATK%", "DEF%", "ER", "EM", "CD", "CR", "HB","PDB","Pyro DMG Bonus", "Hydro DMG Bonus", "Electro DMG Bonus", "Cryo DMG Bonus", "Geo DMG Bonus", "Anemo DMG Bonus", "Dendro DMG Bonus"]:
        """
            Returns a random artifact main attribute. The distribution is previously defined.
        """
        att = np.random.choice(self.att, p=self.prob)
        return str(att)

class RV_Main_Stat:
    
    def __init__(self, artifact_rarity: Literal['1*', '2*', '3*', '4*', '5*'], artifact_type: Literal['Flower', 'Feather', 'Sands', 'Goblet', 'Circlet']):
        """
        Random Variable. Artifact Main Stat.
        
            When calling the constructor, it automatically generates a random main stat, which is the pair (main_attribute, main_attribute_current_VALUE), based on the artifact_rarity and artifact_type.

        Args:
            artifact_rarity (str): Artifact Rarity
            artifact_type (str): Artifact Type

        NOTE: main_attribute depends on artifact_type, and main_attribute_current_VALUE depends on both main_attribute and artifact_rarity.
        """
        self.artifact_rarity = artifact_rarity
        self.artifact_type = artifact_type
        self.main_attribute = RV_Main_Attribute(self.artifact_type).rnd()
        self.main_attribute_current_VALUE = MAIN_ATTRIBUTE_INIT_VALUE_MAP[self.artifact_rarity][self.main_attribute]
        self.LVL = 0
    
    def __str__(self):
        return str((str(self.main_attribute), self.main_attribute_current_VALUE))

    def get(self):
        """Get the pair (main_attribute, main_attribute_current_VALUE)."""
        return (str(self.main_attribute), self.main_attribute_current_VALUE)
    
    def upgrade(self, levels=1):
        """Upgrade the main stat by a certain number of levels.
        Args:
            levels (int, optional): Number of levels to upgrade. Defaults to 1.
        """
        if self.LVL < 20:
            self.LVL += levels
            self.main_attribute_current_VALUE = MAIN_ATTRIBUTE_VALUES_PER_LEVEL_MAP[self.artifact_rarity][self.main_attribute][self.LVL]
        else:
            print("Max artifact level reached")

def Sub_Attribute_init_VALUE(artifact_rarity: Literal['1*', '2*', '3*', '4*', '5*'], sub_attribute: str):
    """Maps rarity and sub_attribute to a single initial value (randomly) chosen from the possible ones"""
    values = SUB_ATTRIBUTE_INIT_VALUES_MAP[artifact_rarity][sub_attribute]
    return float(np.random.choice(values)) #Uniform
        

class RV_Sub_Attribute:
    
    def __init__(self, artifact_rarity: Literal['1*', '2*', '3*', '4*', '5*']):
        """Random Variable. Artifact Sub Attribute.
        
        Args:
            artifact_rarity (str): The Artifact Rarity. Its required to generate a sub attribute, since the random variable depends on it.
        
        """
        self.artifact_rarity = artifact_rarity
    
    def independent_rnd(self, sub_attribute: str):
        """
        Generates a random sub_attribute and its initial value (using an independent distribution).
        
        Args:
            sub_attribute (str): The sub attribute from which is desired to get the initial value (random) for.
        """
        return (sub_attribute, Sub_Attribute_init_VALUE(self.artifact_rarity, sub_attribute))
    
    def Sub_Attribute_probability(self, sub_attribute: str, not_available_attributes: list,rarity = "5*"):
        """Probability of sub_attribute given not_available_attributes based on relative weights.
        
        Args:
            sub_attribute (str): The sub attribute which is desired to get its probability of occurrence.
            not_available_attributes (list): List of sub attributes that are not available. Its nessesary to compute the conditional probability since it allows to decide what relative weights use or not. If all sub attributes are available, then an empty list must be provided.
            rarity (str, optional): Rarity of the artifact. Defaults to "5*".
        """
        if sub_attribute in not_available_attributes:
            return None
        else:
            sub_attribute_weight = SUB_ATTRIBUTE_RELATIVE_WEIGHTS[rarity][sub_attribute]
            NOT_AVAILABLE_SUB_ATTRIBUTE_RELATIVE_WEIGHTS = []
            for attr in not_available_attributes:
                if attr in SUB_ATTRIBUTE:
                    NOT_AVAILABLE_SUB_ATTRIBUTE_RELATIVE_WEIGHTS.append(SUB_ATTRIBUTE_RELATIVE_WEIGHTS[rarity][attr])
                else:
                    NOT_AVAILABLE_SUB_ATTRIBUTE_RELATIVE_WEIGHTS.append(0)
            total_available_weight = SUB_ATTRIBUTE_TOTAL_RELATIVE_WEIGHTS - sum(NOT_AVAILABLE_SUB_ATTRIBUTE_RELATIVE_WEIGHTS)
            return sub_attribute_weight/total_available_weight

    def Get_Sub_Attribute_MAP_DISTRIBUTION(self,not_available_attributes: list):
        """Get the sub attribute map distribution given that some sub attributes are not available.

        Args:
            not_available_attributes (list): List of sub attributes that are not available. Its necessary to compute the conditional probability since it allows to decide what relative weights use or not. If all sub attributes are available, then an empty list must be provided.
        """
        SUB_ATTRIBUTE_MAP_DISTRIBUTION = {}
        for sub_attribute in SUB_ATTRIBUTE:
            if sub_attribute not in not_available_attributes:
                SUB_ATTRIBUTE_MAP_DISTRIBUTION[sub_attribute] = self.Sub_Attribute_probability(sub_attribute, not_available_attributes, self.artifact_rarity)
        return SUB_ATTRIBUTE_MAP_DISTRIBUTION
    
    def rnd(self, not_available_attributes: list): #This rnd is the only one needed if RV_Artifact_Rarity and RV_Sub_Attribute are independent
        """
        Generates a random sub_attribute (using Get_Sub_Attribute_MAP_DISTRIBUTION).
        
        Args:
            not_available_attributes (list): List of previously (not available) existing artifact attributes. Its required to set the distribution (used for random choice calculations), which is computed using Get_Sub_Attribute_MAP_DISTRIBUTION. If all sub attributes are available, then an empty list must be provided.
        """
        not_available_attributes = not_available_attributes.copy()
        map = self.Get_Sub_Attribute_MAP_DISTRIBUTION(not_available_attributes)
        sub_attribute = np.random.choice(list(map.keys()), p=list(map.values()))
        return str(sub_attribute)

class RV_Sub_Stat:
    
    def __init__(self, artifact_rarity: Literal['1*', '2*', '3*', '4*', '5*'], prev_artifact_attributes: list):
        """
        Random Variable. Artifact Sub Stat.
        
            When calling the constructor, it automatically generates a random sub stat, which is the pair (sub_attribute, sub_attribute_current_VALUE), based on artifact_rarity and prev_artifact_attributes.

        Args:
            artifact_rarity (str): Artifact Rarity
            prev_artifact_attributes (str): Artifact Artibutes previously existing in the artifact.

        NOTE: sub_attribute depends on prev_artifact_attributes, and sub_attribute_current_VALUE depends on both artifact_rarity and sub_attribute.
        """
        self.artifact_rarity = artifact_rarity
        self.prev_artifact_attributes = prev_artifact_attributes
        self.sub_attribute = RV_Sub_Attribute(self.artifact_rarity).rnd(self.prev_artifact_attributes)
        self.sub_attribute_current_VALUE = Sub_Attribute_init_VALUE(self.artifact_rarity, self.sub_attribute)
        self.LVL = 0
        
    def __str__(self):
        return str((self.sub_attribute, self.sub_attribute_current_VALUE))
        
    def get(self):
        """Get the pair (sub_attribute, sub_attribute_current_VALUE)."""
        return (self.sub_attribute, self.sub_attribute_current_VALUE)
    
    def upgrade(self, levels=4):
        """Upgrade the sub stat by a certain number of levels.
        Args:
            levels (int, optional): Number of levels to upgrade. Defaults to 4.
        """
        if self.LVL < 20:
            self.LVL += levels
            self.sub_attribute_current_VALUE += Sub_Attribute_init_VALUE(self.artifact_rarity, self.sub_attribute)
        else:
            print("Max artifact level reached")

class RV_Artifact_Affix:
    def __init__(self, artifact_rarity: Literal['1*', '2*', '3*', '4*', '5*'], main_attribute: str):
        """
        Random Variable. Artifact Affix
            When calling the constructor, it automatically generates a corresponding number of random sub stats, based on artifact_rarity and main_attribute.

        Args:
            artifact_rarity (str): Artifact Rarity
            main_attribute (str): Artifact Main Attribute
            
        NOTE: The amount of sub stats depends on artifact_rarity. Since the choice of each sub attribute depends on the previously existing attributes, the first sub attribute then needs the main_attribute to be randomly determinated.
        """
        self.artifact_rarity = artifact_rarity
        self.main_attribute = main_attribute
        if self.artifact_rarity == "5*":
            self.__object_sub_stat_1 = RV_Sub_Stat(self.artifact_rarity, [self.main_attribute])
            self.__object_sub_stat_2 = RV_Sub_Stat(self.artifact_rarity, [self.main_attribute, self.__object_sub_stat_1.get()[0]])
            self.__object_sub_stat_3 = RV_Sub_Stat(self.artifact_rarity, [self.main_attribute, self.__object_sub_stat_1.get()[0], self.__object_sub_stat_2.get()[0]])
            self.__object_sub_stat_4 = RV_Sub_Stat(self.artifact_rarity, [self.main_attribute, self.__object_sub_stat_1.get()[0], self.__object_sub_stat_2.get()[0], self.__object_sub_stat_3.get()[0]])
        self.LVL = 0
    
    @property
    def sub_stat_1(self):
        """Get the first sub stat."""
        try:
            return self.__object_sub_stat_1.get()
        except:
            return None
    
    @property
    def sub_stat_2(self):
        """Get the second sub stat."""
        try:
            return self.__object_sub_stat_2.get()
        except:
            return None
    
    @property
    def sub_stat_3(self):
        """Get the third sub stat."""
        try:
            return self.__object_sub_stat_3.get()
        except:
            return None
    
    @property
    def sub_stat_4(self):
        """Get the fourth sub stat."""
        try:
            return self.__object_sub_stat_4.get()
        except:
            return None
    
    def get(self):
        """Get the dictionary containing all sub stats.
        
        NOTE: Currently works only for 5* artifacts.
        """
        return {"sub_stat_1": self.sub_stat_1, "sub_stat_2": self.sub_stat_2, "sub_stat_3": self.sub_stat_3, "sub_stat_4": self.sub_stat_4}
    
    def upgrade(self, levels=4):
        """Upgrade the sub stat by a certain number of levels.
        Args:
            levels (int, optional): Number of levels to upgrade. Defaults to 4.
        """
        if self.LVL < 20:
            self.LVL += levels
            sub_stats_to_upgrade = [self.__object_sub_stat_1, self.__object_sub_stat_2, self.__object_sub_stat_3, self.__object_sub_stat_4]
            for i in range(int(levels/4)):
                sub_stat = sub_stats_to_upgrade[int(np.random.choice([0,1,2,3]))]
                sub_stat.upgrade()
        else:
            print("Max artifact level reached")

class Artifact:
    def __init__(self):
        """
        **Genshin Impact Artifact Object.**
            When calling the constructor, it automatically generates all the necessary components (random) of an Artifact, such as rarity, type, main stat, affix (sub stats), last substat state, and level.
        """
        self.rarity = RV_Artifact_Rarity().rnd()
        
        self.type = RV_Artifact_Type().rnd()
        
        self.__object_main_stat = RV_Main_Stat(self.rarity, self.type)
        ## """The RV_Main_Stat object of the Artifact."""
        
        self.__object_affix = RV_Artifact_Affix(self.rarity, self.main_stat[0])
        ## """The RV_Artifact_Affix object of the Artifact."""
        
        # True: Unlocked, False: Locked
        LAST_SUB_ATTRIBUTE_STATE = [True, False]
        LAST_SUB_ATTRIBUTE_STATE_PROBABILITIES = [0.5,0.5]
        self.last_substat_state  = np.random.choice(LAST_SUB_ATTRIBUTE_STATE, p=LAST_SUB_ATTRIBUTE_STATE_PROBABILITIES)
        
        self.LVL = 0
        
        self.__timeline = {"Level 0": self.__main_dict__()}
        
    def __str__(self):
        text = "{"
        text += "'rarity': " + str(self.rarity) + ", "
        text += "'type': " + str(self.type) + ", "
        text += "'main_stat': " + str(self.main_stat) + ", "
        text += "'affix': " + str(self.affix) + ", "
        text += "'last_substat_state': " + str(self.last_substat_state) + ", "
        text += "'LVL': " + str(self.LVL)
        text += "}"
        return text

    @property
    def main_stat(self):
        """The RV_Main_Stat object of the Artifact."""
        return self.__object_main_stat.get()
    
    @property
    def affix(self):
        """Dictionary containing the sub stats."""
        return  self.__object_affix.get()   
    
    def __main_dict__(self):
        """Returns a dictionary representation of the Artifact object."""        
        return {"rarity": str(self.rarity), "type": str(self.type), "main_stat": self.main_stat, "affix": self.affix, "last_substat_state": self.last_substat_state, "LVL": self.LVL}
    
    def upgrade(self, levels = 4):
        """Upgrade the artifact by a certain number of levels.
        Args:
            levels (int, optional): Number of levels to upgrade. Defaults to 4.
        """
        if self.last_substat_state:
            if self.LVL <=16:
                self.LVL += levels
                self.__object_main_stat.upgrade(levels)
                self.__object_affix.upgrade(levels)
            else:
                print("Max artifact level reached")
        else:
            self.LVL += levels
            self.__object_main_stat.upgrade(levels)
            self.last_substat_state = True
            self.__object_affix.upgrade(levels)
        self.__timeline["Level "+str(self.LVL)] = self.__main_dict__()
