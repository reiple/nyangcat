"""장난감/캣타워 함정과 게임오버 연출용 캐리어.

캣타워는 발사체에 여러 번 맞으면 부서져서 길이 열린다.
"""

import math
import random

import pygame

import settings as cfg
from resources import load_image

KIND_TOY = "toy"
KIND_TOWER = "tower"


class Trap(pygame.sprite.Sprite):
    """공격 대상이 아닌 함정. 레벨 지면에 배치되어 고양이를 유혹한다."""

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
        self.hp = cfg.TOWER_HP if kind == KIND_TOWER else 0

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

    def take_hit(self):
        """캣타워 피격 처리. 부서졌으면 True를 반환한다. 장난감은 맞지 않는다."""
        if self.kind != KIND_TOWER:
            return False
        self.hp -= 1
        if self.hp <= 0:
            self.kill()
            return True
        self._draw_crack()
        return False

    def _draw_crack(self):
        """피격 흔적(금)을 그려서 부서져 가는 것이 보이게 한다."""
        width, height = self.image.get_size()
        for _ in range(2):
            x = random.randint(4, width - 4)
            y = random.randint(8, height - 8)
            pygame.draw.line(self.image, cfg.BLACK,
                             (x - 6, y + random.randint(-4, 4)),
                             (x + 6, y + random.randint(-4, 4)), 2)

    def update(self, dt):
        self.age += dt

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
