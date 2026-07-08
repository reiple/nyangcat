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

# ── 레벨(횡스크롤) ───────────────────────────────────
LEVEL_LENGTH = 3200             # 레벨 전체 길이(px)
GROUND_Y = 350                  # 지면 높이(이 아래는 땅)
CAMERA_FOLLOW_X = 224           # 플레이어가 화면에서 유지되는 x 위치
BG_PARALLAX = 0.4               # 배경 스크롤 배율(원경 효과)
CULL_MARGIN = 200               # 화면 밖 객체 제거 여유(px)

# ── 색상 ─────────────────────────────────────────────
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
SKY_BLUE = (150, 200, 235)
GRASS_COLOR = (100, 180, 90)
DIRT_COLOR = (120, 90, 60)
UI_TEXT_COLOR = (30, 30, 30)
HEART_COLOR = (235, 60, 90)
HEART_EMPTY_COLOR = (150, 150, 150)
PROGRESS_BAR_COLOR = (255, 240, 80)
PROGRESS_BG_COLOR = (60, 60, 60)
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
CAGE_BAR_COLOR = (110, 110, 120)
CAGE_CAT_COLOR = (240, 160, 60)
MARKER_COLOR = (255, 240, 80)

# ── 물리 ─────────────────────────────────────────────
GRAVITY = 1500.0                # px/s^2
JUMP_VELOCITY = 560.0           # 점프 초기 속도(px/s)

# ── 플레이어 ─────────────────────────────────────────
PLAYER_IMAGE = "cat003.png"
PLAYER_WALK_IMAGES = ("cat003.png", "cat002.png")  # 이동 애니메이션 프레임
PLAYER_WALK_FRAME_TIME = 0.15   # 프레임 전환 간격(초)
PLAYER_SIZE = (40, 80)
PLAYER_SPEED = 220.0            # px/s
PLAYER_START_X = 100
PLAYER_MAX_HEALTH = 3
PLAYER_FIRE_COOLDOWN = 0.25     # 발사 간격(초)
PLAYER_INVINCIBLE_TIME = 1.0    # 피격 후 무적 시간(초)

# ── 투사체 ───────────────────────────────────────────
PLAYER_SHOT_SIZE = (16, 6)      # 수평 발사
PLAYER_SHOT_SPEED = 420.0
ENEMY_SHOT_RADIUS = 5
ENEMY_SHOT_SPEED = 170.0

# ── 적 ───────────────────────────────────────────────
ENEMY_SIZE = (40, 46)
ENEMY_BASE_SPEED = 70.0
ENEMY_MAX_SPEED = 200.0
ENEMY_SPAWN_INTERVAL = 1.6      # 생성 간격(초)
ENEMY_SPAWN_INTERVAL_MIN = 0.5
ENEMY_FIRE_INTERVAL_MIN = 1.5
ENEMY_FIRE_INTERVAL_MAX = 3.5
KILL_SCORE = 10

# ── 난이도 ───────────────────────────────────────────
DIFFICULTY_INTERVAL = 10.0      # 이 시간(초)마다 난이도 1단계 상승
ENEMY_SPEED_GROWTH = 0.15       # 단계당 적 속도 증가율
SPAWN_INTERVAL_DECAY = 0.88     # 단계당 생성 간격 감소율

# ── 함정 ─────────────────────────────────────────────
TOY_IMAGE = "item001.png"
TRAP_TOY_SIZE = (36, 36)
TRAP_TOWER_SIZE = (48, 78)
TOWER_HP = 3                    # 캣타워가 부서지기까지 필요한 피격 횟수
TRAP_BLINK_TIME = 0.8           # 등장 직후 점멸 시간(초)
TRAP_X_START = 600              # 첫 함정이 나올 수 있는 최소 x
TRAP_X_END_MARGIN = 500         # 레벨 끝(철장) 앞 함정 금지 구간
TRAP_GAP_MIN = 380              # 함정 사이 간격(px)
TRAP_GAP_MAX = 700

# ── 목표(친구 구출) ──────────────────────────────────
GOAL_SIZE = (70, 80)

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
PROGRESS_BAR_WIDTH = 200
PROGRESS_BAR_HEIGHT = 8
