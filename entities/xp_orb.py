import pygame
import math

from core.game_object import GameObject
from core.asset_manager import assets  # 🌟 에셋 매니저 불러오기

class XPOrb(GameObject):
    def __init__(self, x, y, value=1):
        super().__init__(x, y)
        self.value = value
        self.radius = 15 # 이미지 크기에 맞게 충돌 반경을 살짝 키움

    def update(self, player, dt):
        # (기존 update 로직은 완전히 동일하게 유지!)
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)

        if dist < player.pickup_radius:  # [수정 후] 탐색 패시브에 비례해 끌려옴!
            if dist != 0:
                dx /= dist
                dy /= dist
            self.x += dx * 300 * dt
            self.y += dy * 300 * dt

    def draw(self, screen, camera):
        sx = self.x - camera.x
        sy = self.y - camera.y

        # 🌟 초록색 원 대신 마나 이미지 그리기
        mana_img = assets.get_image("mana")
        rect = mana_img.get_rect(center=(int(sx), int(sy)))
        screen.blit(mana_img, rect)