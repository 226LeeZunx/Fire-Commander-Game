"""Cửa sổ pygame: nhận chuột và bàn phím rồi chuyển cho controller."""

import pygame

from ..controller.session import Session
from .painter import CELL, Painter, button_rects, window_size

KEYS = {pygame.K_SPACE: "run", pygame.K_RIGHT: "step", pygame.K_r: "reset"}
FRAMES_PER_SECOND = 30


class App:
    def __init__(self, session: Session) -> None:
        pygame.init()
        pygame.display.set_caption("Fire Commander")
        self.session = session
        self.map_width = session.level.width * CELL
        self.screen = pygame.display.set_mode(window_size(session.level))
        self.buttons = button_rects(self.map_width)
        self.painter = Painter(self.screen, session, self.buttons)
        self.alive = True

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
            "breaks": session.next_breaks,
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

    def handle(self, event) -> None:
        if event.type == pygame.QUIT:
            self.alive = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.click(event.pos)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.alive = False
            elif event.key in KEYS:
                self.press(KEYS[event.key])

    def draw(self) -> None:
        self.painter.draw()

    def run(self) -> None:
        clock = pygame.time.Clock()
        waited = 0.0
        while self.alive:
            for event in pygame.event.get():
                self.handle(event)
            waited += clock.tick(FRAMES_PER_SECOND)
            gap = 1000 / self.session.speed
            if waited >= gap:
                waited = min(waited - gap, gap)
                self.session.tick()
            self.draw()
            pygame.display.flip()
        pygame.quit()
