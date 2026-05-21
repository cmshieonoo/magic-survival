import pygame
from core.game_object import GameObject
from core.asset_manager import assets


class DeathEffect(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.timer = 0
        self.duration = 0.3  # 0.3초 동안 이펙트 보여줌
        self.alive = True

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.duration:
            self.alive = False  # 시간이 다 되면 죽음 처리

    def draw(self, screen, camera):
        sx = self.x - camera.x
        sy = self.y - camera.y

        # 아까 잘라둔 이펙트 이미지 가져오기
        img = assets.get_image("death_frames")
        rect = img.get_rect(center=(int(sx), int(sy)))
        screen.blit(img, rect)

class VisualEffect(GameObject):
    def __init__(self, x, y, image_key, duration=0.3, scale=1.0):
        super().__init__(x, y)
        self.timer = 0
        self.duration = duration
        self.alive = True

        # asset_manager에서 배열([0])의 첫 번째 이미지 가져오기
        raw_img = assets.get_image(image_key)[0]
        if scale != 1.0:
            w, h = raw_img.get_width(), raw_img.get_height()
            self.image = pygame.transform.scale(raw_img, (int(w * scale), int(h * scale)))
        else:
            self.image = raw_img

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.duration:
            self.alive = False

    def draw(self, screen, camera):
        sx = self.x - camera.x
        sy = self.y - camera.y

        # 시간이 지날수록 투명해지는 페이드아웃 효과
        alpha = max(0, int(255 * (1 - (self.timer / self.duration))))
        self.image.set_alpha(alpha)

        rect = self.image.get_rect(center=(int(sx), int(sy)))
        screen.blit(self.image, rect)