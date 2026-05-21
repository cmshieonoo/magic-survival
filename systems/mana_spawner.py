import random
import math

from entities.xp_orb import XPOrb

class ManaSpawner:
    def __init__(self):
        self.timer = 0
        self.interval = 0.5

    def update(self, player, xp_orbs, dt):
        self.timer += dt

        if self.timer < self.interval:
            return

        self.timer = 0

        # 플레이어 주변 랜덤 각도, 랜덤 거리(300 ~ 800 픽셀 사이)에 스폰
        angle = random.random() * math.pi * 2
        dist = random.randint(300, 800)

        x = player.x + math.cos(angle) * dist
        y = player.y + math.sin(angle) * dist

        xp_orbs.append(XPOrb(x, y, 1))