"""Vẽ bản đồ và bảng bên phải. Chỉ đọc Session, không đổi gì trong đó."""

import pygame

from ..controller.rules import outcome, rescued, score
from ..controller.session import Session

CELL = 42
PANEL = 420
MARGIN = 15
BUTTON_GAP = 31
BUTTON_HEIGHT = 26
TEXT_HEIGHT = 380

TEXT = (235, 235, 235)
BACKGROUND = (30, 30, 36)
BUTTON = (65, 75, 100)
GRID = (50, 50, 55)
ROAD = (185, 185, 180)
HOUSE = (185, 140, 90)
BREAK = (135, 120, 95)
CURVE = (120, 210, 150)
WALL = (65, 65, 75)
FLAME = (230, 75, 20)
EMBER = (255, 195, 30)
VICTIM = (250, 220, 40)
SOLDIER = (30, 80, 210)
EXPANDED = (110, 135, 205)
PATH = (70, 215, 255)
STATUS = (255, 210, 80)

BUTTONS = [
    "run", "step", "reset", "clear",
    "agent", "heuristic", "fire", "wind", "breaks", "seed", "speed",
]


def cell_rect(cell) -> pygame.Rect:
    return pygame.Rect(cell[1] * CELL, cell[0] * CELL, CELL, CELL)


def panel_top() -> int:
    return MARGIN + len(BUTTONS) * BUTTON_GAP + 12


def window_size(level) -> tuple[int, int]:
    width = level.width * CELL + PANEL
    return width, max(level.height * CELL, panel_top() + TEXT_HEIGHT)


def button_rects(map_width: int) -> dict[str, pygame.Rect]:
    return {
        name: pygame.Rect(map_width + MARGIN, MARGIN + i * BUTTON_GAP, PANEL - 2 * MARGIN, BUTTON_HEIGHT)
        for i, name in enumerate(BUTTONS)
    }


class Painter:
    def __init__(self, screen, session: Session, buttons: dict[str, pygame.Rect]) -> None:
        self.screen = screen
        self.session = session
        self.buttons = buttons
        self.left = session.level.width * CELL + MARGIN
        self.font = pygame.font.SysFont("segoeui,arial,dejavusans", 16)
        self.bold = pygame.font.SysFont("segoeui,arial,dejavusans", 18, bold=True)

    def draw(self) -> None:
        self.screen.fill(BACKGROUND)
        s = self.session.state
        for row in range(s.height):
            for col in range(s.width):
                self.draw_cell(s, (row, col))
        self.draw_plan()
        for cell in s.victims:
            self.draw_token(cell, VICTIM, "V", (0, 0, 0))
        self.draw_token(s.firefighter, SOLDIER, "L", TEXT)
        self.draw_convergence()
        self.draw_buttons()
        self.draw_notes(s)

    def draw_cell(self, s, cell) -> None:
        rect = cell_rect(cell)
        if cell in s.walls:
            color = WALL
        elif cell in s.firebreaks:
            color = BREAK
        elif cell in s.houses:
            color = HOUSE
        else:
            color = ROAD
        pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, GRID, rect, 1)
        if cell in s.fire:
            pygame.draw.circle(self.screen, FLAME, rect.center, CELL // 2 - 4)
            pygame.draw.circle(self.screen, EMBER, rect.center, CELL // 5)

    def draw_plan(self) -> None:
        """Ô vuông xanh là node thuật toán đã mở, chấm sáng là đường nó định đi."""
        plan = getattr(self.session.agent, "plan", None)
        if plan is None:
            return
        for cell in plan.expanded_cells:
            pygame.draw.rect(self.screen, EXPANDED, cell_rect(cell).inflate(-CELL + 12, -CELL + 12))
        for cell in plan.cells:
            pygame.draw.circle(self.screen, PATH, cell_rect(cell).center, 7)

    def draw_token(self, cell, color, letter, letter_color) -> None:
        rect = cell_rect(cell)
        pygame.draw.circle(self.screen, color, rect.center, CELL // 3)
        image = self.bold.render(letter, True, letter_color)
        self.screen.blit(image, image.get_rect(center=rect.center))

    def draw_buttons(self) -> None:
        session = self.session
        labels = {
            "run": "Tạm dừng (Space)" if session.running else "Chạy (Space)",
            "step": "Từng bước (→)",
            "reset": "Làm lại (R)",
            "clear": "Xóa hết lửa",
            "agent": f"Phe lính: {session.agents.name}",
            "heuristic": f"Heuristic: {session.heuristics.name}",
            "fire": f"Phe lửa: {session.fires.name}",
            "wind": f"Gió: {session.winds.name}",
            "breaks": f"Hầm chắn lửa: {session.breaks.name}",
            "seed": f"Seed: {session.seed}",
            "speed": f"Tốc độ: {session.speeds.name}",
        }
        for name, rect in self.buttons.items():
            pygame.draw.rect(self.screen, BUTTON, rect, border_radius=6)
            image = self.font.render(labels[name], True, TEXT)
            self.screen.blit(image, image.get_rect(center=rect.center))

    def draw_notes(self, s) -> None:
        session = self.session
        y = self.write(f"Lượt {s.turn}/{s.max_turns}", panel_top())
        y = self.write(f"Đã cứu {rescued(s)}/{s.total_victims}   Điểm {score(s)}", y)
        y = self.write(self.status(s), y, self.bold, STATUS)
        y = self.write("Lính nghĩ gì", y + 6, self.bold)
        y = self.write(session.agent.idea, y)
        y = self.write(self.plan_line(), y)
        y = self.write(self.breaks_line(), y)
        y = self.write("Lửa lan thế nào", y + 6, self.bold)
        y = self.write(session.fire.idea, y)
        y = self.write("Lượt vừa rồi", y + 6, self.bold)
        y = self.write(session.reason, y)
        self.write("Bấm ô trên bản đồ để đặt hoặc xóa lửa.", y + 10)

    def breaks_line(self) -> str:
        plan = self.session.break_plan
        if not plan.cells:
            return ""
        return f"Đã dỡ {len(plan.cells)} căn nhà (ô nâu xám), thiệt hại ước tính {plan.value:.0f}."

    def draw_convergence(self) -> None:
        """Đồ thị hội tụ: điểm tốt nhất tìm được giảm dần theo số lần chấm điểm."""
        history = self.session.break_plan.history
        board = self.session.state.height * CELL
        area = pygame.Rect(MARGIN, board + 12, self.left - 2 * MARGIN, 
                           self.screen.get_height() - board - 2 * MARGIN - 12)
        if not history or area.height < 50:
            return
        pygame.draw.rect(self.screen, GRID, area, 1)
        low, high = min(history), max(history)
        span = high - low or 1
        points = [
            (
                area.left + area.width * i / max(len(history) - 1, 1),
                area.bottom - area.height * (value - low) / span,
            )
            for i, value in enumerate(history)
        ]
        pygame.draw.lines(self.screen, CURVE, False, points, 2)
        label = f"Hội tụ: {high:.0f} xuống {low:.0f} sau {len(history)} lần chấm điểm"
        self.screen.blit(self.font.render(label, True, TEXT), (area.left + 8, area.top + 6))

    def plan_line(self) -> str:
        plan = getattr(self.session.agent, "plan", None)
        if plan is None or not plan.found:
            return ""
        return (
            f"Lần tìm gần nhất: mở {plan.expanded} node, sinh {plan.generated}, "
            f"chi phí đường {plan.cost:.0f}, {plan.milliseconds:.0f} ms."
        )

    def status(self, s) -> str:
        if outcome(s) == "win":
            return "THẮNG: đã cứu hết!"
        if outcome(s) != "lose":
            return ""
        if s.fire & s.victims:
            return "THUA: lửa bắt tới nạn nhân."
        if s.firefighter in s.fire:
            return "THUA: lính bị lửa bắt."
        return "THUA: hết lượt."

    def write(self, text, y, font=None, color=TEXT) -> int:
        """Viết chữ có tự xuống dòng, trả về y của dòng tiếp theo."""
        font = font or self.font
        line = ""
        for word in [*text.split(), None]:
            trial = f"{line} {word}".strip() if word else line
            if word and font.size(trial)[0] <= PANEL - 2 * MARGIN:
                line = trial
                continue
            if line:
                self.screen.blit(font.render(line, True, color), (self.left, y))
                y += font.get_linesize()
            line = word or ""
        return y
