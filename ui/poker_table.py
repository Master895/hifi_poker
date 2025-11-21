"""
Poker table UI for Texas Poker Game
"""
import pygame
from core.card import Card

class PokerTable:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont(None, 32)
        self.small_font = pygame.font.SysFont(None, 24)
        self.card_size = (60, 80)
        
        # Colors
        self.GREEN = (0, 100, 0)  # Poker table green
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.RED = (255, 0, 0)
        self.BLUE = (0, 100, 255)
        self.LIGHT_BLUE = (173, 216, 230)
        self.GRAY = (128, 128, 128)
        self.YELLOW = (255, 255, 0)
        
    def draw(self, game):
        """Draw the poker table and game state"""
        # Draw table background
        self.screen.fill(self.GREEN)

        if game:
            # Draw pot
            pot_text = self.font.render(f"Pot: ${game.pot}", True, self.WHITE)
            self.screen.blit(pot_text, (self.screen.get_width() // 2 - pot_text.get_width() // 2, 300))

            # Draw community cards
            if game.community_cards:
                card_spacing = 70
                start_x = (self.screen.get_width() - len(game.community_cards) * card_spacing) // 2
                for i, card in enumerate(game.community_cards):
                    self.draw_card(card, start_x + i * card_spacing, 220)

            # Draw player areas
            self.draw_players(game)

            # Draw current game stage
            stage_text = self.font.render(f"Stage: {game.game_stage.upper()}", True, self.WHITE)
            self.screen.blit(stage_text, (20, 20))

            # Draw current player if game is active
            if not game.game_over and len(game.players) > game.current_player_idx:
                current_player = game.players[game.current_player_idx]
                current_text = self.font.render(f"Current: {current_player.name}", True, self.YELLOW)
                self.screen.blit(current_text, (20, 60))

            # Draw controls if it's human player's turn
            if game.players and game.players[game.current_player_idx].is_human and not game.game_over:
                self.draw_controls()
        else:
            # Show waiting message if no game exists
            waiting_text = self.font.render("Waiting for game to start...", True, self.WHITE)
            self.screen.blit(waiting_text, (self.screen.get_width() // 2 - waiting_text.get_width() // 2, 
                                          self.screen.get_height() // 2))

    def draw_card(self, card, x, y, face_up=True):
        """Draw a card at position (x, y)"""
        card_rect = pygame.Rect(x, y, self.card_size[0], self.card_size[1])

        if face_up:
            # Draw card with rank and suit
            pygame.draw.rect(self.screen, self.WHITE, card_rect)
            pygame.draw.rect(self.screen, self.BLACK, card_rect, 2)

            # Determine color based on suit
            suit_color = self.RED if card.suit in ['Hearts', 'Diamonds'] else self.BLACK

            rank_text = self.small_font.render(card.rank, True, suit_color)
            self.screen.blit(rank_text, (x + 5, y + 5))

            suit_text = self.small_font.render(self.get_suit_symbol(card.suit), True, suit_color)
            self.screen.blit(suit_text, (x + 5, y + 30))
        else:
            # Draw back of card
            pygame.draw.rect(self.screen, self.BLUE, card_rect)
            pygame.draw.rect(self.screen, self.BLACK, card_rect, 2)

    def get_suit_symbol(self, suit):
        """Get the symbol for a suit"""
        symbols = {
            'Hearts': '♥',
            'Diamonds': '♦',
            'Clubs': '♣',
            'Spades': '♠'
        }
        return symbols.get(suit, '')

    def draw_players(self, game):
        """Draw player information around the table"""
        num_players = len(game.players)
        screen_width, screen_height = self.screen.get_size()

        # Calculate positions based on number of players
        for i, player in enumerate(game.players):
            # Calculate position around the table
            angle = (2 * 3.14159 * i) / num_players - 3.14159/2  # Start from top

            # Player area dimensions
            area_width = 200
            area_height = 150

            # Calculate position
            if i == 0:  # Bottom player (human)
                x = screen_width // 2 - area_width // 2
                y = screen_height - area_height - 20
            elif i == num_players // 2:  # Top player
                x = screen_width // 2 - area_width // 2
                y = 20
            else:  # Side players
                x = screen_width // 2 + (screen_width // 3) * (1 if i < num_players // 2 else -1) - area_width // 2
                y = screen_height // 2 - area_height // 2

            # Draw player area
            player_rect = pygame.Rect(x, y, area_width, area_height)

            # Highlight current player
            if i == game.current_player_idx and not game.game_over:
                pygame.draw.rect(self.screen, self.YELLOW, player_rect, 3)
            else:
                pygame.draw.rect(self.screen, self.WHITE, player_rect, 2)

            # Draw player name
            name_text = self.small_font.render(player.name, True, self.WHITE)
            self.screen.blit(name_text, (x + 10, y + 10))

            # Draw chips
            chips_text = self.small_font.render(f"${player.chips}", True, self.WHITE)
            self.screen.blit(chips_text, (x + 10, y + 30))

            # Draw current bet
            if player.current_bet > 0:
                bet_text = self.small_font.render(f"Bet: ${player.current_bet}", True, self.WHITE)
                self.screen.blit(bet_text, (x + 10, y + 50))

            # Draw player's cards if they're the human player or game is over
            if player.is_human or game.game_over:
                for j, card in enumerate(player.hand):
                    self.draw_card(card, x + 10 + j * 35, y + 80)
            else:
                # Draw face-down cards for AI players
                for j in range(len(player.hand)):
                    self.draw_card(Card("Spades", "X"), x + 10 + j * 35, y + 80, False)

            # Draw folded indicator
            if player.folded:
                fold_text = self.small_font.render("Folded", True, self.GRAY)
                self.screen.blit(fold_text, (x + 10, y + 120))

    def draw_controls(self):
        """Draw control options for the human player"""
        controls_y = 500
        controls = [
            "Press C to Call",
            "Press R to Raise", 
            "Press F to Fold",
            "Press K to Check"
        ]
        
        for i, control in enumerate(controls):
            control_text = self.small_font.render(control, True, self.WHITE)
            self.screen.blit(control_text, (20, controls_y + i * 30))