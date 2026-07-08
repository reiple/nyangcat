"""이미지 등 외부 리소스 로딩. 리소스가 없어도 게임이 실행되도록 None을 반환한다."""

import pygame

import settings as cfg

_image_cache = {}


def load_image(filename, size=None):
    """res 디렉터리에서 이미지를 한 번만 로딩한다. 파일이 없거나 실패하면 None."""
    key = (filename, size)
    if key in _image_cache:
        return _image_cache[key]

    path = cfg.RES_DIR / filename
    image = None
    if path.exists():
        try:
            image = pygame.image.load(str(path)).convert_alpha()
            if size is not None:
                image = pygame.transform.smoothscale(image, size)
        except pygame.error as error:
            print(f"이미지 로딩 실패: {path} ({error})")
            image = None

    _image_cache[key] = image
    return image
