from artifact_sim import ArtifactBuilder, SimulationEngine
from artifact_sim.literal import MainStat, Affix, SubStat

builder = ArtifactBuilder()

base_artifact = builder.build(
    rarity="5*",
    type="Goblet",
    main_stat=MainStat("Pyro DMG Bonus", 7.0),
    affix=Affix(
        sub_stat_1=SubStat("CR", 3.89),
        sub_stat_2=SubStat("CD", 7.77),
        sub_stat_3=SubStat("ATK%", 4.66),
        sub_stat_4=SubStat("ER", 5.18),
    ),
    last_substat_state=True,
)

engine = SimulationEngine()

results = engine.run_upgrades(
    artifact=base_artifact,
    quantity=1_000,
    target_level=20,
)

summary = engine.summarize_upgrades(results)

print(engine.format_upgrade_summary(summary))