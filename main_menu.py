import pygame
import sys
from theme_select import theme_select

pygame.init()

# Fullscreen
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
screen_width, screen_height = screen.get_size()

# Load assets
bg = pygame.image.load("assets/bg_pixel.png")
bg = pygame.transform.scale(bg, (screen_width, screen_height))

girl = pygame.image.load("assets/girl.png")
girl = pygame.transform.scale(girl, (600, 350))

# --- BUTTON ORIGINAL ---
btn_next_original = pygame.image.load("assets/button_next.png").convert_alpha()
btn_next_original = pygame.transform.scale(btn_next_original, (300, 120))

# Button pertama
btn_next = btn_next_original.copy()
btn_rect = btn_next.get_rect(center=(screen_width // 2 + 600, screen_height - 220))

# Fonts
font_title = pygame.font.Font("assets/Robot Reavers Italic.ttf", 180)
font_sub = pygame.font.Font("assets/Quicksand_Bold.otf", 50)


def main_menu(screen):
    screen_width, screen_height = screen.get_size()

    # Load tombol
    btn_next_original = pygame.image.load("assets/button_next.png").convert_alpha()
    btn_next_original = pygame.transform.scale(btn_next_original, (300, 120))

    btn_rect = btn_next_original.get_rect(center=(screen_width // 2 + 600, screen_height - 200))

    clicked = False

    # === AREA KLIK GIRL ===
    girl_rect = girl.get_rect(topleft=(50, screen_height - 380))

    # === DIALOG SYSTEM ===
    dialog_active = False
    dialog_parts = [
        "Hai, selamat datang! Ayo bermain sama aku!",
        "Klik tombol next di sebelah kanan ini ya"
    ]
    dialog_index = 0            # bagian dialog ke berapa
    type_index = 0              # huruf ke berapa yang sudah tampil
    dialog_text_shown = ""
    dialog_speed = 2
    dialog_counter = 0
    dialog_finished = False
    auto_delay = 0          # counter jeda sebelum lanjut dialog berikutnya
    auto_delay_limit = 50   # ~0.8 detik (sesuaikan)



    # Font untuk dialog
    dialog_font = pygame.font.Font("assets/AnonymousPro.ttf", 40)

    def draw_dialog_box():
        """Gambar balon dialog sederhana"""
        box_width = screen_width - 850
        box_height = 160
        box_x = 380
        box_y = screen_height - box_height - 100

        pygame.draw.rect(screen, (255, 255, 255), (box_x, box_y, box_width, box_height), border_radius=30)
        pygame.draw.rect(screen, (60, 60, 60), (box_x, box_y, box_width, box_height), 4, border_radius=30)

        # Tampilkan teks
        text_surface = dialog_font.render(dialog_text_shown, True, (0, 0, 0))
        screen.blit(text_surface, (box_x + 25, box_y + 50))


    while True:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit", None

            # --- Klik GIRL untuk munculkan dialog ---
            if event.type == pygame.MOUSEBUTTONDOWN:
                if girl_rect.collidepoint(event.pos):
                    dialog_active = True
                    dialog_text_shown = ""
                    dialog_index = 0
                    dialog_counter = 0

            # --- Klik tombol Next ---
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_rect.collidepoint(event.pos):
                    clicked = True

            if event.type == pygame.MOUSEBUTTONUP:
                if clicked and btn_rect.collidepoint(event.pos):
                    clicked = False

                    result = theme_select(screen)
                    if not isinstance(result, tuple) or len(result) != 2:
                        print("ERROR: theme_select() harus return (state, theme)")
                        return "quit", None

                    state, selected_theme = result

                    if state == "quit":
                        return "quit", None

                    if state == "rules":
                        return "rules", selected_theme

                clicked = False

        # -------- TYPEWRITER EFFECT + AUTO LANJUT --------
        if dialog_active:

            # Ketik per huruf
            if not dialog_finished:
                dialog_counter += 1
                if dialog_counter % dialog_speed == 0:
                    if type_index < len(dialog_parts[dialog_index]):
                        dialog_text_shown += dialog_parts[dialog_index][type_index]
                        type_index += 1
                    else:
                        dialog_finished = True
                        auto_delay = 0   # reset jeda
            else:
                # Sudah selesai mengetik → tunggu sebentar → auto lanjut
                auto_delay += 1
                if auto_delay >= auto_delay_limit:

                    if dialog_index < len(dialog_parts) - 1:
                        # lanjut ke bagian dialog berikutnya
                        dialog_index += 1
                        dialog_text_shown = ""
                        type_index = 0
                        dialog_counter = 0
                        dialog_finished = False
                        auto_delay = 0
                    else:
                        # semua dialog selesai → hilangkan dialog
                        dialog_active = False



        # ----------- ANIMASI TOMBOL NEXT -----------
        if btn_rect.collidepoint(mouse_pos):
            scale = 0.92 if clicked else 1.05
        else:
            scale = 1.0

        new_size = (int(300 * scale), int(120 * scale))
        btn_next_scaled = pygame.transform.scale(btn_next_original, new_size)
        btn_rect = btn_next_scaled.get_rect(center=btn_rect.center)

        # ----------- RENDER LAYAR -----------
        screen.blit(bg, (0, 0))
        screen.blit(girl, girl_rect.topleft)

        title = font_title.render("Ayo Bermain!", True, (46, 27, 91))
        screen.blit(title, (screen_width // 2 - title.get_width() // 2, 360))

        sub = font_sub.render("Game Literasi Micro:bit", True, (46, 27, 91))
        screen.blit(sub, (screen_width // 2 - sub.get_width() // 2, 520))

        screen.blit(btn_next_scaled, btn_rect)

        # --- Gambar dialog jika aktif ---
        if dialog_active:
            draw_dialog_box()

            # Jika sudah selesai mengetik & user klik
            if dialog_finished:
                if pygame.mouse.get_pressed()[0] and not girl_rect.collidepoint(mouse_pos):

                    # Masuk ke bagian dialog berikutnya
                    if dialog_index < len(dialog_parts) - 1:
                        dialog_index += 1
                        dialog_text_shown = ""
                        type_index = 0
                        dialog_counter = 0
                        dialog_finished = False
                    else:
                        # Dialog selesai total
                        dialog_active = False

        pygame.display.flip()
