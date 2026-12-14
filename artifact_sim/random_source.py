"""Reproducible random sampling based on Python's standard library."""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")


class RandomSource:
    """Small random-number source shared by an artifact and its RV objects."""

    def __init__(self, seed=None, rng: random.Random | None = None):
        if seed is not None and rng is not None:
            raise ValueError("Pass either seed or rng, not both.")
        self._random = rng if rng is not None else random.Random(seed)

    def choice(self, population: Sequence[T], weights: Sequence[float] | None = None) -> T:
        """Choose one item uniformly or according to relative weights."""
        if not population:
            raise ValueError("Cannot choose from an empty population.")
        if weights is None:
            return self._random.choice(population)
        if len(population) != len(weights):
            raise ValueError("Population and weights must have equal lengths.")
        numeric_weights = [float(weight) for weight in weights]
        if any(not math.isfinite(weight) or weight < 0 for weight in numeric_weights):
            raise ValueError("Weights must be finite and non-negative.")
        if sum(numeric_weights) <= 0:
            raise ValueError("At least one weight must be positive.")
        return self._random.choices(list(population), weights=numeric_weights, k=1)[0]

    def random(self) -> float:
        """Return a random float in the interval [0.0, 1.0)."""
        return self._random.random()
