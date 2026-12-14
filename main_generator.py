from artifact_sim import ArtifactGenerator, SimulationEngine

# The seed makes the sequence reproducible.
generator = ArtifactGenerator(seed=15)

# Generate one artifact at level 0.
artifact = generator.generate()

# Add 20 levels to that artifact.
generator.upgrade(artifact, levels=20)
for snapshot in artifact.history():
    print(snapshot)

# Generate and upgrade a batch to an absolute target level.
# engine = SimulationEngine(generator)
# artifacts = engine.run(quantity=10_000, target_level=20)
# summary = engine.summarize(artifacts)
# print(summary["main_stat_frequencies"])