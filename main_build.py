from artifact_sim import (
    ArtifactBuilder,
    ArtifactConfig,
)

from artifact_sim.enums import (
    ArtifactRarity,
    ArtifactType,
    MainAttribute,
    SubAttribute,
    LastSubstatState,
)
from artifact_sim.literal import MainStat, SubStat, Affix

config = ArtifactConfig()
builder = ArtifactBuilder(config)

rarity = ArtifactRarity.FIVE_STAR

main_stat = MainStat(attribute=MainAttribute.PYRO_DMG_BONUS, value=config.MainAttributeInitValue.FIVE_STARS.PYRO_DMG_BONUS)

sub_stat_1 = SubStat(attribute=SubAttribute.CR, value=config.SubAttributeInitValue.FIVE_STARS.CR.ROLL_2)
sub_stat_2 = SubStat(attribute=SubAttribute.CD, value=config.SubAttributeInitValue.FIVE_STARS.CD.ROLL_3)
sub_stat_3 = SubStat(attribute=SubAttribute.ATK_PERCENT, value=config.SubAttributeInitValue.FIVE_STARS.ATK_PERCENT.ROLL_1)
sub_stat_4 = SubStat(attribute=SubAttribute.ER, value=config.SubAttributeInitValue.FIVE_STARS.ER.ROLL_1)

affix = Affix(sub_stat_1=sub_stat_1, sub_stat_2=sub_stat_2, sub_stat_3=sub_stat_3, sub_stat_4=sub_stat_4)

# Pending to make both affix and main_stat an object: RV_Artifact_Affix and RV_Main_Stat respectively, so that they can be validated and generated properly. For now, we will use the values directly.

artifact = builder.build(
    rarity = rarity,
    type = ArtifactType.GOBLET,
    main_stat = main_stat,
    affix = affix,
    last_substat_state = LastSubstatState.LOCKED
)

builder.upgrade(artifact, levels=20)
for snapshot in artifact.history():
    print(snapshot)