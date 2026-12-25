"""Ngẫu nhiên có seed: cùng seed thì ván diễn ra y hệt."""

import random


class Rng:
    def __init__(self, seed: int) -> None:
        self._random = random.Random(seed)

    def random(self) -> float:
        return self._random.random()

    def choice(self, items):
        return self._random.choice(items)
