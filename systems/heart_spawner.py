import random
import math

from entities.heart import Heart

class HeartSpawner:
    def __init__(self):
        self.timer = 0
        self.interval = 5.0  # 5초마다 1개씩 스폰 (원하면 숫자 조절 가능)

    def update(self, player, hearts, dt):
        self.timer += dt

        if self.timer < self.interval:
            return

        self.timer = 0

        # 플레이어 주변 랜덤 위치에 하트 스폰
        angle = random.random() * math.pi * 2
        dist = random.randint(300, 800)

        x = player.x + math.cos(angle) * dist
        y = player.y + math.sin(angle) * dist

        hearts.append(Heart(x, y))