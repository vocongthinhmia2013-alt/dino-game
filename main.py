import pygame
import sys
import random
import math
import os
import asyncio

# Auto set working directory to script directory
if os.path.dirname(os.path.abspath(__file__)):
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dino Jump Game")
clock = pygame.time.Clock()

async def main():
    try:
        bg_day   = pygame.image.load('assets/background_day.png').convert()
        bg_day   = pygame.transform.scale(bg_day, (WIDTH, HEIGHT))
        bg_night = pygame.image.load('assets/background_night.png').convert()
        bg_night = pygame.transform.scale(bg_night, (WIDTH, HEIGHT))
        dino_img = pygame.image.load('assets/dinosaur.png').convert_alpha()
        tree_img = pygame.image.load('assets/tree.png').convert_alpha()
        if os.path.exists('assets/bird_clean.png'):
            bird_img = pygame.image.load('assets/bird_clean.png').convert_alpha()
        else:
            bird_img = pygame.image.load('assets/bird.png').convert_alpha()
            bird_img.set_colorkey((255, 255, 255))
        bird_img = pygame.transform.scale(bird_img, (60, 50))

        if os.path.exists('assets/dino_duck.png'):
            dino_duck_img = pygame.image.load('assets/dino_duck.png').convert_alpha()
        else:
            dino_duck_img = pygame.image.load('assets/dino_duck.jpg').convert()
            dino_duck_img.set_colorkey((255, 255, 255))

        jump_sound  = pygame.mixer.Sound('sound/te.wav') if os.path.exists('sound/te.wav') else None
        score_sound = pygame.mixer.Sound('sound/tick.wav') if os.path.exists('sound/tick.wav') else None

        day_sound = None
        if os.path.exists('sound/day.wav'):
            day_sound = pygame.mixer.Sound('sound/day.wav')
        elif os.path.exists('sound/day_night.wav'):
            day_sound = pygame.mixer.Sound('sound/day_night.wav')

        night_sound = None
        if os.path.exists('sound/night.wav'):
            night_sound = pygame.mixer.Sound('sound/night.wav')
        elif day_sound:
            night_sound = day_sound

        try:
            game_font = pygame.font.Font('04B_19.TTF', 32)
        except:
            game_font = pygame.font.SysFont('Arial', 32, bold=True)

    except Exception as e:
        print(f"Loi tai tai nguyen: {e}")
        sys.exit()

    dino_width, dino_height = dino_img.get_size()
    dino_duck_img = pygame.transform.scale(dino_duck_img, (dino_width, int(dino_height * 0.6)))
    dino_duck_width, dino_duck_height = dino_duck_img.get_size()
    tree_width, tree_height = tree_img.get_size()
    tree_img = pygame.transform.scale(tree_img, (tree_width, int(tree_height * 1.35)))
    tree_width, tree_height = tree_img.get_size()
    bird_width, bird_height = bird_img.get_size()
    bg_x     = 0
    bg_speed = 7

    dino_x      = 50
    dino_y_base = 360 - dino_height
    dino_y      = dino_y_base
    dino_y_vel  = 0
    gravity     = 0.6
    is_jumping  = False
    jump_count  = 0

    tree_x = 800
    tree_y = 360 - tree_height

    bird_x = 800 + random.randint(500, 1000)
    bird_y = 360 - dino_height - random.randint(40, 110)

    score       = 0
    game_active = True
    is_night    = False
    slow_until  = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if (event.type == pygame.KEYDOWN and
                event.key in [pygame.K_SPACE, pygame.K_UP]) or \
               (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
                if game_active:
                    # Double Jump (2 times)
                    if jump_count < 2 :
                        dino_y_vel = -13
                        is_jumping = True
                        jump_count += 1
                        if jump_sound:
                            jump_sound.play()
                else:
                    game_active = True
                    tree_x      = 800
                    bird_x      = 800 + random.randint(500, 1000)
                    bird_y      = 360 - dino_height - random.randint(40, 110)
                    score       = 0
                    bg_speed    = 7
                    dino_y      = dino_y_base
                    is_jumping  = False
                    jump_count  = 0
                    is_night    = False
                    slow_until  = 0
        keys = pygame.key.get_pressed()
        is_ducking = (keys[pygame.K_DOWN] or keys[pygame.K_s]) and not is_jumping

        if game_active:
            # Slow Motion Skill (Y key, 5s)
            if keys[pygame.K_y]:
                slow_until = pygame.time.get_ticks() + 5000
                
            current_time = pygame.time.get_ticks()
            is_slowed = current_time < slow_until
            effective_speed = max(2, bg_speed // 2) if is_slowed else bg_speed

            # Background Scroll
            bg_x -= effective_speed
            if bg_x <= -WIDTH:
                bg_x = 0

            # Jump Physics
            if (keys[pygame.K_DOWN] or keys[pygame.K_s]) and is_jumping:
                dino_y_vel += gravity * 2.5
            else:
                dino_y_vel += gravity
            dino_y     += dino_y_vel
            if dino_y >= dino_y_base:
                dino_y    = dino_y_base
                is_jumping = False
                jump_count = 0

            # Move Tree
            tree_x -= effective_speed
            if tree_x < -tree_width:
                tree_x  = WIDTH + random.randint(100, 400)
                score  += 1
                if score % 5 == 0 :
                    if score_sound:
                        score_sound.play()
                    bg_speed += 1

            # Move Bird
            bird_x -= (effective_speed + 1.5)
            if bird_x < -bird_width:
                bird_x = WIDTH + random.randint(300, 800)
                bird_y = 360 - dino_height - random.randint(40, 110)

            # Bird Wobble
            bird_wobble_x = math.sin(pygame.time.get_ticks() * 0.007) * 40
            bird_x_display = bird_x + bird_wobble_x

            bird_wobble_y = math.cos(pygame.time.get_ticks() * 0.005) * 30
            bird_y_display = bird_y + bird_wobble_y

            # Dino Duck image & hitbox
            if is_ducking:
                current_dino_img = dino_duck_img
                current_width, current_height = dino_duck_width, dino_duck_height
                dino_y_draw = 360 - current_height
            else:
                current_dino_img = dino_img
                current_width, current_height = dino_width, dino_height
                dino_y_draw = dino_y

            dino_rect = pygame.Rect(dino_x+10, dino_y_draw+10, current_width-20, current_height-20)
            tree_rect = pygame.Rect(tree_x+5,  tree_y+10, tree_width-10,  tree_height-10)
            bird_rect = pygame.Rect(bird_x_display+5,  bird_y_display+5,  bird_width-10,  bird_height-10)

            if dino_rect.colliderect(tree_rect) or dino_rect.colliderect(bird_rect):
                game_active = False
        else:
            is_ducking = False
            current_dino_img = dino_img
            dino_y_draw = dino_y

        # Day / Night audio switch
        is_night_now = (score // 10) % 2 == 1
        if game_active and is_night_now != is_night:
            is_night = is_night_now
            if is_night and night_sound:
                night_sound.play()
            elif not is_night and day_sound:
                day_sound.play()

        # Day / Night background
        if is_night:
            current_bg = bg_night
            score_color = (255, 255, 255)
        else:
            current_bg = bg_day
            score_color = (50, 50, 50)

        screen.blit(current_bg,   (bg_x,         0))
        screen.blit(current_bg,   (bg_x + WIDTH, 0))

        screen.blit(current_dino_img, (dino_x, dino_y_draw))
        screen.blit(tree_img, (tree_x, tree_y))
        screen.blit(bird_img, (bird_x_display, bird_y_display))

        # Render Score & Slow Motion HUD
        score_surf = game_font.render(f'Score: {int(score)}', True, score_color)
        screen.blit(score_surf, (10, 10))

        if game_active and pygame.time.get_ticks() < slow_until:
            rem_sec = math.ceil((slow_until - pygame.time.get_ticks()) / 1000)
            slow_surf = game_font.render(f'SLOW: {rem_sec}s', True, (255, 165, 0))
            screen.blit(slow_surf, (WIDTH - slow_surf.get_width() - 15, 10))

        # Game Over Screen
        if not game_active:
            go_surf = game_font.render('GAME OVER - Click de choi lai', True, (255, 0, 0))
            go_rect = go_surf.get_rect(center=(WIDTH/2, HEIGHT/2))
            screen.blit(go_surf, go_rect)

        pygame.display.update()
        clock.tick(60)
        await asyncio.sleep(0)

if __name__ == "__main__":
    asyncio.run(main())