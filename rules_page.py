# rules_page.py - Halaman aturan permainan (return "tutorial")
import pygame
import os

def rules_page(screen, theme="pixel"):
    """
    Menampilkan halaman aturan permainan.
    Returns:
      - "quit" -> user closed window
      - "menu" -> user pressed escape
      - "tutorial" -> user pressed space/next button (lanjut ke tutorial)
    """
    screen_width, screen_height = screen.get_size()
    
    # Load background sesuai theme
    bg_paths = {
        "pixel": "assets/bg_pixel.png",
        "classic": "assets/bg_classic.jpg",
        "space": "assets/bg_space.jpg",
        "mountain": "assets/bg_mountain.png"
    }
    
    bg = None
    bg_path = bg_paths.get(theme, None)
    if bg_path and os.path.exists(bg_path):
        try:
            bg = pygame.image.load(bg_path)
            bg = pygame.transform.scale(bg, (screen_width, screen_height))
        except Exception:
            bg = None
    
    # Load fonts
    try:
        font_title = pygame.font.Font("assets/Quicksand_Bold.otf", 80)
        font_rule = pygame.font.Font("assets/Quicksand_Bold.otf", 36)
        font_button = pygame.font.Font("assets/Quicksand_Bold.otf", 48)
        font_hint = pygame.font.Font("assets/Quicksand_Bold.otf", 28)
    except:
        font_title = pygame.font.SysFont("arial", 80, bold=True)
        font_rule = pygame.font.SysFont("arial", 36)
        font_button = pygame.font.SysFont("arial", 48, bold=True)
        font_hint = pygame.font.SysFont("arial", 28)
    
    # Rules content
    rules = [
        "📖 Aturan Permainan:",
        "",
        "1️⃣  Kamu akan mendapat 15 soal cerita random",
        "2️⃣  Baca cerita dengan teliti",
        "3️⃣  Pilih jawaban A, B, atau C",
        "4️⃣  Jawaban benar = 10 poin",
        "5️⃣  Gunakan micro:bit untuk gesture:",
        "     • KIRI = Pilihan A",
        "     • KANAN = Pilihan B",
        "     • ATAS = Pilihan C",
        "",
        "💡 Tips: Kamu juga bisa pakai mouse!"
    ]
    
    # Button untuk next (ke tutorial)
    button_width, button_height = 400, 80
    button_rect = pygame.Rect(
        screen_width // 2 - button_width // 2,
        screen_height - 150,
        button_width,
        button_height
    )
    
    clock = pygame.time.Clock()
    running = True
    button_hover = False
    
    while running:
        mouse_pos = pygame.mouse.get_pos()
        button_hover = button_rect.collidepoint(mouse_pos)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if event.key == pygame.K_SPACE:
                    return "tutorial"  # Langsung ke tutorial
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect.collidepoint(event.pos):
                    return "tutorial"  # Langsung ke tutorial
        
        # Draw background
        if bg:
            screen.blit(bg, (0, 0))
        else:
            screen.fill((20, 25, 35))
        
        # Semi-transparent overlay
        overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        screen.blit(overlay, (0, 0))
        
        # Title
        title_surf = font_title.render("ATURAN MAIN", True, (255, 215, 0))
        title_rect = title_surf.get_rect(center=(screen_width // 2, 100))
        
        # Title shadow
        title_shadow = font_title.render("ATURAN MAIN", True, (0, 0, 0))
        shadow_rect = title_shadow.get_rect(center=(screen_width // 2 + 4, 104))
        screen.blit(title_shadow, shadow_rect)
        screen.blit(title_surf, title_rect)
        
        # Rules panel
        panel_width = screen_width - 200
        panel_height = 600
        panel_x = 100
        panel_y = 200
        
        panel_surf = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (30, 30, 40, 230), panel_surf.get_rect(), border_radius=30)
        pygame.draw.rect(panel_surf, (255, 215, 0, 180), panel_surf.get_rect(), 4, border_radius=30)
        screen.blit(panel_surf, (panel_x, panel_y))
        
        # Draw rules text
        y_offset = panel_y + 40
        for rule in rules:
            rule_surf = font_rule.render(rule, True, (255, 255, 255))
            screen.blit(rule_surf, (panel_x + 50, y_offset))
            y_offset += 45
        
        # Next button (ke tutorial)
        btn_color = (100, 200, 100) if button_hover else (60, 180, 60)
        
        # Button shadow
        shadow_btn = button_rect.copy()
        shadow_btn.move_ip(6, 6)
        pygame.draw.rect(screen, (0, 0, 0, 150), shadow_btn, border_radius=20)
        
        # Button main
        pygame.draw.rect(screen, btn_color, button_rect, border_radius=20)
        pygame.draw.rect(screen, (255, 255, 255, 200), button_rect, 4, border_radius=20)
        
        # Button text
        btn_text = font_button.render("Mulai Tutorial 📚", True, (255, 255, 255))
        btn_text_rect = btn_text.get_rect(center=button_rect.center)
        screen.blit(btn_text, btn_text_rect)
        
        # Hint text
        hint_surf = font_hint.render("Tekan SPACE atau klik tombol", True, (200, 200, 255))
        hint_rect = hint_surf.get_rect(center=(screen_width // 2, button_rect.bottom + 40))
        screen.blit(hint_surf, hint_rect)
        
        # ESC hint
        esc_surf = font_hint.render("ESC = Kembali ke menu", True, (150, 150, 150))
        esc_rect = esc_surf.get_rect(center=(screen_width // 2, 30))
        screen.blit(esc_surf, esc_rect)
        
        pygame.display.flip()
        clock.tick(60)
    
    return "menu"