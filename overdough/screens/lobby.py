import pygame
from pygame.locals import *
import overdough.settings as settings
from overdough.ui.button import Button
from overdough.ui.preview_sprite import PreviewSprite  
from pygame.font import SysFont

def lobby_screen():
    screen = settings.SCREEN
    w, h   = settings.WINDOW_DIMENSIONS
    clock  = settings.CLOCK

    # Fonts & title
    title_font = SysFont("Arial", 48)
    instr_font = SysFont("Arial", 28)
    title_surf = title_font.render("Choose your character", True, (255,255,255))
    title_rect = title_surf.get_rect(center=(w//2, 80))

    # Scroll helper
    def scroll(dir):
        keys = list(settings.SKINS.keys())
        idx  = keys.index(settings.selected_skin)
        settings.selected_skin = keys[(idx + dir) % len(keys)]

    # Buttons
    exit_button  = Button('exit_button',  (60,  60),        action=lambda: settings.change_state(settings.STATE_QUIT))
    left_button  = Button('left_button',  (w//2-200, h//2), action=lambda: scroll(-1))
    right_button = Button('right_button', (w//2+200, h//2), action=lambda: scroll( 1))
    start_button = Button('start_button', (w//2, h -100),   action=lambda: settings.change_state(settings.STATE_PLAY))

    # Preview sprite
    preview = PreviewSprite((w//2, h//2 - 40))

    # Add to groups
    for button in (exit_button, left_button, right_button, start_button):
        button.add_to_groups(settings.LOBBY_SPRITES, settings.BUTTONS)
    preview.add_to_groups(settings.LOBBY_SPRITES)

    # Main lobby loop
    while True:
        # Update preview (and any future animated sprites)
        settings.LOBBY_SPRITES.update()

        # Draw background, title, sprites & buttons
        screen.blit(settings.BACKGROUND_IMG, (0,0))
        screen.blit(title_surf, title_rect)
        settings.LOBBY_SPRITES.draw(screen)
        pygame.display.flip()

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return settings.STATE_QUIT
            
            if event.type == MOUSEBUTTONDOWN:
                for button in settings.BUTTONS:
                    button.handle_event(event)
                    if settings.GAME_STATE == settings.STATE_QUIT:
                    # clean up if you like
                        return settings.STATE_QUIT

            # State switch
            if settings.GAME_STATE == settings.STATE_PLAY:
                # Clean up lobby sprites/buttons before leaving
                settings.LOBBY_SPRITES.empty()
                settings.BUTTONS.empty()
                settings.reset()
                return settings.STATE_PLAY

        clock.tick(30)
