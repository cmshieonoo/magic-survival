import pygame
import os


class AssetManager:
    def __init__(self):
        self.images = {}

    def load_all_assets(self):
        base_path = "assets"

        # 1. 모든 스프라이트 시트(원본 파일)를 통째로 불러오기
        sheet_player = pygame.image.load(os.path.join(base_path, "player_ui.png")).convert_alpha()
        sheet_bolt = pygame.image.load(os.path.join(base_path, "magic_bolt_ui.png")).convert_alpha()
        sheet_mana = pygame.image.load(os.path.join(base_path, "mana_ui.png")).convert_alpha()
        sheet_map = pygame.image.load(os.path.join(base_path, "map_ui.png")).convert_alpha()
        sheet_selection = pygame.image.load(os.path.join(base_path, "magic_selection_ui.png")).convert_alpha()
        sheet_speed_casting = pygame.image.load(os.path.join(base_path, "high_speed_casting_ui.png")).convert_alpha()
        sheet_bolt_ui = pygame.image.load(os.path.join(base_path, "magic_bolt_ui_ui.png")).convert_alpha()
        sheet_firework = pygame.image.load(os.path.join(base_path, "firework_ui.png")).convert_alpha()

        # 2. 필요한 부분만 자르기
        self.images["magic_arrow_ui"] = [
            sheet_bolt.subsurface((3, 148, 39, 14)),#s
            sheet_bolt.subsurface((519, 222, 80, 17)), #m
            sheet_bolt.subsurface((896,519,123,23)) #l
        ]
        self.images["firework_ui"] = [
            sheet_firework.subsurface((681, 41, 257, 260))
        ]
        self.images["decomposition"] = [
            sheet_bolt.subsurface((1631, 1125, 52, 15)), #앞
            sheet_bolt.subsurface((1230, 663, 93, 21)), #꼬리
        ]
        self.images["high_speed_casting"] = sheet_speed_casting.subsurface((210, 280, 217, 217))
        self.images["magic_selection"] = sheet_selection.subsurface((1773, 197, 197, 398))
        self.images["magic_bolt_ui_ui"] = sheet_bolt_ui.subsurface((1794, 1125, 200, 229))
        self.images["player"] = [
            sheet_player.subsurface((1523, 417, 36, 67)), #s1
            sheet_player.subsurface((1127, 95, 41, 64)), #s2
            sheet_player.subsurface((1474, 409, 50, 58)), #d1
            sheet_player.subsurface((1373, 405, 50, 59)), #d2
            sheet_player.subsurface((1760, 414, 45, 61)), #sd1
            sheet_player.subsurface((782, 94, 42, 61)), #sd2
            sheet_player.subsurface((1691, 252, 38, 68)), #w1
            sheet_player.subsurface((1958, 126, 38, 67)), #w2
            sheet_player.subsurface((1671, 111, 42, 62)), #wd1
            sheet_player.subsurface((1935, 568, 39, 62)), #wd2
        ]
        self.images["enemy"] = [
            sheet_player.subsurface((683, 470, 77, 78)),
            sheet_player.subsurface((182, 355, 77, 84))
        ]
        bolt_raw = sheet_bolt.subsurface((1126, 1053, 26, 11))
        trail_raw = sheet_bolt.subsurface((1161, 1051, 14, 12))
        self.images["magic_bolt"] = pygame.transform.scale(bolt_raw, (20, 9))
        self.images["magic_bolt_trail"] = pygame.transform.scale(trail_raw, (10, 10))

        mana_raw = sheet_mana.subsurface((445, 1065, 30, 30))
        self.images["mana"] = pygame.transform.scale(mana_raw, (12, 12))
        heart_raw = sheet_mana.subsurface((920, 309, 39, 38))
        self.images["heart"] = pygame.transform.scale(heart_raw, (20, 20))
        self.images["map_tile"] = sheet_map.subsurface((0, 500, 512, 512))
        self.images["death_frames"] = sheet_player.subsurface((762, 475, 63, 72))
        self.images["acceleration"] = sheet_bolt_ui.subsurface((213, 1582, 197, 233))
        self.images["vitality"] = sheet_bolt_ui.subsurface((606, 1391, 208, 209))
        self.images["exploration"] = sheet_bolt_ui.subsurface((191, 692, 186, 231))
    def get_image(self, name):
        return self.images.get(name)


# 어디서든 assets.get_image("player") 로 꺼내 쓸 수 있게 전역 객체로 생성
assets = AssetManager()