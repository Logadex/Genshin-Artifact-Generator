from artifact_sim import ArtifactBuilder, SimulationEngine

builder = ArtifactBuilder()

base_artifact = builder.build(
    rarity="5*",
    type="Goblet",
    main_stat=("Pyro DMG Bonus", 7.0),
    affix={
        "sub_stat_1": ("CR", 3.89),
        "sub_stat_2": ("CD", 7.77),
        "sub_stat_3": ("ATK%", 4.66),
        "sub_stat_4": ("ER", 5.18),
    },
    last_substat_state=True,
)

print(base_artifact)

engine = SimulationEngine()

results = engine.run_upgrades(
    artifact=base_artifact,
    quantity=10,
    target_level=20,
    upgrade_seed=42,
)
for artifact in results:
    print(artifact)