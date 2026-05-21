import pygame
import sys
import math
import random  # 💡 무작위 카드 선택을 위해 추가

from settings import *
from core.camera import Camera
from entities.player import Player
from systems.enemy_spawner import EnemySpawner
from systems.mana_spawner import ManaSpawner
from systems.heart_spawner import HeartSpawner
from world.map import Map
from entities.xp_orb import XPOrb
from entities.heart import Heart
from core.asset_manager import assets
from entities.effect import VisualEffect

# 색상 정의
BLUE = (80, 140, 255)
DARK = (30, 30, 30)
WHITE = (255, 255, 255)
RED = (255, 80, 80)
GOLD = (255, 215, 0)
MINT = (64, 255, 208)

# 💡 레벨업 옵션을 생성하는 도우미 함수 (화면이 켜질 때 한 번만 호출됨)
def get_level_up_options(mode, player):
    if mode == "magic_trait_lv4":
        return [
            {"name": "마력 화살", "lv": 4, "desc": "마력탄이 모든 적을 관통한다.\n마력탄 피해량 80% 증가\n마력탄 투사체 크기 180% 증가\n마력탄 투사체 속도 180% 증가", "img": "magic_bolt_ui_ui", "key": "1", "trait": "마력 화살"},
            {"name": "폭죽", "lv": 4, "desc": "마력탄이 3발씩 산탄하여 폭발한다.\n마력탄 피해량 50% 증가\n마력탄 쿨타임 2초 증가", "img": "magic_bolt_ui_ui", "key": "2", "trait": "폭죽"},
            {"name": "분열", "lv": 4, "desc": "마력탄이 추가로 2개의 목표물을 지정하여 발사한다.", "img": "magic_bolt_ui_ui", "key": "3", "trait": "분열"}
        ]
    elif mode == "magic_trait_lv7":
        return [
            {"name": "연속시전", "lv": 7, "desc": "마력탄 개수 1 증가\n마력탄 쿨타임 20% 감소", "img": "magic_bolt_ui_ui", "key": "1", "trait": "연속시전"},
            {"name": "난사", "lv": 7, "desc": "마력탄이 무작위 위치로 발사된다.\n마력탄 개수 5배 증가\n마력탄 피해량 50% 증가\n마력탄 쿨타임 3초 증가", "img": "magic_bolt_ui_ui", "key": "2", "trait": "난사"},
            {"name": "도플갱어", "lv": 7, "desc": "캐릭터 대신 마력탄을 발사하는 환영을 3개 소환한다.\n마력탄 쿨타임 50% 증가", "img": "magic_bolt_ui_ui", "key": "3", "trait": "도플갱어"}
        ]
    else:
        # 일반 레벨업: 가능한 모든 후보를 모은 뒤 랜덤 3개 추출
        candidates = []
        
        if player.weapon.level < player.weapon.max_level:
            candidates.append({"name": "마력탄", "lv": player.weapon.level, "desc": "기본 발사체를 강화한다.", "img": "magic_bolt_ui_ui", "upgrade_idx": "magic_bolt"})
        
        # 💡 패시브 스킬 만렙 제한 (예: 5레벨) 적용
        MAX_PASSIVE_LV = 5
        
        if player.accel_lv < MAX_PASSIVE_LV:
            candidates.append({"name": "가속", "lv": player.accel_lv, "desc": "이동속도 10% 증가", "img": "acceleration", "upgrade_idx": "accel"})
        if player.vitality_lv < MAX_PASSIVE_LV:
            candidates.append({"name": "생명력", "lv": player.vitality_lv, "desc": "최대 체력 20 증가\n생명의 구슬 회복량 10% 증가", "img": "vitality", "upgrade_idx": "vitality"})
        if player.explore_lv < MAX_PASSIVE_LV:
            candidates.append({"name": "탐색", "lv": player.explore_lv, "desc": "아이템 획득 반경 33% 증가", "img": "exploration", "upgrade_idx": "explore"})
        
        # 💡 [예외 처리] 모든 스킬이 만렙일 경우, 대체 보상 제공
        if not candidates:
            candidates.append({"name": "구급상자", "lv": 0, "desc": "체력을 30 회복합니다.", "img": "heart", "upgrade_idx": "heal"})
        
        # 후보군 중 최대 3개를 무작위로 뽑습니다
        sampled = random.sample(candidates, min(3, len(candidates)))
        for i, opt in enumerate(sampled):
            opt["key"] = str(i + 1)
        return sampled

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
assets.load_all_assets()
pygame.display.set_caption("Magic Survival OOP - Card Selection")

font_path = "assets/fonts/JejuHallasan.ttf"

try:
    font = pygame.font.Font(font_path, 28)
    small_font = pygame.font.Font(font_path, 18)
    ui_font = pygame.font.Font(font_path, 24)
    large_font = pygame.font.Font(font_path, 60)
except FileNotFoundError:
    print("🚨 폰트 파일을 찾을 수 없습니다! 경로와 파일명을 다시 확인해 주세요.")
    font = pygame.font.SysFont("malgungothic", 28)
    small_font = pygame.font.SysFont("malgungothic", 18)
    ui_font = pygame.font.SysFont("malgungothic", 24)
    large_font = pygame.font.SysFont("malgungothic", 60)

clock = pygame.time.Clock()
player = Player()
camera = Camera()
map_obj = Map()
spawner = EnemySpawner()
mana_spawner = ManaSpawner()
heart_spawner = HeartSpawner()

effects = []
enemies = []
xp_orbs = []
hearts = []
projectiles = []

play_time = 0
kill_count = 0
level_up_screen = False
game_over = False
level_up_mode = "normal"  # normal | magic_trait_lv4 | magic_trait_lv7
current_options = []      # 현재 띄워줄 레벨업 카드를 보관하는 변수

running = True

while running:
    dt = clock.tick(FPS) / 1000

    if not game_over and not level_up_screen:
        play_time += dt

    mouse_clicked = False

    # 💡 키보드 및 이벤트 처리
    for event in pygame.event.get():
        # 1. X 버튼 누르면 창 닫기 정상 작동!
        if event.type == pygame.QUIT:
            running = False
            
        # 2. 마우스 클릭 처리 연동
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_clicked = True

        # 3. 키보드를 통한 동적 선택지 선택 로직
        if level_up_screen and event.type == pygame.KEYDOWN:
            selected_idx = -1
            if event.key == pygame.K_1: selected_idx = 0
            elif event.key == pygame.K_2: selected_idx = 1
            elif event.key == pygame.K_3: selected_idx = 2

            if selected_idx != -1 and selected_idx < len(current_options):
                opt = current_options[selected_idx]
                
                if level_up_mode in ("magic_trait_lv4", "magic_trait_lv7"):
                    player.weapon.apply_trait(opt["trait"])
                    player.level_up_ready, level_up_mode, level_up_screen = False, "normal", False
                else:
                    if opt["upgrade_idx"] == "magic_bolt":
                        res = player.weapon.level_up()
                        if res == "choose_lv4": 
                            level_up_mode, player.level_up_ready = "magic_trait_lv4", False
                            current_options = get_level_up_options(level_up_mode, player)
                        elif res == "choose_lv7": 
                            level_up_mode, player.level_up_ready = "magic_trait_lv7", False
                            current_options = get_level_up_options(level_up_mode, player)
                        else: 
                            player.level_up_ready, level_up_screen = False, False
                    else:
                        # 💡 [여기 수정됨!] 키보드로 구급상자 선택 시 체력 회복
                        if opt["upgrade_idx"] == "heal":
                            player.hp = min(player.max_hp, player.hp + 30)
                        else:
                            player.apply_passive(opt["upgrade_idx"]) 
                        level_up_mode, level_up_screen = "normal", False
                        player.level_up_ready = False

    # --- 재시작 로직 ---
    if game_over and event.type == pygame.KEYDOWN:
        if event.key == pygame.K_r:
            player = Player()
            camera = Camera()
            spawner = EnemySpawner()
            mana_spawner = ManaSpawner()
            heart_spawner = HeartSpawner()
            enemies.clear()
            xp_orbs.clear()
            hearts.clear()
            projectiles.clear()
            play_time = 0
            kill_count = 0
            game_over = False

    if not level_up_screen and not game_over:
        player.update(dt, enemies, projectiles)

        # 💡 레벨업 발생 시, 카드 옵션을 "딱 한 번만" 생성합니다.
        if player.level_up_ready and not level_up_screen:
            level_up_screen = True
            level_up_mode = "normal"
            current_options = get_level_up_options(level_up_mode, player)

        spawner.update(player, enemies, dt)
        mana_spawner.update(player, xp_orbs, dt)
        heart_spawner.update(player, hearts, dt)

        for e in enemies:
            e.update(player, enemies, dt)

        for ef in effects[:]:
            ef.update(dt)
            if not ef.alive:
                effects.remove(ef)

        # 투사체 이동 업데이트
        for p in projectiles[:]:
            p.update(dt)

        # 1. 투사체 vs 적 충돌
        for p in projectiles[:]:
            for e in enemies[:]:
                dist = math.hypot(p.x - e.x, p.y - e.y)
                if dist < p.radius + e.radius:
                    if e not in p.hit_enemies:
                        p.hit_enemies.append(e)
                        e.hp -= p.damage

                        if getattr(p, "proj_type", None) == "폭죽":
                            effects.append(VisualEffect(e.x, e.y, "firework_ui", duration=0.25, scale=1.0))
                            explosion_radius = 80 
                            for other_e in enemies[:]:
                                if other_e is not e: 
                                    if math.hypot(other_e.x - e.x, other_e.y - e.y) <= explosion_radius:
                                        other_e.hp -= p.damage * 0.7 
                                        
                                        if other_e.hp <= 0 and other_e in enemies:
                                            enemies.remove(other_e)
                                            xp_orbs.append(XPOrb(other_e.x, other_e.y, 1))
                                            kill_count += 1

                        if p.penetration > 0:
                            p.penetration -= 1

                        if e.hp <= 0:
                            if e in enemies:
                                enemies.remove(e)
                                xp_orbs.append(XPOrb(e.x, e.y, 1))
                                kill_count += 1

                        if p.penetration <= 0 and p.penetration != -1:
                            if p in projectiles:
                                projectiles.remove(p)
                            break 

        # 2. 경험치 구슬 획득
        for orb in xp_orbs[:]:
            orb.update(player, dt)
            dist = math.hypot(player.x - orb.x, player.y - orb.y)
            if dist < player.radius + orb.radius:
                if orb in xp_orbs:
                    xp_orbs.remove(orb)
                    player.gain_xp(orb.value)

        # 3. 하트 획득
        for h in hearts[:]:
            h.update(player, dt)
            dist = math.hypot(player.x - h.x, player.y - h.y)
            if dist < player.radius + h.radius:
                if h in hearts:
                    hearts.remove(h)
                    actual_heal = h.heal_amount * player.heal_multiplier
                    player.hp = min(player.max_hp, player.hp + actual_heal)

        # 4. 적 충돌 및 피격
        for e in enemies:
            dx = player.x - e.x
            dy = player.y - e.y
            dist = math.hypot(dx, dy)
            min_dist = player.radius + e.radius
            if dist < min_dist:
                if dist > 0:
                    overlap = min_dist - dist
                    player.x += (dx/dist) * (overlap/2)
                    player.y += (dy/dist) * (overlap/2)
                    e.x -= (dx/dist) * (overlap/2)
                    e.y -= (dy/dist) * (overlap/2)
                if not player.invincible:
                    player.hp -= 10
                    player.invincible = True
                    if player.hp <= 0:
                        game_over = True

        projectiles = [p for p in projectiles if p.alive]
        camera.update(player)

    # ---------------- 렌더링 ----------------
    screen.fill((0, 0, 0))
    map_obj.draw(screen, camera)

    for orb in xp_orbs: orb.draw(screen, camera)
    for h in hearts: h.draw(screen, camera)
    for e in enemies: e.draw(screen, camera)
    for p in projectiles: p.draw(screen, camera)
    for ef in effects: ef.draw(screen, camera)

    if not game_over:
        player.draw(screen, camera)

    # 상단 경험치 바
    xp_ratio = player.xp / player.xp_to_next if player.xp_to_next > 0 else 0
    pygame.draw.rect(screen, DARK, (0, 0, SCREEN_WIDTH, 18))
    pygame.draw.rect(screen, BLUE, (0, 0, SCREEN_WIDTH * xp_ratio, 18))

    # 시간 표시
    mins, secs = int(play_time // 60), int(play_time % 60)
    time_text = ui_font.render(f"{mins:02}:{secs:02}", True, WHITE)
    screen.blit(time_text, (SCREEN_WIDTH - 90, 25))

    # --- 레벨업 카드 UI ---
    if level_up_screen:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((40, 40, 40))
        screen.blit(overlay, (0, 0))

        title_text = font.render(f"현재 레벨 : {player.level}", True, GOLD)
        sub_title = large_font.render("마법 선택", True, MINT)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 50))
        screen.blit(sub_title, (SCREEN_WIDTH // 2 - sub_title.get_width() // 2, 100))

        card_w, card_h = 250, 400
        gap = 40
        
        # 💡 한 번만 생성된 current_options 기준으로 카드를 그립니다.
        total_cards = len(current_options)
        start_x = (SCREEN_WIDTH - (card_w * total_cards + gap * (total_cards - 1))) // 2

        mx, my = pygame.mouse.get_pos()

        for i, opt in enumerate(current_options):
            x = start_x + i * (card_w + gap)
            y = 220

            card_rect = pygame.Rect(x, y, card_w, card_h)
            is_hovered = card_rect.collidepoint((mx, my))

            ratio = 1.05 if is_hovered else 1.0
            cw, ch = int(card_w * ratio), int(card_h * ratio)

            cx = x - (cw - card_w) // 2
            cy = y - (ch - card_h) // 2

            # 💡 마우스 클릭 처리 연동
            if is_hovered and mouse_clicked:
                if level_up_mode in ("magic_trait_lv4", "magic_trait_lv7"):
                    player.weapon.apply_trait(opt["trait"])
                    player.level_up_ready = False
                    level_up_mode = "normal"
                    level_up_screen = False
                else:
                    if opt["upgrade_idx"] == "magic_bolt":
                        res = player.weapon.level_up()
                        if res == "choose_lv4": 
                            level_up_mode, level_up_screen, player.level_up_ready = "magic_trait_lv4", True, False
                            current_options = get_level_up_options(level_up_mode, player)
                        elif res == "choose_lv7": 
                            level_up_mode, level_up_screen, player.level_up_ready = "magic_trait_lv7", True, False
                            current_options = get_level_up_options(level_up_mode, player)
                        else: 
                            player.level_up_ready, level_up_mode, level_up_screen = False, "normal", False
                    else:
                        # 💡 [여기 수정됨!] 마우스로 구급상자 클릭 시 체력 회복
                        if opt["upgrade_idx"] == "heal":
                            player.hp = min(player.max_hp, player.hp + 30)
                        else:
                            player.apply_passive(opt["upgrade_idx"]) 
                        level_up_mode, level_up_screen = "normal", False
                        player.level_up_ready = False 
                mouse_clicked = False

            # 1. 카드 배경 그리기
            card_bg_raw = assets.get_image("magic_selection")
            card_bg = pygame.transform.scale(card_bg_raw, (cw, ch))

            tint_color = (60, 60, 60, 255) if is_hovered else (30, 30, 30, 255)
            card_bg.fill(tint_color, special_flags=pygame.BLEND_RGBA_MULT)

            if is_hovered:
                pygame.draw.rect(screen, MINT, (cx - 2, cy - 2, cw + 4, ch + 4), border_radius=5)

            screen.blit(card_bg, (cx, cy))

            # 2. 마법 아이콘
            icon_size = int(120 * ratio)
            icon_raw = assets.get_image(opt["img"])
            icon = pygame.transform.scale(icon_raw, (icon_size, icon_size))
            screen.blit(icon, (cx + cw // 2 - icon_size // 2, cy + int(40 * ratio)))

            # 3. 텍스트 정보
            name_txt = font.render(opt["name"], True, WHITE)
            key_txt = small_font.render(f"[{opt['key']}] 키 또는 클릭", True, GOLD)

            screen.blit(name_txt, (cx + cw // 2 - name_txt.get_width() // 2, cy + int(180 * ratio)))
            screen.blit(key_txt, (cx + cw // 2 - key_txt.get_width() // 2, cy + int(350 * ratio)))

            if level_up_mode == "normal":
                lv_txt = small_font.render(f"Lv.{opt['lv'] + 1}", True, MINT if is_hovered else (0, 255, 100))
                screen.blit(lv_txt, (cx + cw // 2 - lv_txt.get_width() // 2, cy + int(215 * ratio)))

            desc_text = opt["desc"]
            desc_lines = []
            current_line = ""
            
            for char in desc_text:
                if char == '\n':
                    desc_lines.append(current_line)
                    current_line = ""
                    continue
                
                test_line = current_line + char
                if small_font.size(test_line)[0] < cw - 30:
                    current_line = test_line
                else:
                    desc_lines.append(current_line)
                    current_line = char
            
            if current_line:
                desc_lines.append(current_line)

            for j, line in enumerate(desc_lines):
                desc_txt = small_font.render(line, True, (200, 200, 200))
                screen.blit(desc_txt, (cx + cw // 2 - desc_txt.get_width() // 2, cy + int(245 * ratio) + (j * 22)))

    # --- 게임 오버 UI ---
    if game_over:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        go_text = large_font.render("GAME OVER", True, RED)
        survive_text = ui_font.render(f"생존 시간: {mins:02}분 {secs:02}초", True, WHITE)
        kills_text = ui_font.render(f"처치한 적: {kill_count} 마리", True, WHITE)
        restart_text = ui_font.render("다시 시작하려면 [ R ] 키를 누르세요.", True, (150, 150, 150))

        screen.blit(go_text, (SCREEN_WIDTH // 2 - go_text.get_width() // 2, 200))
        screen.blit(survive_text, (SCREEN_WIDTH // 2 - survive_text.get_width() // 2, 320))
        screen.blit(kills_text, (SCREEN_WIDTH // 2 - kills_text.get_width() // 2, 360))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 450))

    pygame.display.flip()

pygame.quit()
sys.exit()