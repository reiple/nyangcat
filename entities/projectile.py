"""플레이어와 적의 투사체."""

import pygame

import settings as cfg


class Projectile(pygame.sprite.Sprite):
    """직선으로 날아가고 화면을 벗어나면 스스로 제거되는 투사체."""

    _player_shot_image = None
    _enemy_shot_image = None

    def __init__(self, pos, velocity, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(center=pos)
        self.pos = pygame.Vector2(pos)
        self.velocity = pygame.Vector2(velocity)

    @classmethod
    def player_shot(cls, pos):
        """고양이 발톱 공격. 위로 날아간다."""
        if cls._player_shot_image is None:
            width, height = cfg.PLAYER_SHOT_SIZE
            surface = pygame.Surface((width, height), pygame.SRCALPHA)
            pygame.draw.rect(surface, cfg.PLAYER_SHOT_COLOR,
                             surface.get_rect(), border_radius=width // 2)
            cls._player_shot_image = surface
        return cls(pos, (0, -cfg.PLAYER_SHOT_SPEED), cls._player_shot_image)

    @classmethod
    def enemy_shot(cls, pos):
        """인간이 던지는 그물 구슬. 아래로 날아간다."""
        if cls._enemy_shot_image is None:
            radius = cfg.ENEMY_SHOT_RADIUS
            surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(surface, cfg.ENEMY_SHOT_COLOR, (radius, radius), radius)
            cls._enemy_shot_image = surface
        return cls(pos, (0, cfg.ENEMY_SHOT_SPEED), cls._enemy_shot_image)

    def update(self, dt):
        self.pos += self.velocity * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        # 화면 밖으로 나가면 제거
        if (self.rect.bottom < 0 or self.rect.top > cfg.SCREEN_HEIGHT
                or self.rect.right < 0 or self.rect.left > cfg.SCREEN_WIDTH):
            self.kill()
