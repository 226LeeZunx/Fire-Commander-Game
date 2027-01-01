"""Một ô lựa chọn bấm để đổi vòng: phe lính, phe lửa, gió, heuristic, tốc độ."""


class Choice:
    def __init__(self, options: dict, start: str | None = None) -> None:
        self.options = options
        self.index = 0 if start is None else list(options).index(start)

    @property
    def name(self) -> str:
        return list(self.options)[self.index]

    @property
    def value(self):
        return self.options[self.name]

    def next(self) -> None:
        self.index = (self.index + 1) % len(self.options)

    def pick(self, name: str) -> None:
        self.index = list(self.options).index(name)
