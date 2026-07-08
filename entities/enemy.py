"""고양이를 잡으러 온 인간 적. 화면 위에서 등장해 아래로 내려온다."""

import random

import pygame

import settings as cfg


class Enemy(pygame.sprite.Sprite):
    _shared_image = None

    def __init__(self, x, speed):
        super().__init__()

        if Enemy._shared_image is None:
            Enemy._shared_image = self._build_image()
        self.image = Enemy._shared_image

        self.rect = self.image.get_rect(midbottom=(x, 0))
        self.pos = pygame.Vector2(self.rect.center)
        self.speed = speed
        self.fire_timer = random.uniform(cfg.ENEMY_FIRE_INTERVAL_MIN,
                                         cfg.ENEMY_FIRE_INTERVAL_MAX)
        self.fire_ready = False

    @staticmethod
    def _build_image():
        """인간 포획꾼 도형. 함정과 형태가 확실히 구분되도록 사람 모양으로 그린다."""
        width, height = cfg.ENEMY_SIZE
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        head_radius = width // 4
        # 머리
        pygame.draw.circle(surface, cfg.ENEMY_SKIN_COLOR,
                           (width // 2, head_radius), head_radius)
        # 몸통
        body = pygame.Rect(width // 6, head_radius * 2,
                           width * 2 // 3, height - head_radius * 2)
        pygame.draw.rect(surface, cfg.ENEMY_BODY_COLOR, body, border_radius=6)
        # 팔(그물을 든 모습)
        pygame.draw.line(surface, cfg.ENEMY_BODY_COLOR,
                         (width // 6, head_radius * 2 + 6), (0, height // 2), 4)
        pygame.draw.line(surface, cfg.ENEMY_BODY_COLOR,
                         (width * 5 // 6, head_radius * 2 + 6), (width, height // 2), 4)
        return surface

    def update(self, dt):
        self.pos.y += self.speed * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        # 화면 아래로 벗어나면 제거
        if self.rect.top > cfg.SCREEN_HEIGHT:
            self.kill()
            return

        # 화면 안에 들어온 뒤부터 주기적으로 발사 준비
        self.fire_timer -= dt
        if self.fire_timer <= 0 and self.rect.bottom > 0:
            self.fire_ready = True
            self.fire_timer = random.uniform(cfg.ENEMY_FIRE_INTERVAL_MIN,
                                             cfg.ENEMY_FIRE_INTERVAL_MAX)
