"""Những việc lính làm được trong một lượt.

Giá trị của mỗi hành động là (loại, lệch hàng, lệch cột).
"""

from enum import Enum


class Action(Enum):
    MOVE_UP = ("move", -1, 0)
    MOVE_DOWN = ("move", 1, 0)
    MOVE_LEFT = ("move", 0, -1)
    MOVE_RIGHT = ("move", 0, 1)
    SPRAY_UP = ("spray", -1, 0)
    SPRAY_DOWN = ("spray", 1, 0)
    SPRAY_LEFT = ("spray", 0, -1)
    SPRAY_RIGHT = ("spray", 0, 1)
    WAIT = ("wait", 0, 0)

    @property
    def kind(self) -> str:
        return self.value[0]

    @property
    def offset(self) -> tuple[int, int]:
        return self.value[1], self.value[2]
