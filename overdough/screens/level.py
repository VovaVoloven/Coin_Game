from overdough.gameplay.game_elements import Sugar, Obstacle, ReduceSpeedPotion
from pygame.locals                    import QUIT, MOUSEBUTTONDOWN
from overdough.gameplay.effects       import Flash, ColourFilter
from overdough.gameplay.collisions    import check_collisions
from overdough.gameplay.objective     import ObjectiveManager
from overdough.screens.game_over      import show_game_over
from overdough.gameplay.character     import Character
from overdough.ui.button              import Button
from overdough.gameplay.oven          import Oven
from overdough.ui.hud                 import HUD
import overdough.settings as settings
import pygame

def top_up(wanted_class: type[Obstacle], wanted_count: int) -> None:
    target_group = wanted_class.TARGET_GROUP()
    while len(target_group) < wanted_count:
        
        wanted_class.spawn(settings.GAME_SPRITES, target_group)

def level_loop():
    
    # 1) Start a fresh session
    settings.reset()
    is_debug_on = settings.DEBUG
    screen = settings.SCREEN
    clock  = settings.CLOCK
    
    was_in_super_rush = False

    hud = HUD()
    flash = Flash()
    colour_filter = ColourFilter()
    
    # 2) Create & add the player
    player = Character()
    settings.GAME_SPRITES.add(player)
    
    room = Oven()

    # 4) In-game “back to lobby” button
    lobby_button = Button('lobby_button',
        (settings.WINDOW_WIDTH-40, 20), action=lambda: settings.change_state(settings.STATE_LOBBY))
    exit_button  = Button('exit_button',(settings.WINDOW_WIDTH-40,  60), action=lambda: settings.change_state(settings.STATE_QUIT))
    
    settings.GAME_SPRITES.add(lobby_button, exit_button)
    settings.BUTTONS.add(lobby_button, exit_button)

    # 5) Main game loop
    while True:
        dt = clock.tick(60) / 1000.0  # seconds
        
        # --- Event handling ---
        for ev in pygame.event.get():
            if ev.type == QUIT:
                ObjectiveManager.reset()
                return settings.STATE_QUIT
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_F3:
                    is_debug_on = not is_debug_on
                    
                if ev.key == pygame.K_p and is_debug_on:
                    ReduceSpeedPotion.spawn(settings.GAME_SPRITES, settings.REDUCE_SPEED_POTIONS)
                    
                if ev.key == pygame.K_c and is_debug_on:
                    amount = 10
                    player.change_sugar_rush(amount)

            if ev.type == MOUSEBUTTONDOWN:
                for button in settings.BUTTONS:
                    button.handle_event(ev)
                    if settings.GAME_STATE == settings.STATE_QUIT:
                    # clean up if you like
                        return settings.STATE_QUIT
        
                if settings.GAME_STATE == settings.STATE_LOBBY:
                # cleanup & return immediately
                    ObjectiveManager.reset()
                    settings.GAME_SPRITES.empty()
                    settings.BUTTONS.empty()
                    return settings.STATE_LOBBY

        # Update player physics
        player.update(dt)
        
        for spr in settings.OBSTACLES:
            if hasattr(spr, 'activate_frame'):
                spr.activate_frame()

        # --- Collisions & potential game over ---
        result = check_collisions(player)
        if result == 'game_over':
            show_game_over(settings.SCREEN)
            ObjectiveManager.reset()
            settings.GAME_SPRITES.empty()
            settings.BUTTONS.empty()
            settings.change_state(settings.STATE_LOBBY)
            return settings.STATE_LOBBY
        
        # Updates
        if player.in_super_rush and not was_in_super_rush:
            flash.start()
            
        room.update(dt)
            
        top_up(Sugar, room.wanted_sugars)
            
        was_in_super_rush = player.in_super_rush

        flash.update(dt)
        
        for sugar in settings.SUGARS:
            sugar.update_image(player.super_rush_wear_off, room.hotness)

        ObjectiveManager.update_all()
        

        # --- Drawing ---
        screen.blit(room.background, (0, 0))
        settings.GAME_SPRITES.draw(screen)
        colour_filter.draw(screen, player.super_rush_strength)
        room.draw_glow(screen)
        hud.draw(screen, is_debug_on, player, room)
        flash.draw(screen)
        pygame.display.flip()
