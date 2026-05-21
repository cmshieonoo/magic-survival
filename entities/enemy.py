import pygame
import math

from core.game_object import GameObject
from core.asset_manager import assets
from settings import *

class Enemy(GameObject):
    def __init__(self, x, y):
        super().__init__(x,y)
        self.radius = 18
        self.speed = ENEMY_SPEED
        self.max_hp = 20
        self.hp = self.max_hp

        # 애니메이션을 위한 변수 추가
        self.anim_timer = 0
        self.frame_index = 0
        self.flip = False  # 왼쪽을 보는지 여부

    def update(self, player, enemies, dt):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx,dy)

        if dist != 0:
            dx /= dist
            dy /= dist

        chase_x = dx
        chase_y = dy

        sep_x = 0
        sep_y = 0
        sep_radius = 65

        for other in enemies:
            if other is self: continue
            ox = self.x - other.x
            oy = self.y - other.y
            d = math.hypot(ox,oy)

            if d < sep_radius and d > 0:
                ox /= d
                oy /= d
                sep_x += ox
                sep_y += oy

        vx = chase_x + sep_x*0.8
        vy = chase_y + sep_y*0.8
        length = math.hypot(vx,vy)

        if length != 0:
            vx /= length
            vy /= length

        self.x += vx * self.speed * dt
        self.y += vy * self.speed * dt

        # 방향에 따라 좌우 반전 여부 결정
        if vx < 0: self.flip = True
        elif vx > 0: self.flip = False

        # 0.2초마다 프레임 변경 (걷는 애니메이션)
        self.anim_timer += dt
        if self.anim_timer > 0.2:
            self.anim_timer = 0
            self.frame_index = (self.frame_index + 1) % 2

    def draw(self, screen, camera):
        sx = self.x - camera.x
        sy = self.y - camera.y

        # 적 이미지 불러오기 (리스트에서 현재 프레임 선택)
        enemy_imgs = assets.get_image("enemy")
        img = enemy_imgs[self.frame_index]

        # 왼쪽으로 이동 중이면 이미지 좌우 반전
        if self.flip:
            img = pygame.transform.flip(img, True, False)

        # 이미지 중앙 정렬 후 그리기
        rect = img.get_rect(center=(int(sx), int(sy)))
        screen.blit(img, rect)

        # 체력 바 그리기
        if self.hp < self.max_hp:
            bar_width = 30
            bar_height = 5
            bar_x = sx - bar_width / 2
            bar_y = sy + self.radius + 15
            hp_ratio = max(0, self.hp / self.max_hp)
            pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
            pygame.draw.rect(screen, (220, 20, 20), (bar_x, bar_y, bar_width * hp_ratio, bar_height))