# import pygame

# def draw_glass_panel(screen, rect, alpha=120, border_radius=30):
#     """Panel kaca lembut dengan outline tipis putih semi-transparan"""
#     glass = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
#     pygame.draw.rect(glass, (255, 255, 255, alpha), glass.get_rect(), border_radius=border_radius)
#     pygame.draw.rect(glass, (255, 255, 255, 150), glass.get_rect(), width=2, border_radius=border_radius)
#     screen.blit(glass, (rect.x, rect.y))


# def modern_button(screen, rect, text, font, text_color, base_color, accent_color, mouse_pos):
#     """Button minimalis dengan hover effect tipis"""
#     is_hover = rect.collidepoint(mouse_pos)
#     color = tuple(min(255, c + 20) for c in base_color[:3]) if is_hover else base_color[:3]

#     # Button background
#     button_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
#     pygame.draw.rect(button_surf, color, button_surf.get_rect(), border_radius=20)
#     pygame.draw.rect(button_surf, accent_color + (150,), button_surf.get_rect(), width=2, border_radius=20)
#     screen.blit(button_surf, (rect.x, rect.y))

#     # Text
#     txt = font.render(text, True, text_color)
#     screen.blit(txt, (rect.centerx - txt.get_width()//2, rect.centery - txt.get_height()//2))


# def result_screen(screen, theme, final_score):
#     screen_width, screen_height = screen.get_size()

#     # Background mapping
#     bg_paths = {
#         "pixel": "assets/bg_pixel.png",
#         "classic": "assets/bg_classic.jpg",
#         "space": "assets/bg_space.jpg",
#         "mountain": "assets/bg_mountain.png"
#     }
#     bg = pygame.image.load(bg_paths.get(theme, "assets/bg_pixel.png"))
#     bg = pygame.transform.scale(bg, (screen_width, screen_height))

#     # Text color
#     dark_bg_theme = ["pixel", "mountain"]
#     text_color = (0, 0, 0) if theme in dark_bg_theme else (255, 255, 255)

#     # Fonts lebih proporsional
#     font_title = pygame.font.Font("assets/Quicksand_Bold.otf", 55)
#     font_score = pygame.font.Font("assets/Quicksand_Bold.otf", 45)
#     font_btn = pygame.font.Font("assets/Quicksand_Bold.otf", 35)

#     # Panel glass (lebih ramping, lebih modern)
#     panel_rect = pygame.Rect(screen_width//2 - 450, 140, 900, 400)

#     # Buttons lebih tipis
#     btn_width, btn_height = 250, 80
#     spacing = 30
#     play_again_btn = pygame.Rect(screen_width//2 - btn_width - spacing//2, screen_height - 180, btn_width, btn_height)
#     menu_btn = pygame.Rect(screen_width//2 + spacing//2, screen_height - 180, btn_width, btn_height)

#     accent_color = (50, 180, 255)
#     base_btn_color = (35, 35, 35)

#     clock = pygame.time.Clock()
#     while True:
#         mouse_pos = pygame.mouse.get_pos()
#         for event in pygame.event.get():
#             if event.type == pygame.QUIT:
#                 return "quit"
#             if event.type == pygame.MOUSEBUTTONDOWN:
#                 if play_again_btn.collidepoint(event.pos):
#                     return "play_again"
#                 if menu_btn.collidepoint(event.pos):
#                     return "menu"

#         screen.blit(bg, (0, 0))

#         # Overlay lembut
#         overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
#         overlay.fill((0, 0, 0, 60))
#         screen.blit(overlay, (0, 0))

#         # Glass panel
#         draw_glass_panel(screen, panel_rect, alpha=100)

#         # Title
#         title = font_title.render("🎉 Permainan Selesai! 🎉", True, text_color)
#         screen.blit(title, (screen_width//2 - title.get_width()//2, panel_rect.y + 40))

#         # Score
#         score_text = font_score.render(f"Score Kamu: {final_score}", True, text_color)
#         screen.blit(score_text, (screen_width//2 - score_text.get_width()//2, panel_rect.y + 180))

#         # Buttons
#         modern_button(screen, play_again_btn, "Main Lagi", font_btn, text_color, base_btn_color, accent_color, mouse_pos)
#         modern_button(screen, menu_btn, "Menu Utama", font_btn, text_color, base_btn_color, accent_color, mouse_pos)

#         pygame.display.flip()
#         clock.tick(60)

import pygame

def draw_glass_panel(screen, rect, alpha=120, border_radius=35):
    """Panel kaca lembut dengan glow tipis"""
    glass = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)

    # Panel utama
    pygame.draw.rect(glass, (255, 255, 255, alpha),
                     glass.get_rect(), border_radius=border_radius)

    # Outline lembut (lebih glowing)
    pygame.draw.rect(glass, (255, 255, 255, 180),
                     glass.get_rect(), width=2, border_radius=border_radius)

    screen.blit(glass, (rect.x, rect.y))


def modern_button(screen, rect, text, font, mouse_pos, is_dark=False):
    """Button hitam modern dengan hover biru neon tipis"""
    base_color = (20, 20, 20)
    hover_color = (40, 40, 40)
    border_color = (80, 180, 255)

    is_hover = rect.collidepoint(mouse_pos)

    # BG
    btn_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    bg_color = hover_color if is_hover else base_color
    pygame.draw.rect(btn_surf, bg_color, btn_surf.get_rect(), border_radius=22)

    # Border glowing
    alpha = 180 if is_hover else 100
    pygame.draw.rect(btn_surf, (*border_color, alpha),
                     btn_surf.get_rect(), width=3, border_radius=22)

    screen.blit(btn_surf, (rect.x, rect.y))

    # Text putih
    txt = font.render(text, True, (255, 255, 255))
    screen.blit(txt, (rect.centerx - txt.get_width()//2,
                      rect.centery - txt.get_height()//2))


def result_screen(screen, theme, final_score):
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

    # Tema gelap → pakai warna putih
    light_text = (255, 255, 255)

    # Fonts
    font_title = pygame.font.Font("assets/Quicksand_Bold.otf", 62)
    font_score = pygame.font.Font("assets/Quicksand_Bold.otf", 48)
    font_btn = pygame.font.Font("assets/Quicksand_Bold.otf", 36)

    # Panel kaca
    panel_rect = pygame.Rect(screen_width//2 - 400, 150, 800, 380)

    # Buttons (hitam)
    btn_width, btn_height = 300, 85
    spacing = 40
    play_again_btn = pygame.Rect(screen_width//2 - btn_width - spacing//2,
                                 screen_height - 200,
                                 btn_width, btn_height)

    menu_btn = pygame.Rect(screen_width//2 + spacing//2,
                            screen_height - 200,
                            btn_width, btn_height)

    clock = pygame.time.Clock()

    while True:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if play_again_btn.collidepoint(event.pos):
                    return "play_again"
                if menu_btn.collidepoint(event.pos):
                    return "menu"

        # BG
        screen.blit(bg, (0, 0))

        # Overlay gelap
        overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 70))
        screen.blit(overlay, (0, 0))

        # Panel kaca
        draw_glass_panel(screen, panel_rect, alpha=120)

        # Title
        title = font_title.render("🎉 Permainan Selesai! 🎉", True, light_text)
        screen.blit(title, (screen_width//2 - title.get_width()//2,
                            panel_rect.y + 40))

        # Score
        score_text = font_score.render(f"Skor Kamu: {final_score}", True, light_text)
        screen.blit(score_text, (screen_width//2 - score_text.get_width()//2,
                                 panel_rect.y + 190))

        # Buttons Hitam
        modern_button(screen, play_again_btn, "Main Lagi", font_btn, mouse_pos)
        modern_button(screen, menu_btn, "Menu Utama", font_btn, mouse_pos)

        pygame.display.flip()
        clock.tick(60)
