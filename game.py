"""게임 루프와 상태 관리(횡스크롤)."""

import math
import random
from enum import Enum, auto

import pygame
from pygame.locals import (K_ESCAPE, K_RETURN, K_SPACE, K_q, K_r, K_t, KEYDOWN,
                           QUIT)

import settings as cfg
from entities.enemy import Enemy
from entities.goal import Goal
from entities.player import Player
from entities.projectile import Projectile
from entities.trap import KIND_TOWER, Carrier, Trap
from resources import load_image
from sounds import load_sounds


class GameState(Enum):
    TITLE = auto()
    PLAYING = auto()
    PAUSED = auto()
    TRAP_APPROACH = auto()      # 고양이가 함정에 관심을 보이며 다가감
    TRAP_INTERACTION = auto()   # 고양이가 장난감/캣타워를 만짐
    CARRIER_APPEAR = auto()     # 캐리어가 화면에 등장
    CAPTURED = auto()           # 고양이가 캐리어 안에 갇힘
    GAME_OVER = auto()
    CLEAR = auto()


TRAP_SEQUENCE_STATES = frozenset({
    GameState.TRAP_APPROACH,
    GameState.TRAP_INTERACTION,
    GameState.CARRIER_APPEAR,
    GameState.CAPTURED,
})


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()

        # 폰트와 고정 UI 리소스는 시작 시 한 번만 생성
        self.font_large = pygame.font.Font(None, cfg.FONT_SIZE_LARGE)
        self.font_medium = pygame.font.Font(None, cfg.FONT_SIZE_MEDIUM)
        self.font_small = pygame.font.Font(None, cfg.FONT_SIZE_SMALL)
        self.exclamation_mark = self.font_medium.render("!", True, cfg.MARKER_COLOR)
        self.overlay = pygame.Surface((cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT),
                                      pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 160))

        self.background = load_image("background.png",
                                     (cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT))
        self.title_cat = load_image(cfg.TITLE_CAT_IMAGE, cfg.TITLE_CAT_SIZE)
        self._init_audio()
        self.sounds = load_sounds()

        self.state = GameState.TITLE
        self.reset()

    def _init_audio(self):
        """오디오 장치가 없는 환경(WSL 등)에서도 게임이 실행되도록 실패를 허용한다."""
        self.bgm = None
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
            path = cfg.RES_DIR / cfg.BGM_FILE
            if path.exists():
                self.bgm = pygame.mixer.Sound(str(path))
                self.bgm.set_volume(cfg.BGM_VOLUME)
                self.bgm.play(loops=-1)
        except pygame.error as error:
            print(f"오디오 초기화 실패, 무음으로 진행합니다: {error}")

    def _play_sound(self, name):
        sound = self.sounds.get(name)
        if sound is not None:
            sound.play()

    # ── 상태 초기화 ──────────────────────────────────

    def reset(self):
        """점수, 적, 투사체, 레벨, 타이머, 연출 상태를 완전히 초기화한다."""
        self.player = Player()
        self.enemies = pygame.sprite.Group()
        self.player_shots = pygame.sprite.Group()
        self.enemy_shots = pygame.sprite.Group()
        self.traps = pygame.sprite.Group()
        self.goal = Goal(cfg.LEVEL_LENGTH - cfg.GOAL_SIZE[0])
        self._generate_traps()

        self.camera_x = 0.0
        self.score = 0
        self.elapsed = 0.0
        self.enemy_spawn_timer = cfg.ENEMY_SPAWN_INTERVAL

        # 함정 연출 상태
        self.trap_timer = 0.0
        self.active_trap = None
        self.carrier = None
        self.approach_start = None
        self.approach_target = None
        self.carrier_start = None
        self.carrier_target = None
        self.capture_start = None
        self.captured_by_trap = False

    def _generate_traps(self):
        """레벨 지면 곳곳에 함정을 배치한다."""
        x = cfg.TRAP_X_START
        while x < cfg.LEVEL_LENGTH - cfg.TRAP_X_END_MARGIN:
            kind = Trap.random_kind()
            size = cfg.TRAP_TOY_SIZE if kind == "toy" else cfg.TRAP_TOWER_SIZE
            self.traps.add(Trap(kind, (x, cfg.GROUND_Y - size[1] // 2)))
            x += random.randint(cfg.TRAP_GAP_MIN, cfg.TRAP_GAP_MAX)

    def start_game(self):
        self.reset()
        self.state = GameState.PLAYING

    # ── 메인 루프 ────────────────────────────────────

    def run(self):
        while True:
            dt = min(self.clock.tick(cfg.FPS) / 1000.0, cfg.MAX_DELTA_TIME)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.draw()
            pygame.display.update()

    def quit(self):
        pygame.quit()
        raise SystemExit

    # ── 입력 처리 ────────────────────────────────────

    def handle_event(self, event):
        if event.type == QUIT:
            self.quit()
        if event.type != KEYDOWN:
            return

        if self.state == GameState.TITLE:
            if event.key in (K_RETURN, K_SPACE):
                self.start_game()
            elif event.key == K_ESCAPE:
                self.quit()
        elif self.state == GameState.PLAYING:
            if event.key == K_ESCAPE:
                self.state = GameState.PAUSED
                if pygame.mixer.get_init() is not None:
                    pygame.mixer.pause()
        elif self.state == GameState.PAUSED:
            if event.key == K_ESCAPE:
                self.state = GameState.PLAYING
                if pygame.mixer.get_init() is not None:
                    pygame.mixer.unpause()
            elif event.key == K_t:
                self.state = GameState.TITLE
                if pygame.mixer.get_init() is not None:
                    pygame.mixer.unpause()
            elif event.key == K_q:
                self.quit()
        elif self.state in (GameState.GAME_OVER, GameState.CLEAR):
            if event.key == K_r:
                self.start_game()
            elif event.key == K_t:
                self.state = GameState.TITLE
        # 함정 연출 중에는 모든 입력을 무시한다

    # ── 갱신 ────────────────────────────────────────

    def update(self, dt, pressed=None):
        if self.state == GameState.PLAYING:
            if pressed is None:
                pressed = pygame.key.get_pressed()
            self._update_playing(dt, pressed)
        elif self.state in TRAP_SEQUENCE_STATES:
            self._update_trap_sequence(dt)

    def _difficulty_level(self):
        return int(self.elapsed // cfg.DIFFICULTY_INTERVAL)

    def _enemy_speed(self):
        speed = cfg.ENEMY_BASE_SPEED * (1 + self._difficulty_level() * cfg.ENEMY_SPEED_GROWTH)
        return min(speed, cfg.ENEMY_MAX_SPEED)

    def _enemy_spawn_interval(self):
        interval = cfg.ENEMY_SPAWN_INTERVAL * (cfg.SPAWN_INTERVAL_DECAY ** self._difficulty_level())
        return max(interval, cfg.ENEMY_SPAWN_INTERVAL_MIN)

    def _update_playing(self, dt, pressed):
        self.elapsed += dt

        # 플레이어(이동/점프 입력을 먼저 반영한 뒤 애니메이션/타이머 갱신)
        self.player.move(dt, pressed)
        self.player.update_timers(dt)
        if pressed[K_SPACE] and self.player.can_fire():
            self.player_shots.add(self.player.fire())
            self._play_sound("shoot")

        # 카메라는 플레이어를 따라간다
        self.camera_x = max(0.0, min(self.player.pos.x - cfg.CAMERA_FOLLOW_X,
                                     cfg.LEVEL_LENGTH - cfg.SCREEN_WIDTH))

        # 적 생성: 카메라 오른쪽 바깥에서 걸어온다
        self.enemy_spawn_timer -= dt
        if self.enemy_spawn_timer <= 0:
            self.enemy_spawn_timer = self._enemy_spawn_interval()
            spawn_x = self.camera_x + cfg.SCREEN_WIDTH + cfg.ENEMY_SIZE[0]
            if spawn_x < cfg.LEVEL_LENGTH:
                self.enemies.add(Enemy(spawn_x, self._enemy_speed()))

        # 이동
        self.enemies.update(dt)
        for enemy in self.enemies:
            if enemy.fire_ready:
                enemy.fire_ready = False
                direction = 1 if self.player.pos.x > enemy.pos.x else -1
                muzzle = (enemy.rect.centerx + direction * enemy.rect.width // 2,
                          enemy.rect.centery)
                self.enemy_shots.add(Projectile.enemy_shot(muzzle, direction))
        self.player_shots.update(dt)
        self.enemy_shots.update(dt)
        self.traps.update(dt)
        self._cull_offscreen()

        # 충돌: 플레이어 투사체 ↔ 적
        killed = pygame.sprite.groupcollide(self.enemies, self.player_shots, True, True)
        if killed:
            self.score += len(killed) * cfg.KILL_SCORE
            self._play_sound("enemy_down")

        # 충돌: 플레이어 투사체 ↔ 캣타워 (여러 번 맞으면 부서져 길이 열린다)
        tower_hits = pygame.sprite.groupcollide(self.traps, self.player_shots,
                                                False, False)
        for trap, shots in tower_hits.items():
            if trap.kind != KIND_TOWER:
                continue  # 장난감은 발사체가 그냥 통과한다
            for shot in shots:
                shot.kill()
                if trap.take_hit():
                    self._play_sound("enemy_down")
                    break

        # 목표(친구 철장) 도달 → 구출 성공
        if self.player.rect.colliderect(self.goal.rect):
            self.state = GameState.CLEAR
            return

        # 충돌: 적 투사체/적 몸통 ↔ 플레이어
        shot_hits = pygame.sprite.spritecollide(self.player, self.enemy_shots, True)
        body_hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
        if shot_hits or body_hits:
            if self.player.hit():
                self._play_sound("hit")
                for enemy in body_hits:
                    enemy.kill()
                if self.player.health <= 0:
                    self.captured_by_trap = False
                    self.state = GameState.GAME_OVER
                    return

        # 충돌: 플레이어 ↔ 함정 → 포획 연출 시작
        trap_hits = pygame.sprite.spritecollide(self.player, self.traps, False)
        if trap_hits:
            self._start_trap_sequence(trap_hits[0])

    def _cull_offscreen(self):
        """카메라 시야에서 충분히 벗어난 객체를 제거한다."""
        view_left = self.camera_x - cfg.CULL_MARGIN
        view_right = self.camera_x + cfg.SCREEN_WIDTH + cfg.CULL_MARGIN
        for enemy in self.enemies:
            if enemy.rect.right < view_left:
                enemy.kill()
        for shot in list(self.player_shots) + list(self.enemy_shots):
            if shot.rect.right < view_left or shot.rect.left > view_right:
                shot.kill()

    # ── 함정 연출 ────────────────────────────────────

    def _start_trap_sequence(self, trap):
        """포획 연출 시작. 이후 입력과 일반 충돌 처리는 모두 중지된다."""
        self.state = GameState.TRAP_APPROACH
        self.active_trap = trap
        self.trap_timer = 0.0
        self.approach_start = pygame.Vector2(self.player.pos)
        self._play_sound("trap")

        # 함정 옆(가까운 쪽) 지면으로 다가간다
        if self.player.pos.x <= trap.rect.centerx:
            target_x = trap.rect.left - self.player.rect.width / 2 + 8
        else:
            target_x = trap.rect.right + self.player.rect.width / 2 - 8
        target_x = max(self.player.rect.width / 2,
                       min(cfg.LEVEL_LENGTH - self.player.rect.width / 2, target_x))
        target_y = cfg.GROUND_Y - self.player.rect.height / 2
        self.approach_target = pygame.Vector2(target_x, target_y)

    def _update_trap_sequence(self, dt):
        self.trap_timer += dt

        if self.state == GameState.TRAP_APPROACH:
            progress = min(self.trap_timer / cfg.TRAP_APPROACH_DURATION, 1.0)
            self.player.set_position(
                self.approach_start.lerp(self.approach_target, progress))
            if progress >= 1.0:
                self.state = GameState.TRAP_INTERACTION
                self.trap_timer = 0.0

        elif self.state == GameState.TRAP_INTERACTION:
            if self.trap_timer >= cfg.TRAP_INTERACTION_DURATION:
                self.state = GameState.CARRIER_APPEAR
                self.trap_timer = 0.0
                self._spawn_carrier()

        elif self.state == GameState.CARRIER_APPEAR:
            progress = min(self.trap_timer / cfg.CARRIER_APPEAR_DURATION, 1.0)
            self.carrier.set_center(
                self.carrier_start.lerp(self.carrier_target, progress))
            if progress >= 1.0:
                self.state = GameState.CAPTURED
                self.trap_timer = 0.0
                self.capture_start = pygame.Vector2(self.player.pos)

        elif self.state == GameState.CAPTURED:
            progress = min(self.trap_timer / cfg.CAPTURED_DURATION, 1.0)
            self.player.set_position(
                self.capture_start.lerp(pygame.Vector2(self.carrier.rect.center),
                                        progress))
            if progress >= 1.0:
                self.captured_by_trap = True
                self.state = GameState.GAME_OVER

    def _spawn_carrier(self):
        """플레이어 옆에 멈추도록 화면(카메라 시야) 밖에서 캐리어를 등장시킨다."""
        carrier_y = cfg.GROUND_Y - cfg.CARRIER_SIZE[1] / 2
        player_screen_x = self.player.pos.x - self.camera_x
        if player_screen_x < cfg.SCREEN_WIDTH / 2:
            side = 1   # 오른쪽에서 등장
            start_x = self.camera_x + cfg.SCREEN_WIDTH + cfg.CARRIER_SIZE[0]
        else:
            side = -1  # 왼쪽에서 등장
            start_x = self.camera_x - cfg.CARRIER_SIZE[0]

        target_x = self.player.pos.x + side * cfg.CARRIER_OFFSET_X
        self.carrier_start = pygame.Vector2(start_x, carrier_y)
        self.carrier_target = pygame.Vector2(target_x, carrier_y)
        self.carrier = Carrier(self.carrier_start)
        self._play_sound("capture")

    # ── 렌더링 ───────────────────────────────────────

    def _blit_world(self, image, rect, y_offset=0):
        """월드 좌표의 객체를 카메라 기준 화면 좌표로 그린다."""
        self.screen.blit(image, (rect.x - round(self.camera_x), rect.y + y_offset))

    def draw(self):
        self._draw_background()

        if self.state == GameState.TITLE:
            self._draw_title()
            return

        self._draw_world()
        self._draw_hud()

        if self.state == GameState.PAUSED:
            self._draw_paused()
        elif self.state == GameState.GAME_OVER:
            self._draw_game_over()
        elif self.state == GameState.CLEAR:
            self._draw_clear()

    def _draw_background(self):
        """배경은 카메라보다 느리게 움직여 원경 효과를 낸다."""
        if self.background is not None:
            offset = -round(self.camera_x * cfg.BG_PARALLAX) % cfg.SCREEN_WIDTH
            self.screen.blit(self.background, (offset - cfg.SCREEN_WIDTH, 0))
            self.screen.blit(self.background, (offset, 0))
        else:
            self.screen.fill(cfg.SKY_BLUE)

        # 지면
        pygame.draw.rect(self.screen, cfg.GRASS_COLOR,
                         (0, cfg.GROUND_Y, cfg.SCREEN_WIDTH, 12))
        pygame.draw.rect(self.screen, cfg.DIRT_COLOR,
                         (0, cfg.GROUND_Y + 12, cfg.SCREEN_WIDTH,
                          cfg.SCREEN_HEIGHT - cfg.GROUND_Y - 12))

    def _draw_world(self):
        for trap in self.traps:
            self._blit_world(trap.image, trap.rect)
        self._blit_world(self.goal.image, self.goal.rect)
        for enemy in self.enemies:
            self._blit_world(enemy.image, enemy.rect)
        for shot in self.player_shots:
            self._blit_world(shot.image, shot.rect)
        for shot in self.enemy_shots:
            self._blit_world(shot.image, shot.rect)

        # 함정 연출 중에는 고양이가 만지는 포즈로 설레며 들썩이는 모습을 보여준다
        if self.state == GameState.TRAP_INTERACTION:
            bob = round(math.sin(self.trap_timer * 8.0) * 3)
            self._blit_world(self.player.touch_image, self.player.rect, bob)
        else:
            self._blit_world(self.player.image, self.player.rect)

        if self.carrier is not None:
            self._blit_world(self.carrier.image, self.carrier.rect)

        self._draw_trap_marker()

    def _draw_trap_marker(self):
        """연출 단계가 화면에서 구분되도록 고양이 머리 위에 표시를 그린다."""
        marker_pos = (self.player.rect.centerx - round(self.camera_x),
                      self.player.rect.top - 18)
        if self.state == GameState.TRAP_APPROACH:
            rect = self.exclamation_mark.get_rect(center=marker_pos)
            self.screen.blit(self.exclamation_mark, rect)
        elif self.state == GameState.TRAP_INTERACTION:
            bob = round(math.sin(self.trap_timer * 8.0) * 2)
            draw_heart(self.screen,
                       (marker_pos[0], marker_pos[1] + bob),
                       cfg.HEART_SIZE, cfg.HEART_COLOR)

    def _draw_hud(self):
        score_text = self.font_small.render(f"SCORE {self.score}", True, cfg.WHITE)
        self.screen.blit(score_text, (cfg.HUD_MARGIN, cfg.HUD_MARGIN))

        for i in range(cfg.PLAYER_MAX_HEALTH):
            color = cfg.HEART_COLOR if i < self.player.health else cfg.HEART_EMPTY_COLOR
            x = cfg.SCREEN_WIDTH - cfg.HUD_MARGIN - cfg.HEART_SIZE // 2 \
                - i * (cfg.HEART_SIZE + 6)
            draw_heart(self.screen, (x, cfg.HUD_MARGIN + cfg.HEART_SIZE // 2),
                       cfg.HEART_SIZE, color)

        # 진행도 바: 친구들까지 얼마나 왔는지 표시
        bar = pygame.Rect(0, 0, cfg.PROGRESS_BAR_WIDTH, cfg.PROGRESS_BAR_HEIGHT)
        bar.midtop = (cfg.SCREEN_WIDTH // 2, cfg.HUD_MARGIN)
        pygame.draw.rect(self.screen, cfg.PROGRESS_BG_COLOR, bar, border_radius=4)
        progress = min(self.player.pos.x / self.goal.rect.centerx, 1.0)
        filled = bar.copy()
        filled.width = max(round(bar.width * progress), cfg.PROGRESS_BAR_HEIGHT)
        pygame.draw.rect(self.screen, cfg.PROGRESS_BAR_COLOR, filled, border_radius=4)

    def _draw_text_center(self, text, font, y, color=None):
        surface = font.render(text, True, color or cfg.WHITE)
        rect = surface.get_rect(center=(cfg.SCREEN_WIDTH // 2, y))
        self.screen.blit(surface, rect)

    def _draw_title(self):
        self.screen.blit(self.overlay, (0, 0))
        if self.title_cat is not None:
            rect = self.title_cat.get_rect(midright=(cfg.SCREEN_WIDTH - 30, 190))
            self.screen.blit(self.title_cat, rect)
        self._draw_text_center("NYANGCAT", self.font_large, 110)
        self._draw_text_center("Run right and rescue your caged friends!",
                               self.font_small, 160)
        self._draw_text_center("Move: Arrow / AD    Jump: Up / W    Shoot: SPACE",
                               self.font_small, 230)
        self._draw_text_center("Beware of toys and cat towers - they are traps!",
                               self.font_small, 258, cfg.MARKER_COLOR)
        self._draw_text_center("PRESS ENTER TO START", self.font_medium, 320)

    def _draw_paused(self):
        self.screen.blit(self.overlay, (0, 0))
        self._draw_text_center("PAUSED", self.font_large, 150)
        self._draw_text_center("ESC: Resume    T: Title    Q: Quit",
                               self.font_small, 230)

    def _draw_game_over(self):
        self.screen.blit(self.overlay, (0, 0))
        self._draw_text_center("GAME OVER", self.font_large, 130)
        if self.captured_by_trap:
            self._draw_text_center("Nyangcat was captured by the humans...",
                                   self.font_small, 180)
        self._draw_text_center(f"SCORE {self.score}", self.font_medium, 225)
        self._draw_text_center("R: Restart    T: Title", self.font_small, 285)

    def _draw_clear(self):
        self.screen.blit(self.overlay, (0, 0))
        self._draw_text_center("FRIENDS RESCUED!", self.font_large, 130)
        self._draw_text_center("Nyangcat reached the cage and freed its friends!",
                               self.font_small, 180)
        self._draw_text_center(f"SCORE {self.score}", self.font_medium, 225)
        self._draw_text_center("R: Restart    T: Title", self.font_small, 285)


def draw_heart(surface, center, size, color):
    """작은 하트 도형을 그린다(체력 표시와 함정 연출에 사용)."""
    x, y = center
    radius = size // 4
    top_y = y - radius // 2
    pygame.draw.circle(surface, color, (x - radius, top_y), radius)
    pygame.draw.circle(surface, color, (x + radius, top_y), radius)
    pygame.draw.polygon(surface, color,
                        [(x - radius * 2, top_y + radius // 2),
                         (x + radius * 2, top_y + radius // 2),
                         (x, y + size // 2)])
