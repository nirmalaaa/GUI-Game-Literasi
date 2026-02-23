import pygame
import sys
import random

pygame.init()
pygame.mixer.init()  # Initialize mixer untuk sound

# Fonts
font_question = pygame.font.SysFont("arial", 50, bold=True)
font_option = pygame.font.SysFont("arial", 40, bold=True)

OPTION_COLORS = [
    (255, 184, 0),
    (229, 106, 106),
    (46, 125, 50)
]

# ============================
# LOAD SOUND EFFECTS
# ============================

# Dictionary untuk menyimpan sound
sounds = {
    'correct': None,
    'wrong': None,
    'click': None,
    'bgm': None
}

def load_sounds():
    """Load semua sound effects - support .mp3 dan .wav"""
    
    # Helper function untuk coba load file dengan berbagai format
    def try_load_sound(name, extensions=['.mp3', '.wav', '.ogg']):
        for ext in extensions:
            try:
                filepath = f'assets/sounds/{name}{ext}'
                sound = pygame.mixer.Sound(filepath)
                print(f"✅ Sound '{name}' loaded ({ext})")
                return sound
            except:
                continue
        print(f"⚠️  File 'assets/sounds/{name}' tidak ditemukan (.mp3/.wav/.ogg)")
        return None
    
    # Load sound effects
    sounds['correct'] = try_load_sound('correct')
    if sounds['correct']:
        sounds['correct'].set_volume(0.5)
    
    sounds['wrong'] = try_load_sound('wrong')
    if sounds['wrong']:
        sounds['wrong'].set_volume(0.5)
    
    sounds['click'] = try_load_sound('click')
    if sounds['click']:
        sounds['click'].set_volume(0.3)
    
    # Load background music (support berbagai format)
    bgm_loaded = False
    for ext in ['.mp3', '.wav', '.ogg']:
        try:
            pygame.mixer.music.load(f'assets/sounds/bgm{ext}')
            pygame.mixer.music.set_volume(0.3)
            sounds['bgm'] = True
            print(f"✅ Background music loaded ({ext})")
            bgm_loaded = True
            break
        except:
            continue
    
    if not bgm_loaded:
        print("⚠️  File 'assets/sounds/bgm' tidak ditemukan (.mp3/.wav/.ogg)")

def play_sound(sound_name):
    """Play sound effect"""
    if sounds.get(sound_name):
        try:
            sounds[sound_name].play()
            print(f"🔊 Playing sound: {sound_name}")
        except Exception as e:
            print(f"❌ Error playing {sound_name}: {e}")
    else:
        print(f"⚠️  Sound '{sound_name}' not loaded")

def start_bgm():
    """Start background music (loop)"""
    if sounds.get('bgm'):
        try:
            pygame.mixer.music.play(-1)  # -1 = loop forever
            print("🎵 Background music started (looping)")
        except Exception as e:
            print(f"❌ Error starting BGM: {e}")
    else:
        print("⚠️  Background music not loaded")

def stop_bgm():
    """Stop background music"""
    try:
        pygame.mixer.music.stop()
        print("🎵 Background music stopped")
    except Exception as e:
        print(f"❌ Error stopping BGM: {e}")

# ============================
# SOAL BARU (LITERASI)
# ============================

questions = [
    {
        "question": "Siapakah penulis dari novel 'Laskar Pelangi'?",
        "options": ["Andrea Hirata", "Tere Liye", "Dewi Lestari"],
        "correct": "Andrea Hirata"
    },
    {
        "question": "Apa arti kata 'implementasi'?",
        "options": ["Pelaksanaan", "Penyimpanan", "Pembersihan"],
        "correct": "Pelaksanaan"
    },
    {
        "question": "Manakah hewan berikut yang termasuk mamalia?",
        "options": ["Burung Hantu", "Ikan Paus", "Katak"],
        "correct": "Ikan Paus"
    }
]

option_rects = []


def halaman_soal(screen, index=0):
    global option_rects

    SCREEN_WIDTH, SCREEN_HEIGHT = screen.get_size()
    qdata = questions[index]

    # --- SHUFFLE JAWABAN ---
    options = qdata["options"].copy()
    random.shuffle(options)  # acak posisi
    
    # Load sounds SELALU di awal (cek apakah sudah pernah load)
    if all(v is None for v in [sounds['correct'], sounds['wrong'], sounds['click']]):
        print("\n🔊 Loading sounds...")
        load_sounds()
        print("🔊 Starting background music...\n")
        start_bgm()
    else:
        # Kalau sudah load, restart BGM untuk soal baru
        start_bgm()

    running = True
    while running:

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                stop_bgm()
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                
                # Play click sound
                play_sound('click')
                
                for i, rect in enumerate(option_rects):
                    if rect.collidepoint(mx, my):

                        chosen = options[i]
                        print("Kamu memilih:", chosen)

                        if chosen == qdata["correct"]:
                            print("✅ Jawaban benar!")
                            play_sound('correct')  # Play sound benar
                        else:
                            print("❌ Jawaban salah!")
                            play_sound('wrong')  # Play sound salah
                        
                        # Tunggu sebentar agar sound terdengar
                        pygame.time.wait(1500)

                        running = False
                        break

        screen.fill((210, 237, 250))

        # Tampilkan pertanyaan
        text_surface = font_question.render(qdata["question"], True, (0, 80, 0))
        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, 120))
        screen.blit(text_surface, text_rect)

        # Reset rect list
        option_rects = []

        # Kotak jawaban
        box_width, box_height = 300, 330
        start_x = 160
        y = 300
        spacing = 80

        for i, option in enumerate(options):
            rect = pygame.Rect(start_x + (box_width + spacing) * i, y,
                               box_width, box_height)
            option_rects.append(rect)

            pygame.draw.rect(screen, OPTION_COLORS[i], rect, border_radius=35)

            opt_text = font_option.render(chr(65 + i) + ". " + option,
                                          True, (255, 255, 255))
            opt_rect = opt_text.get_rect(center=rect.center)
            screen.blit(opt_text, opt_rect)

        pygame.display.update()


# ============================
# MAIN (untuk testing)
# ============================
if __name__ == "__main__":
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Quiz Game with Sound")
    
    # Load sounds
    load_sounds()
    
    # Test halaman soal
    for i in range(len(questions)):
        halaman_soal(screen, i)
    
    stop_bgm()
    pygame.quit()