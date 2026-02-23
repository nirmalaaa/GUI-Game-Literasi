# tutorial.py - Tutorial dengan UI mirip game_page.py
import pygame
import time
import math
import os

# Import ml_gesture module
try:
    from ml_gesture import predict_gesture, start_gesture_detection, is_connected, is_recording
    GESTURE_AVAILABLE = True
except Exception as e:
    print(f"⚠️  Gesture module not available: {e}")
    GESTURE_AVAILABLE = False
    
    def predict_gesture():
        return None
    def start_gesture_detection():
        return False
    def is_connected():
        return False
    def is_recording():
        return False


# ---------- Tutorial Questions ----------
TUTORIAL_QUESTIONS = [
    {
        "story": "🎮 Selamat datang di Game Kuis Pintar!\n"
                 "Kamu akan membaca cerita pendek, lalu menjawab pertanyaan dengan memilih A, B, atau C.\n",
        "question": "Bagaimana cara memilih jawaban?",
        "options": {
            "A": "Tombol micro:bit ✓",
            "B": "Klik mouse",
            "C": "Keduanya benar"
        },
        "answer": "A"
    },
    {
        "story": "🎯 Cara menggunakan Gesture (jika micro:bit terhubung):\n\n"
                 "• KIRI = Pilihan A\n"
                 "• KANAN = Pilihan B\n"
                 "• ATAS = Pilihan C\n\n"
                 "Gesture akan otomatis terdeteksi!",
        "question": "Gesture apa untuk memilih opsi B?",
        "options": {
            "A": "Kiri",
            "B": "Kanan ✓",
            "C": "Atas"
        },
        "answer": "B"
    },
    {
        "story": "📊 Sistem Poin:\n\n"
                 "• Jawaban BENAR = +10 poin\n"
                 "• Total soal = 15 (dipilih random)\n\n"
                 "Tekan SPACE atau tombol A di micro:bit untuk mulai soal.",
        "question": "Berapa poin untuk jawaban benar?",
        "options": {
            "A": "5 poin",
            "B": "10 poin ✓",
            "C": "15 poin"
        },
        "answer": "B"
    },
    {
        "story": "✨ Tips Bermain:\n\n"
                 "• Baca cerita dengan teliti\n"
                 "• Perhatikan petunjuk di layar\n"
                 "• Jika micro:bit berkedip = gesture aktif!\n\n"
                 "Selamat bermain!",
        "question": "Siap untuk memulai game?",
        "options": {
            "A": "Belum siap",
            "B": "Masih ragu",
            "C": "SIAP! 🚀"
        },
        "answer": "C"
    }
]


# ---------- Text drawing helper ----------
def draw_text(surface, text, font, color, rect, padding=20, line_spacing=6):
    """Draw multiline text inside rect with word wrap."""
    words = text.split(' ')
    space = font.size(' ')[0]
    x, y = rect.topleft
    x += padding
    y += padding
    max_width = rect.width - padding * 2
    
    for word in words:
        word_surface = font.render(word, True, color)
        word_width, word_height = word_surface.get_size()
        if x + word_width >= rect.left + max_width:
            x = rect.left + padding
            y += word_height + line_spacing
        surface.blit(word_surface, (x, y))
        x += word_width + space
    return y


# ---------- Tutorial Page Function ----------
def tutorial_page(screen, theme="pixel"):
    """
    Tutorial interaktif dengan UI mirip game_page.
    Returns:
      - "quit" -> user closed
      - "menu" -> user pressed escape
      - "countdown" -> tutorial selesai, siap main game
    """
    pygame.event.clear()
    screen_width, screen_height = screen.get_size()
    
    # ===== START GESTURE DETECTION =====
    gesture_enabled = False
    if GESTURE_AVAILABLE:
        print("\n" + "="*60)
        print("🎮 STARTING GESTURE DETECTION (TUTORIAL)")
        print("="*60)
        gesture_enabled = start_gesture_detection()
        if gesture_enabled:
            print("✅ GESTURE READY")
        else:
            print("⚠️  Gesture failed - Using mouse/keyboard only")
        print("="*60 + "\n")
    
    # Load background (sama seperti game_page)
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
    
    # Fonts (sama seperti game_page)
    def load_font(path, size):
        try:
            if path and os.path.exists(path):
                return pygame.font.Font(path, size)
        except Exception:
            pass
        return pygame.font.SysFont(None, size)
    
    FONT_PATH = "assets/Quicksand_Bold.otf"
    font_question = load_font(FONT_PATH, 32)
    font_option = load_font(FONT_PATH, 44)
    font_result = load_font(FONT_PATH, 60)
    font_status = load_font(FONT_PATH, 24)
    font_instr = load_font(FONT_PATH, 28)
    font_ready = load_font(FONT_PATH, 72)
    
    # Option card layout (sama seperti game_page)
    box_width, box_height, gap = 480, 220, 60
    total_width = (box_width * 3) + (gap * 2)
    start_x = max(40, (screen_width - total_width) // 2)
    y_pos = screen_height - box_height - 80
    option_boxes = {
        "A": pygame.Rect(start_x, y_pos, box_width, box_height),
        "B": pygame.Rect(start_x + box_width + gap, y_pos, box_width, box_height),
        "C": pygame.Rect(start_x + 2 * (box_width + gap), y_pos, box_width, box_height)
    }
    card_colors = {"A": (255, 190, 0), "B": (255, 110, 110), "C": (60, 160, 90)}
    
    hover_scale = {"A": 0.0, "B": 0.0, "C": 0.0}
    clock = pygame.time.Clock()
    
    # Tutorial state
    current_tutorial = 0
    answered = False
    selected_option = None
    answer_time = 0.0
    waiting_for_start = False  # untuk state "tekan space"
    show_ready_button = False  # tombol "Are You Ready?"
    ready_button_hover = False
    
    # Ready button rect - DIPERBAIKI AGAR BENAR-BENAR DI TENGAH
    ready_btn_rect = pygame.Rect(
        screen_width // 2 - 325,
        screen_height // 2 - 100,
        650,
        200
    )
    
    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        current_time = time.time()
        mouse_pos = pygame.mouse.get_pos()
        
        # Background
        if bg:
            screen.blit(bg, (0, 0))
        else:
            screen.fill((18, 22, 30))
        
        # ========== SHOW READY BUTTON (setelah tutorial selesai) ==========
        if show_ready_button:
            # Overlay gelap
            overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            
            # Title
            ready_text = font_ready.render("Tutorial Selesai! 🎉", True, (255, 215, 0))
            ready_rect = ready_text.get_rect(center=(screen_width // 2, screen_height // 2 - 200))
            screen.blit(ready_text, ready_rect)
            
            # Ready button
            ready_button_hover = ready_btn_rect.collidepoint(mouse_pos)
            btn_color = (100, 200, 100) if ready_button_hover else (60, 180, 60)
            
            # Shadow
            shadow_rect = ready_btn_rect.copy()
            shadow_rect.move_ip(8, 8)
            pygame.draw.rect(screen, (0, 0, 0, 140), shadow_rect, border_radius=25)
            
            # Button
            pygame.draw.rect(screen, btn_color, ready_btn_rect, border_radius=50)
            pygame.draw.rect(screen, (255, 255, 255, 200), ready_btn_rect, 4, border_radius=50)
            
            # Button text
            btn_text = font_result.render("ARE YOU READY? 🚀", True, (255, 255, 255))
            btn_text_rect = btn_text.get_rect(center=ready_btn_rect.center)
            screen.blit(btn_text, btn_text_rect)
            
            # Instruction
            esc_text = font_instr.render("Tekan ESC untuk kembali ke menu", True, (200, 200, 200))
            esc_rect = esc_text.get_rect(center=(screen_width // 2, screen_height // 2 + 200))
            screen.blit(esc_text, esc_rect)
            
            # Events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "menu"
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if ready_btn_rect.collidepoint(event.pos):
                        return "countdown"  # Langsung ke countdown → game
            
            pygame.display.flip()
            continue
        
        # ========== NORMAL TUTORIAL FLOW ==========
        
        # Connection status (jika gesture enabled)
        if gesture_enabled:
            conn_text = "🟢 Connected" if is_connected() else "🔴 Disconnected"
            rec_text = " | 🔴 Recording..." if is_recording() else ""
            status_surf = font_status.render(conn_text + rec_text, True, (255, 255, 255))
            screen.blit(status_surf, (20, 20))
        
        # Progress indicator
        progress_text = font_status.render(
            f"📚 Tutorial: {current_tutorial + 1}/{len(TUTORIAL_QUESTIONS)}", 
            True, (255, 215, 0)
        )
        screen.blit(progress_text, (screen_width - progress_text.get_width() - 30, 30))
        
        # Panel Soal (sama seperti game_page)
        panel_rect = pygame.Rect(60, 90, screen_width - 120, 320)
        panel_surf = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (0, 0, 0, 200), panel_surf.get_rect(), border_radius=25)
        screen.blit(panel_surf, (panel_rect.x, panel_rect.y))
        
        # Get current question
        qdata = TUTORIAL_QUESTIONS[current_tutorial]
        question_story = qdata.get("story", "")
        question_text = qdata.get("question", "")
        options = qdata.get("options", {})
        correct_answer = qdata.get("answer", None)
        
        # Draw story + question
        draw_text(screen, question_story + "\n\n" + question_text, font_question, (245, 245, 245),
                  panel_rect, padding=25, line_spacing=6)
        
        # ========== GESTURE CAPTURE ==========
        if gesture_enabled and not waiting_for_start and not answered:
            gesture = predict_gesture()
            
            if gesture:
                gesture_to_label = {"left": "A", "right": "B", "up": "C"}
                
                if gesture in gesture_to_label:
                    label = gesture_to_label[gesture]
                elif gesture in ["A", "B", "C"]:
                    label = gesture
                else:
                    label = None
                
                if label:
                    selected_option = label
                    answered = True
                    answer_time = current_time
                    print(f"✅ TUTORIAL: Gesture {gesture} → {label}\n")
        
        # ========== EVENTS ==========
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                
                # Space = mulai jawab (jika waiting_for_start)
                if event.key == pygame.K_SPACE and waiting_for_start:
                    waiting_for_start = False
                
                # Mouse click untuk pilih jawaban
            if event.type == pygame.MOUSEBUTTONDOWN and not waiting_for_start and not answered:
                for key, rect in option_boxes.items():
                    if rect.collidepoint(event.pos):
                        selected_option = key
                        answered = True
                        answer_time = time.time()
                        print(f"🖱️  TUTORIAL: Mouse click → {key}")
        
        # ========== DRAW OPTIONS (cards) ==========
        for key, rect in option_boxes.items():
            # Hover animation
            if rect.collidepoint(mouse_pos):
                hover_scale[key] = min(1.0, hover_scale[key] + 0.12)
            else:
                hover_scale[key] = max(0.0, hover_scale[key] - 0.12)
            
            scale = 1.0 + hover_scale[key] * 0.06
            scaled_rect = pygame.Rect(
                rect.centerx - int(rect.width * scale) // 2,
                rect.centery - int(rect.height * scale) // 2,
                int(rect.width * scale),
                int(rect.height * scale)
            )
            
            # Glow effect
            if selected_option == key and answered:
                glow_alpha = 200
            elif is_recording() and gesture_enabled:
                glow_alpha = int(100 + 80 * math.sin(time.time() * 10))
            else:
                glow_alpha = int(80 * hover_scale[key])
            
            if glow_alpha > 0:
                glow_rect = scaled_rect.inflate(30, 30)
                glow_surf = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
                pygame.draw.rect(glow_surf, (50, 180, 255, glow_alpha), glow_surf.get_rect(), border_radius=40)
                screen.blit(glow_surf, glow_rect)
            
            # Shadow
            shadow_rect = scaled_rect.copy()
            shadow_rect.move_ip(6, 6)
            pygame.draw.rect(screen, (0, 0, 0, 140), shadow_rect, border_radius=30)
            
            # Card
            pygame.draw.rect(screen, card_colors[key], scaled_rect, border_radius=30)
            
            # Draw option text
            opt_text = options.get(key, "")
            inner_rect = pygame.Rect(
                scaled_rect.x + 25,
                scaled_rect.y + 25,
                scaled_rect.width - 50,
                scaled_rect.height - 50
            )
            combined_text = f"{key}. {opt_text}"
            
            def draw_text_center(surface, text, font, color, rect, line_spacing=6):
                words = text.split(" ")
                lines = []
                current = ""
                
                for w in words:
                    test = current + w + " "
                    if font.size(test)[0] <= rect.width:
                        current = test
                    else:
                        lines.append(current)
                        current = w + " "
                lines.append(current)
                
                total_height = len(lines) * (font.get_height() + line_spacing)
                y = rect.y + (rect.height - total_height) // 2
                
                for line in lines:
                    surf = font.render(line.strip(), True, color)
                    x = rect.x + (rect.width - surf.get_width()) // 2
                    surface.blit(surf, (x, y))
                    y += font.get_height() + line_spacing
            
            draw_text_center(screen, combined_text, font_option, (255, 255, 255), inner_rect, line_spacing=4)
        
        # ========== INSTRUCTION PANEL ==========
        if waiting_for_start:
            instr_text = "Tekan SPACE untuk mulai menjawab"
        elif not answered:
            if gesture_enabled:
                instr_text = "Gesture: KIRI=A, KANAN=B, ATAS=C"
            else:
                instr_text = "Klik jawaban"
        else:
            instr_text = "Jawaban dikonfirmasi..."
        
        instr_surf = font_instr.render(instr_text, True, (255, 230, 120))
        instr_rect = instr_surf.get_rect(center=(screen_width // 2, screen_height - 460))
        panel_i = pygame.Surface((instr_rect.width + 40, instr_rect.height + 18), pygame.SRCALPHA)
        pygame.draw.rect(panel_i, (0, 0, 0, 160), panel_i.get_rect(), border_radius=12)
        screen.blit(panel_i, (instr_rect.x - 20, instr_rect.y - 9))
        screen.blit(instr_surf, instr_rect)
        
        # ========== ANSWER FEEDBACK & ADVANCE ==========
        if answered:
            is_correct = (selected_option == correct_answer)
            result_text = "Benar! 🎉" if is_correct else "Coba lagi! 💪"
            color = (70, 200, 120) if is_correct else (255, 150, 0)
            res_surf = font_result.render(result_text, True, color)
            
            if selected_option in option_boxes:
                sel_rect = option_boxes[selected_option]
                x_pos = sel_rect.centerx - res_surf.get_width() // 2
                y_pos = sel_rect.top - 80
            else:
                x_pos = (screen_width - res_surf.get_width()) // 2
                y_pos = 150
            
            screen.blit(res_surf, (x_pos, y_pos))
            
            # Auto-advance setelah delay
            if time.time() - answer_time >= 1.8:
                if current_tutorial < len(TUTORIAL_QUESTIONS) - 1:
                    # Lanjut ke tutorial berikutnya
                    current_tutorial += 1
                    answered = False
                    selected_option = None
                    answer_time = 0.0
                    waiting_for_start = False
                else:
                    # Tutorial selesai → show ready button
                    show_ready_button = True
        
        pygame.display.flip()
    
    return "menu"