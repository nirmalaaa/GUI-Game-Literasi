import pygame

def theme_select(screen):
    screen_width, screen_height = screen.get_size()

    selected_theme = "pixel"  # default

    theme_bg = {
        "pixel": "assets/bg_pixel.png",
        "classic": "assets/bg_classic.jpg",
        "space": "assets/bg_space.jpg",
        "mountain": "assets/bg_mountain.png",
    }

    dark_text_theme = ["pixel", "mountain"]

    # Load background awal
    current_bg = pygame.transform.scale(
        pygame.image.load(theme_bg[selected_theme]),
        (screen_width, screen_height)
    )

    # Load icons
    icons = {
        "pixel": pygame.transform.scale(pygame.image.load("assets/icon_pixel.png"), (550, 350)),
        "classic": pygame.transform.scale(pygame.image.load("assets/icon_classic.png"), (550, 350)),
        "space": pygame.transform.scale(pygame.image.load("assets/icon_space.png"), (550, 350)),
        "mountain": pygame.transform.scale(pygame.image.load("assets/icon_mountain.png"), (550, 350))
    }

    # Posisi tombol tema
    positions = {
        "pixel": (screen_width//2 - 630 + 150, 550),
        "classic": (screen_width//2 - 300 + 150, 550),
        "space": (screen_width//2 + 180 - 10, 550),
        "mountain": (screen_width//2 + 500 - 10, 550),
    }

    # Next button
    next_btn = pygame.Rect(screen_width//2 - 120, 800, 350, 100)

    # Fonts
    font_title = pygame.font.Font("assets/Robot Reavers Italic.ttf", 90)
    font_btn = pygame.font.Font("assets/Quicksand_Bold.otf", 25)

    # MAIN LOOP
    while True:
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit", None

            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_click = True

        # Update background
        current_bg = pygame.transform.scale(
            pygame.image.load(theme_bg[selected_theme]),
            (screen_width, screen_height)
        )

        # Text color
        text_color = (20, 30, 60) if selected_theme in dark_text_theme else (255, 255, 255)

        # Draw background
        screen.blit(current_bg, (0, 0))

        # Title
        title = font_title.render("Pilih Tema Kalian", True, text_color)
        screen.blit(title, (screen_width//2 - title.get_width()//2, 250))

        # Draw icons with hover effect
        for key, img in icons.items():
            x, y = positions[key]

            # Check hover
            is_hover = pygame.Rect(img.get_rect(center=(x, y))).collidepoint(mouse_pos)

            # Zoom effect
            scale = 1.15 if is_hover else 1.0
            new_size = (int(img.get_width() * scale), int(img.get_height() * scale))
            img_zoom = pygame.transform.smoothscale(img, new_size)

            icon_rect = img_zoom.get_rect(center=(x, y))
            screen.blit(img_zoom, icon_rect)

            # If clicked → select theme
            if mouse_click and icon_rect.collidepoint(mouse_pos):
                selected_theme = key

            # If click icon → change theme
            if mouse_click and icon_rect.collidepoint(mouse_pos):
                selected_theme = key

        # Draw next button
        pygame.draw.rect(screen, (0, 0, 0), next_btn, border_radius=15)
        next_text = font_btn.render("Next", True, (255, 255, 255))
        screen.blit(next_text, (next_btn.centerx - next_text.get_width()//2,
                                next_btn.centery - next_text.get_height()//2))

        # ⬇⬇⬇ FIX PALING PENTING ⬇⬇⬇
        if mouse_click and next_btn.collidepoint(mouse_pos):
            return "rules", selected_theme   # <<< INI YANG DIPERBAIKI, DIJAMIN KE RULES!!!

        pygame.display.flip()
