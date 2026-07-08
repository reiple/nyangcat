"""플레이어와 적의 투사체. 횡스크롤이므로 수평으로 날아간다."""

import pygame

import settings as cfg


class Projectile(pygame.sprite.Sprite):
    """직선으로 날아가는 투사체. 화면 밖 제거는 카메라를 아는 Game이 담당한다."""

    _player_shot_image = None
    _enemy_shot_image = None

    def __init__(self, pos, velocity, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(center=pos)
        self.pos = pygame.Vector2(pos)
        self.velocity = pygame.Vector2(velocity)

    @classmethod
    def player_shot(cls, pos, direction):
        """고양이 발톱 공격. 바라보는 방향(direction: +1/-1)으로 날아간다."""
        if cls._player_shot_image is None:
            width, height = cfg.PLAYER_SHOT_SIZE
            surface = pygame.Surface((width, height), pygame.SRCALPHA)
            pygame.draw.rect(surface, cfg.PLAYER_SHOT_COLOR,
                             surface.get_rect(), border_radius=height // 2)
            cls._player_shot_image = surface
        return cls(pos, (direction * cfg.PLAYER_SHOT_SPEED, 0), cls._player_shot_image)

    @classmethod
    def enemy_shot(cls, pos, direction):
        """인간이 던지는 그물 구슬. 플레이어 쪽(direction: +1/-1)으로 날아간다."""
        if cls._enemy_shot_image is None:
            radius = cfg.ENEMY_SHOT_RADIUS
            surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(surface, cfg.ENEMY_SHOT_COLOR, (radius, radius), radius)
            cls._enemy_shot_image = surface
        return cls(pos, (direction * cfg.ENEMY_SHOT_SPEED, 0), cls._enemy_shot_image)

    def update(self, dt):
        self.pos += self.velocity * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))
