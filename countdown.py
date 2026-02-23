import pygame
import time

def countdown_page(screen, theme):
    screen_width, screen_height = screen.get_size()

    # Background mapping
    bg_paths = {
        "pixel": "assets/bg_pixel.png",
        "classic": "assets/bg_classic.jpg",
        "space": "assets/bg_space.jpg",
        "mountain": "assets/bg_mountain.png"
    }
    bg = pygame.image.load(bg_paths.get(theme, "assets/bg_pixel.png"))
    bg = pygame.transform.scale(bg, (screen_width, screen_height))

    # Theme accent
    theme_colors = {
        "pixel": (255, 214, 0),
        "classic": (50, 180, 255),
        "space": (180, 80, 255),
        "mountain": (255, 120, 40)
    }
    accent_color = theme_colors.get(theme, (255, 214, 0))

    # Fonts
    font = pygame.font.Font("assets/Quicksand_Bold.otf", 130)
    font_start = pygame.font.Font("assets/Quicksand_Bold.otf", 110)

    countdown_numbers = ["3", "2", "1", "START!"]

    panel_height = 200
    panel_rect = pygame.Rect(0, screen_height//2 - panel_height//2, screen_width, panel_height)

    for num in countdown_numbers:
        start_time = time.time()
        duration = 1.2
        while True:
            elapsed = time.time() - start_time
            if elapsed > duration:
                break

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"

            screen.blit(bg, (0, 0))

            # Fade alpha panel
            alpha = int(min(180, max(0, (elapsed if elapsed < duration/2 else duration - elapsed) * 2 * 180)))
            panel = pygame.Surface((screen_width, panel_height), pygame.SRCALPHA)
            panel.fill((0, 0, 0, alpha))  # semi-transparent black
            # Simulasi blur / glass
            blur_overlay = pygame.Surface((screen_width, panel_height), pygame.SRCALPHA)
            blur_overlay.fill((255, 255, 255, 15))
            panel.blit(blur_overlay, (0, 0))
            # Outline
            pygame.draw.rect(panel, accent_color + (alpha,), panel.get_rect(), 4, border_radius=50)
            screen.blit(panel, panel_rect.topleft)

            # Pilih font
            base_font = font_start if num == "START!" else font
            txt = base_font.render(num, True, (255, 255, 255))

            # Glow effect
            glow = base_font.render(num, True, (255, 255, 255))
            glow = pygame.transform.scale(glow, (int(txt.get_width()*1.2), int(txt.get_height()*1.2)))
            glow.set_alpha(80)
            screen.blit(glow, glow.get_rect(center=panel_rect.center))

            # Scale pop effect untuk START!
            scale = 1.0
            if num == "START!":
                scale += min(0.2, elapsed*0.2)
            zoom = pygame.transform.scale(txt, (int(txt.get_width()*scale), int(txt.get_height()*scale)))

            # Draw text
            screen.blit(zoom, zoom.get_rect(center=panel_rect.center))

            pygame.display.flip()
            pygame.time.delay(16)  # ~60 fps

    return "game"
