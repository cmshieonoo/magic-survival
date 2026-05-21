import random
import math

from entities.enemy import Enemy

class EnemySpawner:

    def __init__(self):

        self.timer = 0
        self.interval = 0.2

    def update(self, player, enemies, dt, play_time=0):
        self.timer += dt
        if self.timer < self.interval:
            return
        self.timer = 0

        angle = random.random()*math.pi*2
        dist = random.randint(500,900)

        x = player.x + math.cos(angle)*dist
        y = player.y + math.sin(angle)*dist

        new_enemy = Enemy(x,y)
        
        # 💡 플레이 타임(초)에 따른 체력 증가!
        # 예시: 30초마다 몬스터의 최대 체력이 15씩 증가합니다.
        bonus_hp = int(play_time // 30) * 15
        new_enemy.max_hp += bonus_hp
        new_enemy.hp = new_enemy.max_hp # 깎인 체력 없이 만피로 스폰

        enemies.append(new_enemy)