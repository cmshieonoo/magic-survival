import math
import random
import pygame
from weapons.weapon import Weapon
from entities.projectile import Projectile


class MagicBoltWeapon(Weapon):
    def __init__(self, owner):
        super().__init__(owner)
        self.base_cooldown = 0.75
        self.projectile_count = 1
        self.damage = 5
        self.speed = 700
        self.level = 1
        self.max_level = 7

        self.is_firing = False
        self.burst_count = 0
        self.burst_delay = 0.1
        self.burst_timer = 0

        # 💡 특성 상태 저장용
        self.trait_lv4 = None
        self.trait_lv7 = None
        self.pending_trait_level = None  # 4 또는 7 (특성 선택 대기)

        # 투사체 기본 설정
        self.proj_scale = 1.0
        self.proj_penetration = 1
        self.proj_type = "base"

    def level_up(self):
        """
        매직서바이벌 마력탄 레벨업 루트
        - Lv2: 마력탄 개수 +1
        - Lv3: 피해량 +50%
        - Lv4: 특성 습득(선택 필요)
        - Lv5: 마력탄 개수 +1
        - Lv6: 피해량 +50%
        - Lv7: 특성 습득(선택 필요)

        반환값:
        - "ok": 바로 레벨업 완료
        - "choose_lv4": Lv4 특성 선택 필요
        - "choose_lv7": Lv7 특성 선택 필요
        - "max": 최대 레벨
        - "pending": 이미 특성 선택 대기 중
        """
        if self.level >= self.max_level:
            return "max"
        if self.pending_trait_level is not None:
            return "pending"

        next_lv = self.level + 1
        if next_lv in (4, 7):
            self.pending_trait_level = next_lv
            return "choose_lv4" if next_lv == 4 else "choose_lv7"

        self.level = next_lv
        if self.level in (2, 5):
            self.projectile_count += 1
        elif self.level in (3, 6):
            self.damage *= 1.5
        return "ok"

    def apply_trait(self, trait_name):
        """특성 이름에 맞게 스탯과 발사 방식을 변경합니다."""
        # Lv4 특성
        if trait_name == "마력 화살":
            self.proj_type = trait_name  # Lv4 시각 타입 결정
            self.trait_lv4 = trait_name
            self.damage *= 1.8
            self.proj_scale = 2.8
            self.speed *= 2.8
            self.proj_penetration = -1
        elif trait_name == "폭죽":
            self.proj_type = trait_name  # Lv4 시각 타입 결정
            self.trait_lv4 = trait_name
            self.damage *= 1.5
            self.base_cooldown += 2.0
        elif trait_name == "분열":
            self.proj_type = trait_name  # Lv4 시각 타입 결정
            self.trait_lv4 = trait_name
        # Lv7 특성
        elif trait_name == "연속시전":
            self.trait_lv7 = trait_name
            self.projectile_count += 1
            self.base_cooldown *= 0.8
        elif trait_name == "난사":
            self.trait_lv7 = trait_name
            self.projectile_count *= 5
            self.damage *= 1.5
            self.base_cooldown += 3.0
        elif trait_name == "도플갱어":
            self.trait_lv7 = trait_name
            self.base_cooldown *= 1.5
        else:
            return False

        # 특성 선택이 끝났으니 해당 레벨로 확정
        if self.pending_trait_level in (4, 7):
            self.level = self.pending_trait_level
            self.pending_trait_level = None
            return True

        # 혹시 UI 연결 전에 직접 호출된 경우: 레벨은 건드리지 않음
        return True

    def update(self, enemies, projectiles, dt):
        actual_cooldown = self.base_cooldown * (1 - self.owner.cdr)

        if self.is_firing:
            self.burst_timer += dt
            if self.burst_timer >= self.burst_delay:
                self.burst_timer = 0
                self.spawn_projectile(enemies, projectiles)
                self.burst_count += 1
                if self.burst_count >= self.projectile_count:
                    self.is_firing = False
        else:
            self.timer += dt
            if self.timer >= actual_cooldown:
                self.timer = 0
                targets = self.find_targets(enemies)
                if targets:
                    self.is_firing = True
                    self.burst_count = 0
                    self.burst_timer = self.burst_delay

    def find_targets(self, enemies):
        if not enemies: return []
        sorted_enemies = sorted(enemies, key=lambda e: math.hypot(e.x - self.owner.x, e.y - self.owner.y))

        # 분열 특성이면 가까운 적 3명 타겟팅, 아니면 1명
        target_count = 3 if self.trait_lv4 == "분열" else 1
        return sorted_enemies[:target_count]

    def spawn_projectile(self, enemies, projectiles):
        targets = self.find_targets(enemies)
        if not targets: return

        # 도플갱어: 캐릭터 대신 환영 3개에서 발사
        spawn_points = []
        if self.trait_lv7 != "도플갱어":
            spawn_points.append((self.owner.x, self.owner.y))

        # 도플갱어: 플레이어 주변 삼각형 위치에 환영 3개 추가
        if self.trait_lv7 == "도플갱어":
            for angle in [0, 120, 240]:
                rad = math.radians(angle + pygame.time.get_ticks() / 10)
                spawn_points.append((self.owner.x + math.cos(rad) * 40,
                                     self.owner.y + math.sin(rad) * 40))

        for sx, sy in spawn_points:
            for target in targets:
                dx = target.x - sx
                dy = target.y - sy
                dist = math.hypot(dx, dy)
                if dist == 0: continue
                dx /= dist;
                dy /= dist

                # 난사: 랜덤 방향으로 흐트러짐
                if self.trait_lv7 == "난사":
                    angle = math.atan2(dy, dx) + random.uniform(-0.5, 0.5)
                    dx, dy = math.cos(angle), math.sin(angle)

                # 폭죽: 3발 산탄
                angles = [0]
                if self.trait_lv4 == "폭죽":
                    angles = [-0.3, 0, 0.3]

                for offset_angle in angles:
                    final_angle = math.atan2(dy, dx) + offset_angle
                    fx, fy = math.cos(final_angle), math.sin(final_angle)

                    p = Projectile(sx, sy, fx, fy, self.speed, self.damage,
                                   self.proj_penetration, self.proj_scale, self.proj_type)
                    projectiles.append(p)