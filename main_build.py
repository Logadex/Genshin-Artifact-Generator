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

config = ArtifactConfig()
builder = ArtifactBuilder(config)

rarity = ArtifactRarity.FIVE_STAR

affix = {
    "sub_stat_1": (
        SubAttribute.CR,
        config.SubAttributeInitValue.FIVE_STARS.CR.ROLL_2,
    ),
    "sub_stat_2": (
        SubAttribute.CD,
        config.SubAttributeInitValue.FIVE_STARS.CD.ROLL_3,
    ),
    "sub_stat_3": (
        SubAttribute.ATK_PERCENT,
        config.SubAttributeInitValue.FIVE_STARS.ATK_PERCENT.ROLL_1,
    ),
    "sub_stat_4": (
        SubAttribute.ER,
        config.SubAttributeInitValue.FIVE_STARS.ER.ROLL_1,
    ),
}

artifact = builder.build(
    rarity=rarity,
    type=ArtifactType.GOBLET,
    main_stat=(
        MainAttribute.PYRO_DMG_BONUS,
        config.MainAttributeInitValue.FIVE_STARS.PYRO_DMG_BONUS,
    ),
    affix=affix,
    last_substat_state=LastSubstatState.LOCKED
)

builder.upgrade(artifact, levels=20)
for snapshot in artifact.history():
    print(snapshot)