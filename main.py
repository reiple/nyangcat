"""프로그램 시작점."""

import pygame

import settings as cfg
from game import Game


def main():
    pygame.init()
    screen = pygame.display.set_mode((cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT))
    pygame.display.set_caption(cfg.CAPTION)
    Game(screen).run()


if __name__ == "__main__":
    main()
