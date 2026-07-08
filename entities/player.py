"""플레이어(주인공 고양이) 스프라이트. 횡스크롤: 좌우 이동 + 점프 + 중력."""

import pygame
from pygame.locals import K_LEFT, K_RIGHT, K_UP, K_a, K_d, K_w

import settings as cfg
from entities.projectile import Projectile
from resources import load_image


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        # 이동 애니메이션 프레임 불러오기(없으면 기본 도형 사용)
        self.frames_right = [image for name in cfg.PLAYER_WALK_IMAGES
                             if (image := load_image(name, cfg.PLAYER_SIZE,
                                                     remove_bg=True)) is not None]
        if not self.frames_right:
            self.frames_right = [self._build_fallback_image()]
        self.frames_left = [pygame.transform.flip(frame, True, False)
                            for frame in self.frames_right]
        self.frame_index = 0
        self.anim_timer = 0.0
        self.moving = False
        self.facing = 1  # +1: 오른쪽, -1: 왼쪽
        self.image = self.frames_right[0]

        start_y = cfg.GROUND_Y - cfg.PLAYER_SIZE[1] // 2
        self.rect = self.image.get_rect(center=(cfg.PLAYER_START_X, start_y))
        self.pos = pygame.Vector2(self.rect.center)

        self.vel_y = 0.0
        self.on_ground = True
        self.health = cfg.PLAYER_MAX_HEALTH
        self.fire_cooldown = 0.0
        self.invincible_timer = 0.0

    @property
    def frames(self):
        return self.frames_right if self.facing > 0 else self.frames_left

    @property
    def touch_image(self):
        """함정을 만지는 연출에서 사용하는 포즈(마지막 프레임)."""
        return self.frames[-1]

    @staticmethod
    def _build_fallback_image():
        """이미지 리소스가 없을 때 사용하는 기본 고양이 도형(삼색+흰색 반반)."""
        width, height = cfg.PLAYER_SIZE
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        top = height // 4
        pygame.draw.rect(surface, cfg.PLAYER_FALLBACK_BODY,
                         (0, top, width // 2, height - top), border_radius=8)
        pygame.draw.rect(surface, cfg.PLAYER_FALLBACK_PATCH,
                         (width // 2, top, width // 2, height - top), border_radius=8)
        pygame.draw.polygon(surface, cfg.PLAYER_FALLBACK_BODY,
                            [(4, top), (width // 4, 0), (width // 2 - 2, top)])
        pygame.draw.polygon(surface, cfg.PLAYER_FALLBACK_PATCH,
                            [(width // 2 + 2, top), (width * 3 // 4, 0), (width - 4, top)])
        return surface

    def move(self, dt, pressed):
        """좌우 이동(방향키/AD)과 점프(위/W). 중력을 적용하고 지면에 착지한다."""
        direction_x = 0
        if pressed[K_LEFT] or pressed[K_a]:
            direction_x -= 1
        if pressed[K_RIGHT] or pressed[K_d]:
            direction_x += 1

        self.moving = direction_x != 0
        if self.moving:
            self.facing = direction_x
            self.pos.x += direction_x * cfg.PLAYER_SPEED * dt

        # 점프는 지면에 있을 때만
        if (pressed[K_UP] or pressed[K_w]) and self.on_ground:
            self.vel_y = -cfg.JUMP_VELOCITY
            self.on_ground = False

        # 중력과 착지
        self.vel_y += cfg.GRAVITY * dt
        self.pos.y += self.vel_y * dt
        ground_center_y = cfg.GROUND_Y - self.rect.height / 2
        if self.pos.y >= ground_center_y:
            self.pos.y = ground_center_y
            self.vel_y = 0.0
            self.on_ground = True

        self._clamp_to_level()

    def set_position(self, pos):
        """함정 연출 등에서 위치를 강제로 지정할 때 사용한다."""
        self.pos = pygame.Vector2(pos)
        self.vel_y = 0.0
        self.rect.center = (round(self.pos.x), round(self.pos.y))

    def _clamp_to_level(self):
        half_w = self.rect.width / 2
        self.pos.x = max(half_w, min(cfg.LEVEL_LENGTH - half_w, self.pos.x))
        self.rect.center = (round(self.pos.x), round(self.pos.y))

    def update_timers(self, dt):
        self.fire_cooldown = max(0.0, self.fire_cooldown - dt)
        self.invincible_timer = max(0.0, self.invincible_timer - dt)

        # 이동 중에는 프레임을 번갈아 걷기 애니메이션을 재생한다
        if self.moving and len(self.frames) > 1:
            self.anim_timer += dt
            if self.anim_timer >= cfg.PLAYER_WALK_FRAME_TIME:
                self.anim_timer = 0.0
                self.frame_index = (self.frame_index + 1) % len(self.frames)
        else:
            self.anim_timer = 0.0
            self.frame_index = 0
        self.image = self.frames[self.frame_index]

        # 무적 시간 동안 반투명 점멸
        if self.invincible_timer > 0 and int(self.invincible_timer * 10) % 2 == 0:
            self.image.set_alpha(110)
        else:
            self.image.set_alpha(255)

    def can_fire(self):
        return self.fire_cooldown <= 0.0

    def fire(self):
        """바라보는 방향으로 발톱 투사체를 발사한다."""
        self.fire_cooldown = cfg.PLAYER_FIRE_COOLDOWN
        if self.facing > 0:
            muzzle = (self.rect.right, self.rect.centery)
        else:
            muzzle = (self.rect.left, self.rect.centery)
        return Projectile.player_shot(muzzle, self.facing)

    def hit(self):
        """피격 처리. 실제로 데미지를 입었으면 True를 반환한다."""
        if self.invincible_timer > 0:
            return False
        self.health -= 1
        self.invincible_timer = cfg.PLAYER_INVINCIBLE_TIME
        return True
