"""게임 전역 설정값 모음."""

from pathlib import Path

# ── 경로 ─────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent
RES_DIR = BASE_DIR / "res"

# ── 화면 ─────────────────────────────────────────────
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 400
FPS = 60
CAPTION = "Nyangcat Adventure"
MAX_DELTA_TIME = 0.05  # 프레임 지연 시 물리 폭주 방지용 상한(초)

# ── 색상 ─────────────────────────────────────────────
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
SKY_BLUE = (150, 200, 235)
UI_TEXT_COLOR = (30, 30, 30)
HEART_COLOR = (235, 60, 90)
HEART_EMPTY_COLOR = (150, 150, 150)
PLAYER_FALLBACK_BODY = (240, 160, 60)
PLAYER_FALLBACK_PATCH = (250, 245, 235)
ENEMY_BODY_COLOR = (70, 90, 160)
ENEMY_SKIN_COLOR = (245, 210, 170)
PLAYER_SHOT_COLOR = (255, 110, 170)
ENEMY_SHOT_COLOR = (90, 90, 220)
TOY_COLOR = (250, 210, 60)
TOY_STRING_COLOR = (200, 60, 60)
TOWER_BODY_COLOR = (170, 120, 70)
TOWER_PLATFORM_COLOR = (210, 170, 110)
CARRIER_BODY_COLOR = (150, 150, 160)
CARRIER_DOOR_COLOR = (90, 90, 100)
MARKER_COLOR = (255, 240, 80)

# ── 플레이어 ─────────────────────────────────────────
PLAYER_IMAGE = "cat003.png"
PLAYER_WALK_IMAGES = ("cat003.png", "cat002.png")  # 이동 애니메이션 프레임
PLAYER_WALK_FRAME_TIME = 0.15   # 프레임 전환 간격(초)
PLAYER_SIZE = (40, 80)
PLAYER_SPEED = 220.0            # px/s
PLAYER_START_POS = (220, 330)   # 기존 cat.py 시작 위치 유지
PLAYER_MAX_HEALTH = 3
PLAYER_FIRE_COOLDOWN = 0.25     # 발사 간격(초)
PLAYER_INVINCIBLE_TIME = 1.0    # 피격 후 무적 시간(초)

# ── 투사체 ───────────────────────────────────────────
PLAYER_SHOT_SIZE = (6, 16)
PLAYER_SHOT_SPEED = 420.0
ENEMY_SHOT_RADIUS = 5
ENEMY_SHOT_SPEED = 170.0

# ── 적 ───────────────────────────────────────────────
ENEMY_SIZE = (40, 46)
ENEMY_BASE_SPEED = 70.0
ENEMY_MAX_SPEED = 200.0
ENEMY_SPAWN_INTERVAL = 1.6      # 생성 간격(초)
ENEMY_SPAWN_INTERVAL_MIN = 0.5
ENEMY_SPAWN_MARGIN = 30         # 화면 좌우 가장자리 여백(px)
ENEMY_FIRE_INTERVAL_MIN = 1.5
ENEMY_FIRE_INTERVAL_MAX = 3.5
KILL_SCORE = 10

# ── 난이도 ───────────────────────────────────────────
DIFFICULTY_INTERVAL = 10.0      # 이 시간(초)마다 난이도 1단계 상승
ENEMY_SPEED_GROWTH = 0.15       # 단계당 적 속도 증가율
SPAWN_INTERVAL_DECAY = 0.88     # 단계당 생성 간격 감소율
SCORE_TO_CLEAR = 300

# ── 함정 ─────────────────────────────────────────────
TOY_IMAGE = "item001.png"
TRAP_TOY_SIZE = (36, 36)
TRAP_TOWER_SIZE = (48, 78)
TRAP_SPAWN_INTERVAL = 7.0       # 생성 간격(초)
TRAP_MAX_COUNT = 2
TRAP_LIFETIME = 6.0             # 함정이 사라질 때까지(초)
TRAP_BLINK_TIME = 0.8           # 등장 직후 점멸 시간(초)
TRAP_SAFE_DISTANCE = 130        # 생성 시 플레이어와 최소 거리(px)
TRAP_SPAWN_Y_MIN = 170          # 함정 생성 y 범위(화면 아래쪽)
TRAP_SPAWN_Y_MAX = SCREEN_HEIGHT - 60

# ── 함정 연출(시간 기반) ─────────────────────────────
TRAP_APPROACH_DURATION = 0.8
TRAP_INTERACTION_DURATION = 1.4
CARRIER_APPEAR_DURATION = 1.0
CAPTURED_DURATION = 1.3
CARRIER_SIZE = (86, 60)
CARRIER_OFFSET_X = 90           # 캐리어가 멈추는 플레이어 옆 거리(px)

# ── 사운드 ───────────────────────────────────────────
BGM_FILE = "music-background.mp3"
BGM_VOLUME = 0.5
SFX_VOLUME = 0.35               # 합성 효과음 볼륨

# ── UI ──────────────────────────────────────────────
TITLE_CAT_IMAGE = "cat001.png"
TITLE_CAT_SIZE = (110, 165)
FONT_SIZE_LARGE = 56
FONT_SIZE_MEDIUM = 30
FONT_SIZE_SMALL = 22
HEART_SIZE = 20
HUD_MARGIN = 12
