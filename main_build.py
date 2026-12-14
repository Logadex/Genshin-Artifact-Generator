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
        config.SUB_ATTRIBUTE_INIT_VALUES_MAP[rarity][SubAttribute.CR][3],
    ),
    "sub_stat_2": (
        SubAttribute.CD,
        config.SUB_ATTRIBUTE_INIT_VALUES_MAP[rarity][SubAttribute.CD][3],
    ),
    "sub_stat_3": (
        SubAttribute.ATK_PERCENT,
        config.SUB_ATTRIBUTE_INIT_VALUES_MAP[rarity][SubAttribute.ATK_PERCENT][1],
    ),
    "sub_stat_4": (
        SubAttribute.ER,
        config.SUB_ATTRIBUTE_INIT_VALUES_MAP[rarity][SubAttribute.ER][1],
    ),
}

artifact = builder.build(
    rarity=rarity,
    type=ArtifactType.GOBLET,
    main_stat=(
        MainAttribute.PYRO_DMG_BONUS,
        config.MAIN_ATTRIBUTE_INIT_VALUE_MAP[rarity][
            MainAttribute.PYRO_DMG_BONUS.value
        ],
    ),
    affix=affix,
    last_substat_state=LastSubstatState.LOCKED
)

builder.upgrade(artifact, levels=20)
for snapshot in artifact.history():
    print(snapshot)