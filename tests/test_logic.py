"""화면 없이 실행 가능한 게임 로직 테스트.

실행: uv run python tests/test_logic.py
pygame의 dummy 드라이버를 사용하므로 디스플레이/오디오 장치가 없어도 동작한다.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame
from pygame.locals import K_DOWN, K_LEFT, K_RIGHT, K_SPACE, K_UP

import settings as cfg


class Keys:
    """pygame.key.get_pressed()를 대신하는 테스트용 키 입력."""

    def __init__(self, *keys):
        self._keys = set(keys)

    def __getitem__(self, key):
        return key in self._keys


def make_game():
    from game import Game, GameState

    game = Game(pygame.display.get_surface())
    game.start_game()
    return game, GameState


def clear_hazards(game):
    """테스트 대상이 아닌 적/투사체/함정이 결과에 영향을 주지 않도록 제거한다."""
    game.enemies.empty()
    game.enemy_shots.empty()
    game.traps.empty()


def trigger_trap(game):
    from entities.trap import KIND_TOY, Trap

    clear_hazards(game)
    trap = Trap(KIND_TOY, (round(game.player.pos.x), round(game.player.pos.y)))
    game.traps.add(trap)
    game.update(0.016, Keys())
    return trap


def test_player_stays_in_bounds():
    for key, check in [
        (K_LEFT, lambda p: p.rect.left >= 0),
        (K_RIGHT, lambda p: p.rect.right <= cfg.SCREEN_WIDTH),
        (K_UP, lambda p: p.rect.top >= 0),
        (K_DOWN, lambda p: p.rect.bottom <= cfg.SCREEN_HEIGHT),
    ]:
        game, _ = make_game()
        for _ in range(int(4.0 / 0.05)):
            clear_hazards(game)
            game.update(0.05, Keys(key))
        assert check(game.player), f"화면 경계 이탈: key={key}, rect={game.player.rect}"


def test_fire_cooldown():
    game, _ = make_game()
    clear_hazards(game)

    game.update(0.016, Keys(K_SPACE))
    assert len(game.player_shots) == 1, "첫 발사가 되지 않음"

    game.update(0.016, Keys(K_SPACE))
    assert len(game.player_shots) == 1, "쿨다운 중인데 연속 발사됨"

    game.update(cfg.PLAYER_FIRE_COOLDOWN, Keys())
    game.update(0.016, Keys(K_SPACE))
    assert len(game.player_shots) == 2, "쿨다운이 지나도 발사되지 않음"


def test_projectile_kills_enemy_and_scores():
    from entities.enemy import Enemy
    from entities.projectile import Projectile

    game, GameState = make_game()
    clear_hazards(game)

    enemy = Enemy(320, 0)
    enemy.pos = pygame.Vector2(320, 200)
    enemy.rect.center = (320, 200)
    game.enemies.add(enemy)
    game.player_shots.add(Projectile.player_shot((320, 200)))

    game.update(0.016, Keys())
    assert len(game.enemies) == 0, "투사체에 맞은 적이 제거되지 않음"
    assert game.score == cfg.KILL_SCORE, f"점수가 증가하지 않음: {game.score}"
    assert game.state == GameState.PLAYING


def test_trap_contact_starts_sequence():
    game, GameState = make_game()
    trap = trigger_trap(game)
    assert game.state == GameState.TRAP_APPROACH, f"상태가 전환되지 않음: {game.state}"
    assert game.active_trap is trap


def test_input_blocked_during_trap_sequence():
    game, GameState = make_game()
    trigger_trap(game)

    # 접근 단계를 끝내고 상호작용 단계로 진입
    game.update(cfg.TRAP_APPROACH_DURATION + 0.1)
    assert game.state == GameState.TRAP_INTERACTION

    pos_before = pygame.Vector2(game.player.pos)
    shots_before = len(game.player_shots)
    for _ in range(10):
        game.update(0.016, Keys(K_RIGHT, K_SPACE))
    assert game.player.pos == pos_before, "연출 중 이동 입력이 적용됨"
    assert len(game.player_shots) == shots_before, "연출 중 발사 입력이 적용됨"


def test_trap_sequence_ends_in_game_over():
    game, GameState = make_game()
    trigger_trap(game)

    total = (cfg.TRAP_APPROACH_DURATION + cfg.TRAP_INTERACTION_DURATION
             + cfg.CARRIER_APPEAR_DURATION + cfg.CAPTURED_DURATION)
    seen_states = set()
    for _ in range(int((total + 0.5) / 0.05)):
        seen_states.add(game.state)
        game.update(0.05)

    assert game.state == GameState.GAME_OVER, f"게임오버로 끝나지 않음: {game.state}"
    assert game.captured_by_trap, "함정 포획 플래그가 설정되지 않음"
    assert GameState.CARRIER_APPEAR in seen_states, "캐리어 등장 단계를 거치지 않음"
    assert GameState.CAPTURED in seen_states, "포획 단계를 거치지 않음"
    assert game.carrier is not None, "캐리어가 생성되지 않음"


def test_restart_resets_everything():
    game, GameState = make_game()
    game.score = 120
    trigger_trap(game)
    for _ in range(5):  # 연출 단계는 update 호출당 한 단계씩 진행된다
        game.update(2.0)
    assert game.state == GameState.GAME_OVER, f"게임오버가 아님: {game.state}"

    game.start_game()
    assert game.state == GameState.PLAYING
    assert game.score == 0
    assert game.player.health == cfg.PLAYER_MAX_HEALTH
    assert len(game.enemies) == 0
    assert len(game.player_shots) == 0
    assert len(game.enemy_shots) == 0
    assert len(game.traps) == 0
    assert game.elapsed == 0.0
    assert game.trap_timer == 0.0
    assert game.active_trap is None
    assert game.carrier is None
    assert not game.captured_by_trap


def test_sounds_load_without_crash():
    from sounds import load_sounds

    sounds = load_sounds()
    assert set(sounds) == {"shoot", "enemy_down", "hit", "trap", "capture"}
    # 오디오 장치가 있으면 Sound 객체, 없으면 None — 어느 쪽이든 게임은 동작해야 한다
    for name, sound in sounds.items():
        assert sound is None or isinstance(sound, pygame.mixer.Sound), name


def test_player_walk_animation():
    game, _ = make_game()
    if len(game.player.frames) < 2:
        return  # 이미지 리소스가 없는 환경에서는 단일 프레임이므로 생략

    seen = set()
    for _ in range(int(cfg.PLAYER_WALK_FRAME_TIME * 4 / 0.05)):
        clear_hazards(game)
        game.update(0.05, Keys(K_RIGHT))
        seen.add(id(game.player.image))
    assert len(seen) >= 2, "이동 중 걷기 프레임이 전환되지 않음"

    game.update(0.05, Keys())
    assert game.player.image is game.player.frames[0], "정지 시 기본 프레임으로 돌아가지 않음"


def test_smoke_simulation():
    """5초 분량의 플레이를 시뮬레이션하며 예외가 없는지 확인한다."""
    game, GameState = make_game()
    keys = [Keys(K_LEFT, K_SPACE), Keys(K_RIGHT), Keys(K_UP, K_SPACE), Keys(K_DOWN)]
    for i in range(int(5.0 / 0.016)):
        game.update(0.016, keys[i % len(keys)])
        game.draw()
    assert game.state in GameState, f"알 수 없는 상태: {game.state}"


def main():
    pygame.init()
    pygame.display.set_mode((cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT))

    tests = [(name, fn) for name, fn in sorted(globals().items())
             if name.startswith("test_") and callable(fn)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS  {name}")
        except AssertionError as error:
            failed += 1
            print(f"FAIL  {name}: {error}")

    print(f"\n{len(tests) - failed}/{len(tests)} 테스트 통과")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
