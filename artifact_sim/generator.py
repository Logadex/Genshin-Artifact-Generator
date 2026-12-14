"""Factory operations for generating and improving artifacts."""

from __future__ import annotations

import random

from .artifact import Artifact
from .config import ArtifactConfig
from .random_source import RandomSource


class ArtifactGenerator:
    """Generate individual artifacts and apply their level-up events."""

    def __init__(
        self,
        seed=None,
        upgrade_seed=None,
        rng: RandomSource | random.Random | None = None,
        config: ArtifactConfig | None = None,
    ):
        if seed is not None and rng is not None:
            raise ValueError("Pass either seed or rng, not both.")

        if isinstance(rng, RandomSource):
            self.rng = rng
        elif isinstance(rng, random.Random):
            self.rng = RandomSource(rng=rng)
        elif rng is None:
            self.rng = RandomSource(seed=seed)
        else:
            raise TypeError("rng must be RandomSource or random.Random.")

        self.upgrade_rng = RandomSource(seed=upgrade_seed)

        self.config = config if config is not None else ArtifactConfig()
        self.config.validate()

    def generate(self) -> Artifact:
        return Artifact(
            rng=self.rng,
            config=self.config,
            upgrade_rng=self.upgrade_rng,
        )

    def generate_many(self, quantity: int) -> list[Artifact]:
        """Generate multiple independent artifacts without upgrading them."""
        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise TypeError("quantity must be an integer.")
        if quantity < 0:
            raise ValueError("quantity cannot be negative.")
        return [self.generate() for _ in range(quantity)]

    def upgrade(self, artifact: Artifact, levels: int = 4) -> Artifact:
        """Increase an artifact by the requested number of levels."""
        if not isinstance(artifact, Artifact):
            raise TypeError("artifact must be an Artifact instance.")
        return artifact.upgrade(levels)
