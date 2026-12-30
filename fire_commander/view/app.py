"""Cửa sổ pygame: bên trái là bản đồ, bên phải là nút bấm và lời giải thích."""

import pygame

from ..controller.rules import outcome, rescued, score
from ..controller.session import Session

CELL = 42
PANEL = 420
TEXT = (235, 235, 235)
BUTTONS = [
    "run", "step", "reset", "clear",
    "agent", "heuristic", "fire", "wind", "seed", "speed",
]
BUTTON_GAP = 34
TEXT_HEIGHT = 370
EXPANDED = (110, 135, 205)
PATH = (70, 215, 255)


def _rect(cell) -> pygame.Rect:
    return pygame.Rect(cell[1] * CELL, cell[0] * CELL, CELL, CELL)


class App:
    def __init__(self, session: Session) -> None:
        pygame.init()
        pygame.display.set_caption("Fire Commander")
        self.session = session
        self.map_width = session.level.width * CELL
        self.panel_top = 15 + len(BUTTONS) * BUTTON_GAP + 12
        height = max(session.level.height * CELL, self.panel_top + TEXT_HEIGHT)
        self.screen = pygame.display.set_mode((self.map_width + PANEL, height))
        self.font = pygame.font.SysFont("segoeui,arial,dejavusans", 16)
        self.bold = pygame.font.SysFont("segoeui,arial,dejavusans", 18, bold=True)
        self.alive = True
        x = self.map_width + 15
        self.buttons = {
            name: pygame.Rect(x, 15 + i * BUTTON_GAP, PANEL - 30, 28)
            for i, name in enumerate(BUTTONS)
        }

    def press(self, name: str) -> None:
        session = self.session
        actions = {
            "run": session.toggle_run,
            "step": session.step_once,
            "reset": session.reset,
            "clear": session.clear_fire,
            "agent": session.next_agent,
            "heuristic": session.next_heuristic,
            "fire": session.next_fire,
            "wind": session.next_wind,
            "seed": session.next_seed,
            "speed": session.next_speed,
        }
        actions[name]()

    def click(self, pos: tuple[int, int]) -> None:
        for name, rect in self.buttons.items():
            if rect.collidepoint(pos):
                self.press(name)
                return
        if pos[0] < self.map_width:
            self.session.toggle_fire((pos[1] // CELL, pos[0] // CELL))

    def run(self) -> None:
        clock = pygame.time.Clock()
        keys = {pygame.K_SPACE: "run", pygame.K_RIGHT: "step", pygame.K_r: "reset"}
        waited = 0
        while self.alive:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.alive = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.click(event.pos)
                elif event.type == pygame.KEYDOWN and event.key in keys:
                    self.press(keys[event.key])
            waited += clock.tick(30)
            if waited >= 1000 / self.session.speed:
                waited = 0
                self.session.tick()
            self.draw()
            pygame.display.flip()
        pygame.quit()

    def draw(self) -> None:
        self.screen.fill((30, 30, 36))
        s = self.session.state
        for r in range(s.height):
            for c in range(s.width):
                self._draw_cell(s, (r, c))
        self._draw_plan()
        for cell in s.victims:
            self._token(cell, (250, 220, 40), "V", (0, 0, 0))
        self._token(s.firefighter, (30, 80, 210), "L", TEXT)
        self._draw_panel(s)

    def _draw_cell(self, s, cell) -> None:
        rect = _rect(cell)
        color = (185, 185, 180)
        if cell in s.walls:
            color = (65, 65, 75)
        elif cell in s.houses:
            color = (185, 140, 90)
        pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, (50, 50, 55), rect, 1)
        if cell in s.fire:
            pygame.draw.circle(self.screen, (230, 75, 20), rect.center, CELL // 2 - 4)
            pygame.draw.circle(self.screen, (255, 195, 30), rect.center, CELL // 5)

    def _draw_plan(self) -> None:
        """Vẽ các ô thuật toán đã mở và đường nó định đi."""
        plan = getattr(self.session.agent, "plan", None)
        if plan is None:
            return
        for cell in plan.expanded_cells:
            pygame.draw.rect(self.screen, EXPANDED, _rect(cell).inflate(-CELL + 12, -CELL + 12))
        for cell in plan.cells:
            pygame.draw.circle(self.screen, PATH, _rect(cell).center, 7)

    def _token(self, cell, color, letter, letter_color) -> None:
        rect = _rect(cell)
        pygame.draw.circle(self.screen, color, rect.center, CELL // 3)
        image = self.bold.render(letter, True, letter_color)
        self.screen.blit(image, image.get_rect(center=rect.center))

    def _draw_panel(self, s) -> None:
        session = self.session
        labels = {
            "run": "Tạm dừng (Space)" if session.running else "Chạy (Space)",
            "step": "Từng bước (→)",
            "reset": "Làm lại (R)",
            "clear": "Xóa hết lửa",
            "agent": f"Phe lính: {session.agent.name}",
            "heuristic": f"Heuristic: {session.heuristic_name}",
            "fire": f"Phe lửa: {session.fire.name}",
            "wind": f"Gió: {session.wind_name}",
            "seed": f"Seed: {session.seed}",
            "speed": f"Tốc độ: {session.speed} lượt/giây",
        }
        for name, rect in self.buttons.items():
            pygame.draw.rect(self.screen, (65, 75, 100), rect, border_radius=6)
            image = self.font.render(labels[name], True, TEXT)
            self.screen.blit(image, image.get_rect(center=rect.center))

        y = self._write(f"Lượt {s.turn}/{s.max_turns}", self.panel_top)
        y = self._write(f"Đã cứu {rescued(s)}/{s.total_victims}   Điểm {score(s)}", y)
        y = self._write(self._status(s), y, self.bold, (255, 210, 80))
        y = self._write("Lính nghĩ gì", y + 6, self.bold)
        y = self._write(session.agent.idea, y)
        y = self._write(self._plan_line(), y)
        y = self._write("Lửa lan thế nào", y + 6, self.bold)
        y = self._write(session.fire.idea, y)
        y = self._write("Lượt vừa rồi", y + 6, self.bold)
        y = self._write(session.reason, y)
        self._write("Bấm vào ô trên bản đồ để đặt/xóa lửa (trước lượt đầu).", y + 10)

    def _plan_line(self) -> str:
        plan = getattr(self.session.agent, "plan", None)
        if plan is None or not plan.found:
            return ""
        return (
            f"Lần tìm gần nhất: mở {plan.expanded} node, sinh {plan.generated}, "
            f"chi phí đường {plan.cost:.0f}, {plan.milliseconds:.0f} ms."
        )

    def _status(self, s) -> str:
        if outcome(s) == "win":
            return "THẮNG: đã cứu hết!"
        if outcome(s) != "lose":
            return ""
        if s.fire & s.victims:
            return "THUA: lửa bắt tới nạn nhân."
        if s.firefighter in s.fire:
            return "THUA: lính bị lửa bắt."
        return "THUA: hết lượt."

    def _write(self, text, y, font=None, color=TEXT) -> int:
        """Viết chữ có xuống dòng, trả về y tiếp theo."""
        font = font or self.font
        line = ""
        for word in [*text.split(), None]:
            trial = f"{line} {word}".strip() if word else line
            if word and font.size(trial)[0] <= PANEL - 30:
                line = trial
                continue
            if line:
                self.screen.blit(font.render(line, True, color), (self.map_width + 15, y))
                y += font.get_linesize()
            line = word or ""
        return y
