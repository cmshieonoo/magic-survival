import pygame
import math

from core.game_object import GameObject
from settings import *
from weapons.magic_bolt_weapon import MagicBoltWeapon
from core.asset_manager import assets

class Player(GameObject):

    def __init__(self):
        super().__init__(MAP_WIDTH / 2, MAP_HEIGHT / 2)

        self.radius = 20
        self.speed = PLAYER_SPEED

        self.max_hp = 100
        self.hp = self.max_hp
        self.mana = 0

        self.invincible = False
        self.invincible_timer = 0
        self.invincible_duration = 0.1

        self.weapon = MagicBoltWeapon(self)
        self.cdr = 0.0
        self.passive_speed_lv = 0

        self.level = 1
        self.xp = 0
        self.xp_to_next = 5
        self.level_up_ready = False

        # 💡 패시브 관련 스탯 추가
        self.pickup_radius = 150   # 기본 아이템 획득 반경
        self.heal_multiplier = 1.0 # 기본 회복량 배율
        
        # 패시브 레벨 표기용 변수
        self.accel_lv = 0
        self.vitality_lv = 0
        self.explore_lv = 0

        self.anim_timer = 0
        self.anim_frame = 0
        self.base_index = 0
        self.flip = False

    def update(self, dt, enemies, projectiles):
        keys = pygame.key.get_pressed()

        dx = 0
        dy = 0

        if keys[pygame.K_a]: dx -= 1
        if keys[pygame.K_d]: dx += 1
        if keys[pygame.K_w]: dy -= 1
        if keys[pygame.K_s]: dy += 1

        length = math.hypot(dx, dy)

        if length != 0:
            dx /= length
            dy /= length

        self.x += dx * self.speed * dt
        self.y += dy * self.speed * dt

        self.x = max(0, min(MAP_WIDTH, self.x))
        self.y = max(0, min(MAP_HEIGHT, self.y))

        moving = True
        if dy > 0 and dx == 0:
            self.base_index, self.flip = 0, False  # S
        elif dy == 0 and dx > 0:
            self.base_index, self.flip = 2, False  # D
        elif dy == 0 and dx < 0:
            self.base_index, self.flip = 2, True  # A (D 반전)
        elif dy > 0 and dx > 0:
            self.base_index, self.flip = 4, False  # SD
        elif dy > 0 and dx < 0:
            self.base_index, self.flip = 4, True  # SA (SD 반전)
        elif dy < 0 and dx == 0:
            self.base_index, self.flip = 6, False  # W
        elif dy < 0 and dx > 0:
            self.base_index, self.flip = 8, False  # WD
        elif dy < 0 and dx < 0:
            self.base_index, self.flip = 8, True  # WA (WD 반전)
        else:
            moving = False  # 가만히 있을 때

        # 이동 중일 때만 0.15초 간격으로 다리 움직임 (애니메이션)
        if moving:
            self.anim_timer += dt
            if self.anim_timer > 0.15:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 2
        else:
            self.anim_frame = 0  # 멈추면 기본 스탠딩 자세

        if self.invincible:
            self.invincible_timer += dt
            if self.invincible_timer >= self.invincible_duration:
                self.invincible = False
                self.invincible_timer = 0

        self.weapon.update(enemies, projectiles, dt)

    def draw(self, screen, camera):
        sx = self.x - camera.x
        sy = self.y - camera.y

        player_imgs = assets.get_image("player")

        # 현재 방향(base_index) + 걷기 프레임(anim_frame) 더해서 이미지 선택
        img = player_imgs[self.base_index + self.anim_frame]

        # 왼쪽 방향이면 이미지 반전
        if self.flip:
            img = pygame.transform.flip(img, True, False)

        # 무적 상태 깜빡임 (그리기 생략)
        if self.invincible and int(pygame.time.get_ticks() / 100) % 2 == 0:
            pass
        else:
            rect = img.get_rect(center=(int(sx), int(sy)))
            screen.blit(img, rect)

        # 체력 바 그리기 (기존 코드와 동일)
        bar_width = 40
        bar_height = 6
        bar_x = sx - bar_width / 2
        bar_y = sy + self.radius + 15
        hp_ratio = max(0, self.hp / self.max_hp)
        pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(screen, (80, 255, 80), (bar_x, bar_y, bar_width * hp_ratio, bar_height))

    def gain_xp(self, value):
        self.xp += value

        if self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self.level += 1
            self.xp_to_next = int(self.xp_to_next * 1.4)
            self.level_up_ready = True

    def apply_upgrade(self, choice=None):
        if choice == 1:
            # 레벨업 UI에서 마력탄 레벨업은 main.py에서 별도 처리
            self.weapon.level_up()
        elif choice == 2:
            if self.passive_speed_lv < 3:
                self.passive_speed_lv += 1
                self.cdr += 0.05  # 5% 감소 추가

        self.level_up_ready = False

    def apply_passive(self, passive_id):
        if passive_id == "accel":
            self.accel_lv += 1
            self.speed *= 1.10  # 이동속도 10% 증가
        elif passive_id == "vitality":
            self.vitality_lv += 1
            self.max_hp += 20
            self.hp += 20       # 최대 체력이 늘어난 만큼 현재 체력도 증가
            self.heal_multiplier += 0.10 # 회복량 10% 증가
        elif passive_id == "explore":
            self.explore_lv += 1
            self.pickup_radius *= 1.33 # 획득 반경 33% 증가 