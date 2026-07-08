"""장난감/캣타워 함정과 게임오버 연출용 캐리어."""

import math
import random

import pygame

import settings as cfg
from resources import load_image

KIND_TOY = "toy"
KIND_TOWER = "tower"


class Trap(pygame.sprite.Sprite):
    """공격 대상이 아닌 함정. 등장 직후 점멸하고 일정 시간이 지나면 사라진다."""

    def __init__(self, kind, center):
        super().__init__()
        self.kind = kind

        if kind == KIND_TOY:
            self.image = load_image(cfg.TOY_IMAGE, cfg.TRAP_TOY_SIZE)
            if self.image is None:
                self.image = self._build_toy_image()
        else:
            self.image = self._build_tower_image()

        self.rect = self.image.get_rect(center=center)
        self.base_centery = self.rect.centery
        self.age = 0.0

    @staticmethod
    def random_kind():
        return random.choice((KIND_TOY, KIND_TOWER))

    @staticmethod
    def _build_toy_image():
        """끈 달린 공 장난감 도형."""
        width, height = cfg.TRAP_TOY_SIZE
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        radius = width // 2 - 2
        pygame.draw.line(surface, cfg.TOY_STRING_COLOR,
                         (width // 2, 0), (width // 2, height // 3), 3)
        pygame.draw.circle(surface, cfg.TOY_COLOR,
                           (width // 2, height - radius - 2), radius)
        return surface

    @staticmethod
    def _build_tower_image():
        """캣타워 도형(기둥 + 발판 2단)."""
        width, height = cfg.TRAP_TOWER_SIZE
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        pole = pygame.Rect(width // 2 - 5, 8, 10, height - 8)
        pygame.draw.rect(surface, cfg.TOWER_BODY_COLOR, pole)
        pygame.draw.rect(surface, cfg.TOWER_PLATFORM_COLOR,
                         (0, 0, width, 10), border_radius=4)
        pygame.draw.rect(surface, cfg.TOWER_PLATFORM_COLOR,
                         (4, height // 2, width - 8, 10), border_radius=4)
        pygame.draw.rect(surface, cfg.TOWER_BODY_COLOR,
                         (2, height - 10, width - 4, 10), border_radius=4)
        return surface

    def update(self, dt):
        self.age += dt
        if self.age >= cfg.TRAP_LIFETIME:
            self.kill()
            return

        # 등장 직후 점멸로 함정임을 알려준다
        if self.age < cfg.TRAP_BLINK_TIME and int(self.age * 10) % 2 == 0:
            self.image.set_alpha(90)
        else:
            self.image.set_alpha(255)

        # 장난감은 살짝 흔들려서 고양이의 시선을 끈다
        if self.kind == KIND_TOY:
            offset = math.sin(self.age * 5.0) * 3
            self.rect.centery = self.base_centery + round(offset)


class Carrier(pygame.sprite.Sprite):
    """포획 연출에서 화면 밖에서 미끄러져 들어오는 이동장(캐리어)."""

    def __init__(self, center):
        super().__init__()
        self.image = self._build_image()
        self.rect = self.image.get_rect(center=center)
        self.pos = pygame.Vector2(center)

    @staticmethod
    def _build_image():
        width, height = cfg.CARRIER_SIZE
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        body = pygame.Rect(0, 10, width, height - 10)
        pygame.draw.rect(surface, cfg.CARRIER_BODY_COLOR, body, border_radius=8)
        # 손잡이
        pygame.draw.rect(surface, cfg.CARRIER_DOOR_COLOR,
                         (width // 2 - 14, 0, 28, 12), border_radius=5)
        # 창살 문
        door = pygame.Rect(8, 18, width - 16, height - 26)
        pygame.draw.rect(surface, cfg.CARRIER_DOOR_COLOR, door, width=3, border_radius=5)
        for i in range(1, 4):
            x = door.left + door.width * i // 4
            pygame.draw.line(surface, cfg.CARRIER_DOOR_COLOR,
                             (x, door.top + 3), (x, door.bottom - 3), 3)
        return surface

    def set_center(self, pos):
        self.pos = pygame.Vector2(pos)
        self.rect.center = (round(self.pos.x), round(self.pos.y))
