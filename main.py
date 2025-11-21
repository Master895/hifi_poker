"""
HiFi Poker
A poker game with online and offline modes
"""
import pygame
import sys
from ui.menu import Menu
from ui.poker_table import PokerTable
from core.game import PokerGame
from network.network_manager import NetworkManager

def main():
    pygame.init()
    screen = pygame.display.set_mode((1200, 800))
    pygame.display.set_caption("HiFi Poker")

    clock = pygame.time.Clock()
    running = True

    # Start with the main menu
    menu = Menu(screen)
    poker_table = PokerTable(screen)
    game = None
    network_manager = NetworkManager()
    game_state = "menu"  # menu, offline_game, online_host, online_client
    selected_num_players = 4

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # Handle menu events
            if game_state == "menu":
                action, num_players = menu.handle_input(event)
                if action == "offline":
                    selected_num_players = num_players
                    game = PokerGame(selected_num_players)
                    game.start_new_round()
                    game_state = "offline_game"
                elif action == "host_game":
                    # Start hosting a game
                    network_manager.start_server(selected_num_players)
                    game_state = "online_host"
                    print("Started hosting game")
                elif action == "join_game":
                    # Connect to a hosted game
                    host_ip = num_players if num_players else "127.0.0.1"
                    if network_manager.connect_to_server(host_ip):
                        game_state = "online_client"
                        print(f"Connected to game at {host_ip}")
                    else:
                        print("Failed to connect to game")
                        # Stay in menu
                        game_state = "menu"
                elif action == "online_select":
                    # We're now in online mode, but need to select host or join
                    pass  # The menu will handle this
                elif action == "settings":
                    print("Settings selected (not implemented yet)")  # For now
                elif action == "quit":
                    running = False

        # Draw based on game state
        if game_state == "menu":
            menu.draw()
        elif game_state == "offline_game":
            poker_table.draw(game)

            # Handle game logic
            if game and not game.game_over:
                current_player = game.players[game.current_player_idx]

                if current_player.is_human and not current_player.folded:
                    # Handle keyboard input for human player
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_c:  # Call
                            game.player_action("call")
                            game.next_player()
                            game.advance_game_stage()
                        elif event.key == pygame.K_f:  # Fold
                            game.player_action("fold")
                            game.next_player()
                            game.advance_game_stage()
                        elif event.key == pygame.K_k:  # Check
                            game.player_action("check")
                            game.next_player()
                            game.advance_game_stage()
                        elif event.key == pygame.K_r:  # Raise
                            # For now, raise by 10 chips
                            game.player_action("raise", 10)
                            game.next_player()
                            game.advance_game_stage()
                elif not current_player.is_human and not current_player.folded:
                    # Process AI turn automatically
                    game.process_ai_turn()
        elif game_state == "online_host":
            # For hosting, draw the game state of the local game
            if game:
                poker_table.draw(game)
        elif game_state == "online_client":
            # For client, draw based on server state
            game_state_data = network_manager.get_game_state()
            if game_state_data:
                # Draw game state from server
                # Since we don't have a separate game state display for network mode yet,
                # reuse the poker table with a temporary game object
                # For now, just draw the basic table
                poker_table.draw(game or PokerGame(2))  # Use a temporary game if none exists

        pygame.display.flip()
        clock.tick(60)

    # Clean up network resources on exit
    network_manager.disconnect()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()