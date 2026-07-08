"""이미지 등 외부 리소스 로딩. 리소스가 없어도 게임이 실행되도록 None을 반환한다."""

import pygame

import settings as cfg

_image_cache = {}

BG_REMOVE_THRESHOLD = 170  # 이 값 이상으로 밝은 픽셀을 배경 후보로 본다(그림자 포함)


def load_image(filename, size=None, remove_bg=False):
    """res 디렉터리에서 이미지를 한 번만 로딩한다. 파일이 없거나 실패하면 None.

    remove_bg=True이면 이미지 가장자리와 연결된 밝은 배경(흰색/그림자)을
    투명 처리한다. 배경이 불투명하게 저장된 리소스에 사용한다.
    """
    key = (filename, size, remove_bg)
    if key in _image_cache:
        return _image_cache[key]

    path = cfg.RES_DIR / filename
    image = None
    if path.exists():
        try:
            image = pygame.image.load(str(path)).convert_alpha()
            if remove_bg:
                _remove_border_background(image)
            if size is not None:
                image = pygame.transform.smoothscale(image, size)
        except pygame.error as error:
            print(f"이미지 로딩 실패: {path} ({error})")
            image = None

    _image_cache[key] = image
    return image


def _remove_border_background(surface):
    """가장자리와 연결된 밝은 픽셀만 flood fill로 투명 처리한다.

    캐릭터 몸 안쪽의 밝은 부분(흰 털 등)은 어두운 외곽선에 막혀 유지된다.
    """
    width, height = surface.get_size()
    visited = bytearray(width * height)
    stack = [(x, y) for x in range(width) for y in (0, height - 1)]
    stack += [(x, y) for x in (0, width - 1) for y in range(height)]

    transparent = pygame.Color(0, 0, 0, 0)
    surface.lock()
    while stack:
        x, y = stack.pop()
        index = y * width + x
        if visited[index]:
            continue
        visited[index] = 1

        color = surface.get_at((x, y))
        if not (color.r >= BG_REMOVE_THRESHOLD
                and color.g >= BG_REMOVE_THRESHOLD
                and color.b >= BG_REMOVE_THRESHOLD):
            continue
        surface.set_at((x, y), transparent)

        if x > 0:
            stack.append((x - 1, y))
        if x < width - 1:
            stack.append((x + 1, y))
        if y > 0:
            stack.append((x, y - 1))
        if y < height - 1:
            stack.append((x, y + 1))
    surface.unlock()
