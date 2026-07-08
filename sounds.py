"""효과음 합성. 외부 사운드 파일 없이 간단한 레트로 효과음을 만든다.

mixer가 초기화되지 않은 환경(오디오 장치 없음)에서는 None을 반환하고,
게임은 무음으로 계속 동작한다.
"""

import math
import random
from array import array

import pygame

import settings as cfg


def _synth(duration, freq_start, freq_end, noise=False):
    """선형 주파수 스윕(또는 노이즈)에 감쇠 엔벨로프를 적용한 사운드를 만든다."""
    init = pygame.mixer.get_init()
    if init is None:
        return None
    rate, size, channels = init
    if abs(size) != 16:  # 예상 밖의 샘플 포맷이면 효과음을 생략한다
        return None

    count = int(rate * duration)
    samples = array("h")
    for i in range(count):
        progress = i / count
        envelope = 1.0 - progress
        if noise:
            value = random.uniform(-1.0, 1.0)
        else:
            freq = freq_start + (freq_end - freq_start) * progress
            value = math.sin(2.0 * math.pi * freq * i / rate)
        sample = int(value * envelope * 32767 * 0.6)
        for _ in range(channels):
            samples.append(sample)

    sound = pygame.mixer.Sound(buffer=samples.tobytes())
    sound.set_volume(cfg.SFX_VOLUME)
    return sound


def load_sounds():
    """게임에서 쓰는 효과음 딕셔너리. 값이 None이면 해당 효과음은 재생하지 않는다."""
    return {
        "shoot": _synth(0.08, 900, 500),          # 발톱 발사
        "enemy_down": _synth(0.15, 300, 80),      # 적 격추
        "hit": _synth(0.20, 0, 0, noise=True),    # 플레이어 피격
        "trap": _synth(0.40, 500, 900),           # 함정에 이끌림(상승음)
        "capture": _synth(0.70, 700, 120),        # 캐리어에 잡힘(하강음)
    }
