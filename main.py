import pygame
import numpy as np
import ml_gesture   # library untuk gesture
from main_menu import main_menu
from theme_select import theme_select
from rules_page import rules_page
from tutorial import tutorial_page
from game_page import game_page
from result_screen import result_screen
from countdown import countdown_page

pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
clock = pygame.time.Clock()

state = "menu"
theme = "pixel"
running = True
final_score = 0

print("\n" + "="*60)
print("🎮 GAME KUIS PINTAR - MICRO:BIT EDITION")
print("="*60)
print("Flow: Menu → Theme → Rules → Tutorial → Countdown → Game")
print("="*60 + "\n")

while running:
    
    # === MAIN MENU ===
    if state == "menu":
        print("📍 Current State: MAIN MENU")
        result = main_menu(screen)
        
        # Validasi return value
        if not isinstance(result, tuple) or len(result) != 2:
            print("⚠️  ERROR: main_menu() harus return (state, theme)")
            state = "quit"
        else:
            state, theme = result
            print(f"   → Next: {state}, Theme: {theme}\n")
    
    # === THEME SELECT ===
    elif state == "theme_select":
        print("📍 Current State: THEME SELECT")
        result = theme_select(screen)
        
        if not isinstance(result, tuple) or len(result) != 2:
            print("⚠️  ERROR: theme_select() harus return (state, theme)")
            state = "quit"
        else:
            state, theme = result
            print(f"   → Next: {state}, Theme: {theme}\n")
    
    # === RULES PAGE ===
    elif state == "rules":
        print("📍 Current State: RULES PAGE")
        state = rules_page(screen, theme)
        print(f"   → Next: {state}\n")
        
        # Dari rules langsung ke tutorial
        if state == "done" or state == "next":
            state = "tutorial"
    
    # === TUTORIAL PAGE ===
    elif state == "tutorial":
        print("📍 Current State: TUTORIAL MODE")
        state = tutorial_page(screen, theme)
        print(f"   → Next: {state}\n")
        
        # Dari tutorial bisa ke countdown atau menu
        # tutorial_page returns: "countdown", "menu", atau "quit"
    
    # === COUNTDOWN PAGE ===
    elif state == "countdown":
        print("📍 Current State: COUNTDOWN")
        state = countdown_page(screen, theme)
        print(f"   → Next: {state}\n")
    
    # === GAME PAGE ===
    elif state == "game":
        print("📍 Current State: GAME STARTED")
        result = game_page(screen, theme)
        
        # Validasi return value
        if not isinstance(result, tuple) or len(result) != 2:
            print("⚠️  ERROR: game_page() harus return (state, score)")
            state = "quit"
        else:
            state, final_score = result
            print(f"   → Game Finished! Score: {final_score}\n")
            
            # Dari game selalu ke result
            if state != "quit" and state != "menu":
                state = "result"
    
    # === RESULT PAGE ===
    elif state == "result":
        print("📍 Current State: RESULT SCREEN")
        print(f"   Final Score: {final_score}")
        
        result_action = result_screen(screen, theme, final_score)
        print(f"   → Player chose: {result_action}\n")
        
        if result_action == "play_again":
            state = "countdown"     # Main lagi langsung countdown
        elif result_action == "tutorial":
            state = "tutorial"      # Kembali ke tutorial
        else:
            state = result_action   # "menu" atau "quit"
    
    # === QUIT APP ===
    elif state == "quit":
        print("📍 Current State: QUITTING")
        print("="*60)
        print("👋 Thanks for playing! Goodbye!")
        print("="*60 + "\n")
        running = False
    
    # === UNKNOWN STATE ===
    else:
        print(f"⚠️  ERROR: Unknown state '{state}', returning to menu")
        state = "menu"
    
    clock.tick(60)

pygame.quit()