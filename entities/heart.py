import pygame
import math

from core.game_object import GameObject
from core.asset_manager import assets

class Heart(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.radius = 6  # 12x12 이미지 크기에 맞춰서 충돌 반경도 6으로 살짝 조절할게!
        self.heal_amount = 1  # 획득 시 HP +1

    def update(self, player, dt):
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

        # 1. 원본 이미지 가져오기
        heart_img = assets.get_image("heart")
        colored_heart = heart_img.copy()

        # 2. [핵심] 하트를 먼저 밝게 만들기 (Whitening)
        # ADD 플래그를 써서 모든 픽셀에 흰색 빛을 더해줍니다.
        # 이렇게 하면 빨간색 하트가 아주 밝은 분홍~흰색 톤으로 변해서 도화지 역할을 하게 돼요.
        colored_heart.fill((150, 150, 150, 255), special_flags=pygame.BLEND_RGB_ADD)

        # 3. [색 입히기] 그 위에 연두색 틴트 입히기 (Tinting)
        # 이제 도화지가 밝아졌으니 MULT로 연두색을 입히면 아주 예쁘게 나옵니다.
        # 색상 정의 (main.py 상단 혹은 settings.py)
        GREEN = (80, 255, 0)
        colored_heart.fill((*GREEN, 255), special_flags=pygame.BLEND_RGBA_MULT)

        rect = colored_heart.get_rect(center=(int(sx), int(sy)))
        screen.blit(colored_heart, rect)