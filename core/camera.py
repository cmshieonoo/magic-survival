from settings import *

class Camera:

    def __init__(self):
        self.x = 0
        self.y = 0

    def update(self, player):

        self.x = player.x - SCREEN_WIDTH / 2
        self.y = player.y - SCREEN_HEIGHT / 2

        self.x = max(0, min(MAP_WIDTH - SCREEN_WIDTH, self.x))
        self.y = max(0, min(MAP_HEIGHT - SCREEN_HEIGHT, self.y))