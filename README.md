# Genshin Impact Artifact Simulator

A small, reproducible Python library for generating Genshin Impact artifacts, applying level-up events, and running batch simulations.

The project keeps the original random-variable-oriented design. Artifact properties are represented by explicit `RV_*` objects rather than being collapsed into generic stat records.

## Features

- Generate one artifact or a batch of artifacts.
- Preserve the original domain classes and familiar methods such as `rnd()`, `distribution`, `get()`, and `upgrade()`.
- Keep all four substat objects from level 0, even when the fourth substat starts locked.
- Apply a reproducible random sequence using a local `random.Random` instance.
- Configure probabilities and values through a separate `ArtifactConfig` object.
- Keep a level-by-level artifact timeline.
- Run batch simulations and summarize observed distributions.
- Use the Python standard library only; NumPy is not required.

## Requirements

- Python 3.10 or newer
- No third-party runtime dependencies

## Installation

From the project directory:

```bash
python -m pip install -e .
```

For development, run the test suite with:

```bash
python -m unittest discover -s tests -v
```

## Quick start

```python
from artifact_sim import ArtifactGenerator, SimulationEngine

# The seed makes the sequence reproducible.
generator = ArtifactGenerator(seed=42)

# Generate one artifact at level 0.
artifact = generator.generate()
print(artifact)
print(artifact.to_dict())

# Add 20 levels to that artifact.
generator.upgrade(artifact, levels=20)
print(artifact.LVL)
print(artifact.affix)
print(artifact.to_dict(include_history=True))

# Generate and upgrade a batch to an absolute target level.
engine = SimulationEngine(generator)
artifacts = engine.run(quantity=10_000, target_level=20)
summary = engine.summarize(artifacts)
print(summary["main_stat_frequencies"])
```

`ArtifactGenerator.upgrade(artifact, levels=20)` adds 20 levels to the supplied artifact. In contrast, `SimulationEngine.run(..., target_level=20)` creates new level-0 artifacts and finishes each one at absolute level 20.

## Project layout

```text
genshin-artifact-simulator/
├── artifact_sim/
│   ├── __init__.py
│   ├── artifact.py          # Artifact state and level-up timeline
│   ├── config.py            # Original distributions, values, and configuration
│   ├── engine.py            # Batch execution and summaries
│   ├── generator.py         # Individual and batch generation operations
│   ├── random_source.py     # Seeded random-number source
│   └── random_variables.py  # Original RV_* domain objects
├── Constants.py             # Compatibility imports for the original module name
├── Objects.py               # Compatibility imports for the original module name
├── pyproject.toml
└── README.md
```

## Main objects

The public API retains these names from the original implementation:

| Object | Responsibility |
|---|---|
| `Artifact` | Complete artifact state, current level, and upgrade timeline |
| `RV_Artifact_Rarity` | Samples artifact rarity |
| `RV_Artifact_Type` | Samples Flower, Feather, Sands, Goblet, or Circlet |
| `RV_Main_Attribute` | Samples the main attribute based on artifact type |
| `RV_Main_Stat` | Holds the main attribute and its value at the current level |
| `RV_Sub_Attribute` | Samples a subattribute using conditional relative weights |
| `RV_Sub_Stat` | Holds one generated subattribute and its current value |
| `RV_Artifact_Affix` | Owns the four `RV_Sub_Stat` objects and applies substat rolls |
| `ArtifactGenerator` | Creates artifacts and applies requested level increases |
| `SimulationEngine` | Generates batches and calculates summary statistics |

The original typo `RV_Artiffact_Affix` remains available as an alias of `RV_Artifact_Affix` for compatibility.

Each random-variable class can be instantiated and inspected independently. For example:

```python
from artifact_sim import RV_Artifact_Rarity, RV_Main_Attribute, RV_Sub_Attribute

rarity_rv = RV_Artifact_Rarity()
print(rarity_rv.distribution)
print(rarity_rv.rnd())

main_attribute_rv = RV_Main_Attribute("Sands")
print(main_attribute_rv.distribution)
print(main_attribute_rv.rnd())

sub_attribute_rv = RV_Sub_Attribute("5*")
print(sub_attribute_rv.Get_Sub_Attribute_MAP_DISTRIBUTION(["HP%", "CR"]))
print(sub_attribute_rv.rnd(["HP%", "CR"]))
```

## Substat generation and unlocking

The model deliberately distinguishes **substat generation** from **substat unlocking**:

1. All four `RV_Sub_Stat` objects, including their attributes and initial values, are generated when the artifact is created.
2. `last_substat_state = True` means the fourth substat starts unlocked.
3. `last_substat_state = False` means the fourth substat exists internally but is locked. `affix` still returns all four generated substats; `visible_affix` returns only the first three until the fourth is unlocked.
4. When a locked artifact reaches its first `+4` event, the fourth substat is unlocked without receiving an upgrade roll in that same event.
5. If the fourth substat was already unlocked at level 0, the `+4` event applies one random upgrade roll to one of the four substats.
6. Every later `+4` event applies one random upgrade roll to one of the four substats.

This follows the behavior clarified for this refactor. The original `Objects.py` generated four substats immediately, but its locked branch still called `self.__object_affix.upgrade(levels)`. The refactor intentionally changes that branch so the unlock event does not add an extra substat roll.

Consequently, an artifact that starts with its fourth substat locked receives four substat upgrade rolls by `+20`; an artifact that starts with the fourth substat unlocked receives five.

## Configuration

The original defaults are kept in `artifact_sim/config.py`. The current source data defines complete value and weight maps for five-star artifacts only. The default rarity distribution therefore remains:

```python
RARITY = ["1*", "2*", "3*", "4*", "5*"]
RARITY_PROBABILITIES = [0, 0, 0, 0, 1.0]
```

Artifact types remain uniformly distributed:

```python
TYPE = ["Flower", "Feather", "Sands", "Goblet", "Circlet"]
TYPE_PROBABILITIES = [0.2, 0.2, 0.2, 0.2, 0.2]
```

To change values without editing the generation implementation, create and modify an independent configuration object:

```python
from artifact_sim import ArtifactConfig, ArtifactGenerator

config = ArtifactConfig()
config.TYPE_PROBABILITIES = [1.0, 0.0, 0.0, 0.0, 0.0]

# Change an individual main-stat distribution if needed.
config.MAIN_ATTRIBUTE_MAP_DISTRIBUTION["Sands"] = [
    0.0, 0.0, 0.30, 0.30, 0.20, 0.10, 0.10,
    0.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
]

generator = ArtifactGenerator(seed=123, config=config)
artifact = generator.generate()
```

`ArtifactConfig()` copies the defaults, so changing one configuration does not mutate other generator instances. Probability distributions must be non-negative and sum to `1.0`. Relative substat weights do not need to sum to `1.0`; the remaining weights are normalized when the conditional distribution is calculated.

The following original data structures are exposed on `ArtifactConfig` and in `artifact_sim.config`:

- `RARITY`, `RARITY_PROBABILITIES`
- `TYPE`, `TYPE_PROBABILITIES`
- `NON_EDB_ATTRIBUTE`, `EDB_ATTRIBUTE`, `MAIN_ATTRIBUTE`, `SUB_ATTRIBUTE`
- `MAIN_ATTRIBUTE_MAP_DISTRIBUTION`
- `MAIN_ATTRIBUTE_INIT_VALUE_MAP`
- `MAIN_ATTRIBUTE_VALUES_PER_LEVEL_MAP`
- `SUB_ATTRIBUTE_INIT_VALUES_MAP`
- `SUB_ATTRIBUTE_RELATIVE_WEIGHTS`
- `SUB_ATTRIBUTE_TOTAL_RELATIVE_WEIGHTS`

The numeric values and default distributions were carried over from the supplied `Constants.py`; they have not been independently verified against a live game client or an external game-data source.

## Randomness and reproducibility

Each `ArtifactGenerator` owns one random source and shares it with the random-variable objects it creates. A seed therefore reproduces the generated sequence without changing Python's global random state:

```python
first = ArtifactGenerator(seed=2026)
second = ArtifactGenerator(seed=2026)

artifact_a = first.generate()
artifact_b = second.generate()

assert artifact_a.to_dict() == artifact_b.to_dict()
```

The implementation uses `random.Random` rather than NumPy. For the current object-by-object sampling process and moderate batch simulations, the standard library provides weighted selection, a local seeded state, and no additional dependency. NumPy would become more useful if the simulator were redesigned around vectorized arrays for very large experiments; that is not required by the current object-oriented API.

A `random.Random` instance can also be supplied directly:

```python
import random
from artifact_sim import ArtifactGenerator

generator = ArtifactGenerator(rng=random.Random(99))
```

## Batch summary

`SimulationEngine.summarize(artifacts)` returns a dictionary containing counts and empirical frequencies for rarity, type, main stats, all generated substats, and currently visible substats. It also reports the number and frequency of artifacts whose fourth substat is unlocked, plus average artifact level and main-stat value.

The summary describes the supplied artifact list. It does not attempt to predict future probabilities or optimize artifact builds.

## Compatibility with the original modules

Existing imports can continue to use the original module names:

```python
from Objects import Artifact, RV_Artiffact_Affix, RV_Sub_Stat
from Constants import RARITY, RARITY_PROBABILITIES
```

New code should prefer imports from `artifact_sim`:

```python
from artifact_sim import Artifact, ArtifactGenerator, SimulationEngine
```

## Scope and limitations

- The supplied constants contain complete artifact value and substat-weight data for five-star artifacts. Other rarities are not presented as supported; assigning them a non-zero generation probability raises a clear error.
- The simulator models the original five artifact types and main/substat distributions in the supplied source files.
- Artifact upgrades are accepted in positive multiples of four and cannot exceed level 20.
- The model retains the original values as provided. It does not automatically update itself when the game changes.
- This is a simulation library, not an optimizer or an in-game integration.
