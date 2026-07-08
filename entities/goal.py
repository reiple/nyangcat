"""레벨 끝에 있는 친구 고양이들이 갇힌 철장. 도달하면 구출 성공(클리어)."""

import pygame

import settings as cfg


class Goal(pygame.sprite.Sprite):
    def __init__(self, x):
        super().__init__()
        self.image = self._build_image()
        self.rect = self.image.get_rect(midbottom=(x, cfg.GROUND_Y))

    @staticmethod
    def _build_image():
        width, height = cfg.GOAL_SIZE
        surface = pygame.Surface((width, height), pygame.SRCALPHA)

        # 철장 틀
        frame = surface.get_rect()
        pygame.draw.rect(surface, cfg.CAGE_BAR_COLOR, frame, width=4, border_radius=6)
        for i in range(1, 4):
            x = frame.width * i // 4
            pygame.draw.line(surface, cfg.CAGE_BAR_COLOR,
                             (x, 4), (x, height - 4), 3)

        # 갇혀 있는 친구 고양이들(귀가 달린 실루엣)
        for cx, cy in ((width // 4 + 2, height - 18), (width * 3 // 4 - 2, height - 22)):
            pygame.draw.circle(surface, cfg.CAGE_CAT_COLOR, (cx, cy), 9)
            pygame.draw.polygon(surface, cfg.CAGE_CAT_COLOR,
                                [(cx - 8, cy - 3), (cx - 6, cy - 13), (cx - 1, cy - 7)])
            pygame.draw.polygon(surface, cfg.CAGE_CAT_COLOR,
                                [(cx + 8, cy - 3), (cx + 6, cy - 13), (cx + 1, cy - 7)])
        return surface
