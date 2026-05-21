import pygame
import math
from core.asset_manager import assets
from settings import MAP_WIDTH, MAP_HEIGHT


class Projectile:
    def __init__(self, x, y, dx, dy, speed, damage, penetration=1, scale=1.0, proj_type="base"):
        self.x = x;
        self.y = y
        self.dx = dx;
        self.dy = dy
        self.speed = speed
        self.damage = damage
        self.alive = True
        self.timer = 0  # 애니메이션용 타이머

        self.penetration = penetration
        self.hit_enemies = []
        self.proj_type = proj_type

        # 투사체 날아가는 각도
        self.angle = math.degrees(math.atan2(-dy, dx))

        # === 타입별 이미지 로드 및 회전 세팅 ===
        if proj_type == "마력 화살":
            # s, m, l 순서대로 크기 키우고 회전시켜서 저장
            raw_list = assets.images.get("magic_arrow_ui", [])
            self.frames = []
            for img in raw_list:
                w, h = img.get_width(), img.get_height()
                scaled = pygame.transform.scale(img, (int(w * scale), int(h * scale)))
                self.frames.append(pygame.transform.rotate(scaled, self.angle))
            self.image = self.frames[0] if self.frames else None

        elif proj_type == "base":
            raw_bolt = assets.get_image("magic_bolt")
            raw_trail = assets.get_image("magic_bolt_trail")
            
            bolt_w, bolt_h = raw_bolt.get_size()
            trail_w, trail_h = raw_trail.get_size()

            # 💡 [수정] 겹치는 대신 '간격(gap)'을 주어 꼬리와 몸체를 떨어뜨립니다.
            gap = 15  # 꼬리와 몸체 사이의 거리 (원하시는 만큼 늘리거나 줄이시면 됩니다!)
            left_space = trail_w + gap  # 꼬리와 간격이 차지할 왼쪽 전체 공간
            
            # 몸체의 중심 X 좌표 = 왼쪽 공간 + 몸체 너비의 절반
            center_x = left_space + (bolt_w // 2)
            
            # 회전축(몸체 중심)이 캔버스 한가운데 오도록 전체 너비는 중심의 2배로 설정
            comb_w = center_x * 2
            comb_h = max(bolt_h, trail_h) * 2  # 회전 시 잘리지 않게 위아래로 넉넉히
            
            combined = pygame.Surface((comb_w, comb_h), pygame.SRCALPHA)
            
            mid_y = comb_h // 2
            
            # 본체와 꼬리의 X 좌표 계산
            bolt_x = center_x - (bolt_w // 2)
            trail_x = bolt_x - gap - trail_w  # 몸체 시작점에서 '간격'과 '꼬리 길이'만큼 왼쪽으로 이동!
            
            # 도화지에 그리기
            combined.blit(raw_trail, (trail_x, mid_y - trail_h // 2))
            combined.blit(raw_bolt, (bolt_x, mid_y - bolt_h // 2))
            
            # 3. 합쳐진 완벽한 이미지를 날아가는 각도에 맞춰 회전
            self.image = pygame.transform.rotate(combined, self.angle)

        elif proj_type == "분열":
            # 앞([0])과 꼬리([1]) 분리해서 저장
            raw_list = assets.images.get("decomposition", [])
            self.frames = []
            for img in raw_list:
                w, h = img.get_width(), img.get_height()
                scaled = pygame.transform.scale(img, (int(w * scale), int(h * scale)))
                self.frames.append(pygame.transform.rotate(scaled, self.angle))
            self.image = self.frames[0] if self.frames else None  # 충돌 판정용 메인 이미지(앞)

        else:  # 기본 & 폭죽
            raw_img = assets.get_image("magic_bolt").copy()
            if proj_type == "폭죽":
                # 폭죽 투사체 자체는 노란색으로 입히기
                raw_img.fill((255, 255, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)

            w, h = raw_img.get_width(), raw_img.get_height()
            scaled = pygame.transform.scale(raw_img, (int(w * scale), int(h * scale)))
            self.image = pygame.transform.rotate(scaled, self.angle)

        # 충돌 반경
        if self.image:
            self.radius = math.hypot(self.image.get_width(), self.image.get_height()) / 2
        else:
            self.radius = 10

    def update(self, dt):
        self.timer += dt
        self.x += self.dx * self.speed * dt
        self.y += self.dy * self.speed * dt

        # 마력 화살의 s -> m -> l 애니메이션 로직
        if self.proj_type == "마력 화살" and len(self.frames) >= 3:
            if self.timer < 0.05:  # 처음 0.05초는 small
                self.image = self.frames[0]
            elif self.timer < 0.1:  # 0.1초까지는 medium
                self.image = self.frames[1]
            else:  # 그 이후는 large 유지
                self.image = self.frames[2]

        # 맵 경계 기준으로 수명 처리 (플레이어가 맵 중앙에서 시작하므로 하드코딩 금지)
        margin = 500
        if self.x < -margin or self.x > MAP_WIDTH + margin or self.y < -margin or self.y > MAP_HEIGHT + margin:
            self.alive = False

    def draw(self, screen, camera):
        sx = self.x - camera.x
        sy = self.y - camera.y

        # '분열' 특성 꼬리 등 다른 특수 투사체 로직은 그대로 유지
        if self.proj_type == "분열" and len(self.frames) >= 2:
            tail_offset = 30
            tail_sx = sx - (self.dx * tail_offset)
            tail_sy = sy - (self.dy * tail_offset)
            tail_img = self.frames[1] 
            tail_rect = tail_img.get_rect(center=(int(tail_sx), int(tail_sy)))
            screen.blit(tail_img, tail_rect)

        # base 꼬리는 이미 self.image 안에 합쳐져 있으므로 몸체만 그리면 끝!
        rect = self.image.get_rect(center=(int(sx), int(sy)))
        screen.blit(self.image, rect)