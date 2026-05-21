class Weapon:
    def __init__(self, owner):
        self.owner = owner
        self.base_cooldown = 1.0
        self.timer = 0

    def update(self, enemies, projectiles, dt):
        pass

    def level_up(self):
        """기본 레벨업(무기별로 오버라이드 권장)."""
        if hasattr(self, "level") and hasattr(self, "max_level"):
            if self.level < self.max_level:
                self.level += 1