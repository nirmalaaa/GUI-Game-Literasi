# game_page.py - MATCHED WITH TUTORIAL.PY
import os
import json
import random
import time
import pygame
import math

# Import ml_gesture module
try:
    from ml_gesture import predict_gesture, start_gesture_detection, is_connected, is_recording
    GESTURE_AVAILABLE = True
except Exception as e:
    print(f"⚠️  Gesture module not available: {e}")
    GESTURE_AVAILABLE = False
    
    # Fallback dummy functions
    def predict_gesture():
        return None
    def start_gesture_detection():
        return False
    def is_connected():
        return False
    def is_recording():
        return False


# ---------- Questions loader ----------
def load_questions_from_json():
    path = "questions.json"
    
    # Jika file tidak ada, buat dengan questions default
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            # Buat 100 soal dummy untuk demo
            all_questions = []
            for i in range(100):
                question_num = i + 1
                all_questions.append({
                    "story": f"Ini adalah cerita contoh untuk soal nomor {question_num}. Cerita ini berisi narasi yang menarik untuk dibaca.",
                    "question": f"Ini adalah pertanyaan untuk soal nomor {question_num}?",
                    "options": {"A": f"Pilihan A soal {question_num}", 
                               "B": f"Pilihan B soal {question_num}", 
                               "C": f"Pilihan C soal {question_num}"},
                    "answer": random.choice(["A", "B", "C"])
                })
            json.dump(all_questions, f, indent=2, ensure_ascii=False)
    
    with open(path, "r", encoding="utf-8") as f:
        all_questions = json.load(f)

    # Pilih 15 soal random (gacha)
    if len(all_questions) >= 15:
        selected_questions = random.sample(all_questions, 15)
    else:
        selected_questions = all_questions.copy()
    
    # Acak urutan soal
    random.shuffle(selected_questions)
    
    # Process each selected question
    fixed_questions = []
    for q in selected_questions:
        # --- 1. Jika format sudah sesuai ---
        if "question" in q and "options" in q:
            # Shuffle options
            items = list(q["options"].items())
            random.shuffle(items)
            labels = ["A", "B", "C"]
            new_options = {}
            new_answer = None
            for i, (old_label, text) in enumerate(items):
                new_label = labels[i]
                new_options[new_label] = text
                if old_label == q["answer"]:
                    new_answer = new_label
            
            q2 = q.copy()
            q2["options"] = new_options
            q2["answer"] = new_answer
            fixed_questions.append(q2)
            continue

        # --- 2. Jika format seperti dataset kamu ---
        if "pertanyaan" in q and "pilihan" in q:
            # ubah ABC ke abc
            opsi_baru = {}
            for k, v in q["pilihan"].items():
                opsi_baru[k.lower()] = v

            new_q = {
                "question": q["pertanyaan"],
                "options": opsi_baru,
                "answer": q["jawaban"].lower()
            }
            
            # Shuffle options
            items = list(new_q["options"].items())
            random.shuffle(items)
            labels = ["A", "B", "C"]
            new_options = {}
            new_answer = None
            for i, (old_label, text) in enumerate(items):
                new_label = labels[i]
                new_options[new_label] = text
                if old_label == new_q["answer"]:
                    new_answer = new_label
            
            new_q["options"] = new_options
            new_q["answer"] = new_answer
            fixed_questions.append(new_q)
            continue

        # --- 3. Format tidak diketahui ---
        print("WARNING: Format soal tidak dikenali:", q)

    return fixed_questions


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


# ---------- Main game page ----------
def game_page(screen, theme="pixel"):
    """
    Main game loop for the quiz. Returns:
      - "quit"  -> user closed
      - "menu"  -> user pressed escape
      - ("result", score) -> finished
    """
    pygame.event.clear()
    screen_width, screen_height = screen.get_size()

    # ===== START GESTURE DETECTION (SAMA SEPERTI TUTORIAL) =====
    gesture_enabled = False
    if GESTURE_AVAILABLE:
        # Cek apakah sudah ada connection
        if is_connected():
            print("\n" + "="*60)
            print("🔗 Using existing gesture connection")
            print("="*60 + "\n")
            gesture_enabled = True
        else:
            print("\n" + "="*60)
            print("🎮 STARTING GESTURE DETECTION")
            print("="*60)
            gesture_enabled = start_gesture_detection()
            if gesture_enabled:
                print("✅ GESTURE READY")
            else:
                print("⚠️  Gesture failed - Using mouse/keyboard only")
            print("="*60 + "\n")
    
    # Load background (sama seperti tutorial)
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

    # Fonts (sama seperti tutorial)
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
    font_score = load_font(FONT_PATH, 48)
    font_instr = load_font(FONT_PATH, 28)
    font_status = load_font(FONT_PATH, 24)

    # Option card layout (sama seperti tutorial)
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

    # Game state (sama seperti tutorial)
    score = 0
    current_question = 0
    answered = False
    selected_option = None
    answer_time = 0.0
    waiting_for_start = False  # DITAMBAHKAN (dari tutorial)

    # Load questions
    questions = load_questions_from_json()

    # Helper: map gesture string to option label
    gesture_to_label = {"left": "A", "right": "B", "up": "C"}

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

        # End condition
        if current_question >= len(questions):
            return ("result", score)  # FIX: Return tuple!

        qdata = questions[current_question]
        question_story = qdata.get("story", "")
        question_text = qdata.get("question", "")
        options = qdata.get("options", {})
        correct_answer = qdata.get("answer", None)

        # ========== CONNECTION STATUS (SAMA SEPERTI TUTORIAL) ==========
        if gesture_enabled:
            conn_text = "🟢 Connected" if is_connected() else "🔴 Disconnected"
            rec_text = " | 🔴 Recording..." if is_recording() else ""
            status_surf = font_status.render(conn_text + rec_text, True, (255, 255, 255))
            screen.blit(status_surf, (20, 20))
        
        # ========== PROGRESS INDICATOR (SOAL X/15) ==========
        progress_text = font_status.render(
            f"📝 Soal: {current_question + 1}/{len(questions)}", 
            True, (255, 215, 0)
        )
        screen.blit(progress_text, (screen_width - progress_text.get_width() - 30, 30))

        # ========== SCORE DISPLAY ==========
        score_y = 90 + 320 + 30
        score_text = font_score.render(f"Score: {score}", True, (255, 255, 255))
        screen.blit(score_text, (screen_width // 2 - score_text.get_width() // 2, score_y))

        # ========== PANEL SOAL (SAMA SEPERTI TUTORIAL) ==========
        panel_rect = pygame.Rect(60, 90, screen_width - 120, 320)
        panel_surf = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (0, 0, 0, 200), panel_surf.get_rect(), border_radius=25)
        screen.blit(panel_surf, (panel_rect.x, panel_rect.y))

        # Draw story + question
        draw_text(screen, question_story + "\n\n" + question_text, font_question, (245, 245, 245),
                  panel_rect, padding=25, line_spacing=6)

        # ========== GESTURE CAPTURE (SAMA SEPERTI TUTORIAL) ==========
        if gesture_enabled and not waiting_for_start and not answered:
            gesture = predict_gesture()
            
            if gesture:
                print(f"🔍 RAW Gesture: '{gesture}' (type: {type(gesture).__name__})")
                print(f"   waiting_for_start={waiting_for_start}, answered={answered}")
                
                # Map gesture to label
                if gesture in gesture_to_label:
                    label = gesture_to_label[gesture]
                    print(f"   ✅ Mapped: {gesture} → {label}")
                elif gesture in ["A", "B", "C"]:
                    label = gesture
                    print(f"   ✅ Direct label: {label}")
                else:
                    label = None
                    print(f"   ❌ Unknown gesture: {gesture}")
                
                if label:
                    selected_option = label
                    answered = True
                    answer_time = current_time
                    if selected_option == correct_answer:
                        score += 10
                    
                    print(f"✅✅✅ AUTO-CONFIRMED: {gesture} → {label} ✅✅✅\n")
                else:
                    print(f"⚠️  Label is None, cannot confirm\n")

        # ========== EVENTS (SAMA SEPERTI TUTORIAL) ==========
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return ("quit", 0)  # FIX: Return tuple with score!

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return ("menu", 0)  # FIX: Return tuple with score!
                
                # Space = mulai jawab (jika waiting_for_start)
                if event.key == pygame.K_SPACE and waiting_for_start:
                    waiting_for_start = False

            # Mouse click fallback
            if event.type == pygame.MOUSEBUTTONDOWN and not waiting_for_start and not answered:
                for key, rect in option_boxes.items():
                    if rect.collidepoint(event.pos):
                        selected_option = key
                        answered = True
                        answer_time = time.time()
                        if selected_option == correct_answer:
                            score += 10
                        print(f"🖱️  Mouse click → {key}")

        # ========== DRAW OPTIONS (CARDS) - SAMA SEPERTI TUTORIAL ==========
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

            # ========== GLOW EFFECT (SAMA SEPERTI TUTORIAL) ==========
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

        # ========== INSTRUCTION PANEL (SAMA SEPERTI TUTORIAL) ==========
        if waiting_for_start:
            instr_text = "Tekan SPACE untuk mulai menjawab"
        elif not answered:
            if gesture_enabled:
                instr_text = "Gesture: KIRI=A, KANAN=B, ATAS=C (atau klik mouse)"
            else:
                instr_text = "Klik jawaban atau gunakan keyboard"
        else:
            instr_text = "Jawaban dikonfirmasi..."

        instr_surf = font_instr.render(instr_text, True, (255, 230, 120))
        instr_rect = instr_surf.get_rect(center=(screen_width // 2, screen_height - 460))
        panel_i = pygame.Surface((instr_rect.width + 40, instr_rect.height + 18), pygame.SRCALPHA)
        pygame.draw.rect(panel_i, (0, 0, 0, 160), panel_i.get_rect(), border_radius=12)
        screen.blit(panel_i, (instr_rect.x - 20, instr_rect.y - 9))
        screen.blit(instr_surf, instr_rect)

        # ========== ANSWER FEEDBACK & ADVANCE (SAMA SEPERTI TUTORIAL) ==========
        if answered:
            is_correct = (selected_option == correct_answer)
            result_text = "Benar! 🎉" if is_correct else "Salah 😢"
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

            # Auto-advance setelah delay (sama seperti tutorial: 1.6s)
            if time.time() - answer_time >= 1.6:
                current_question += 1
                answered = False
                selected_option = None
                answer_time = 0.0
                waiting_for_start = False  # Reset state

        pygame.display.flip()

    return "quit"