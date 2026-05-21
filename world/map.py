import pygame
from settings import *
from core.asset_manager import assets


class Map:
    def __init__(self):
        # 원본 이미지를 그대로 가져옵니다. (네가 자른 512x512 크기)
        self.bg_img = assets.get_image("map_tile")
        self.tile_w = self.bg_img.get_width()
        self.tile_h = self.bg_img.get_height()

    def draw(self, screen, camera):
        # 화면을 덮기 위한 타일의 시작/끝 인덱스를 계산합니다.
        start_col = int(camera.x // self.tile_w) - 1
        start_row = int(camera.y // self.tile_h) - 1

        end_col = int((camera.x + SCREEN_WIDTH) // self.tile_w) + 2
        end_row = int((camera.y + SCREEN_HEIGHT) // self.tile_h) + 2

        # 계산된 범위만큼 타일을 그려줍니다.
        for col in range(start_col, end_col):
            for row in range(start_row, end_row):
                x = col * self.tile_w
                y = row * self.tile_h

                sx = x - camera.x
                sy = y - camera.y

                screen.blit(self.bg_img, (sx, sy))