"""
Main poker game implementation
"""
from core.card import Deck, Card
from core.player import Player
from core.hand_evaluator import HandEvaluator
from ai.ai_player import AIPlayer

class PokerGame:
    def __init__(self, num_players=2):
        self.deck = Deck()
        self.players = []
        self.community_cards = []
        self.pot = 0
        self.current_bet = 0
        self.big_blind = 10
        self.small_blind = 5
        self.dealer_pos = 0
        self.current_player_idx = 0
        self.game_stage = "pre-flop"  # pre-flop, flop, turn, river, showdown
        self.game_over = False
        
        # Create players (first is human, others are AI)
        for i in range(num_players):
            is_human = (i == 0)  # First player is human
            player = Player(f"Player {i+1}", 1000, is_human)
            self.players.append(player)
        
        # Create AI players
        self.ai_players = {}
        for i in range(1, num_players):  # Skip the human player
            # Assign different difficulties to different AI players
            if i % 3 == 0:
                difficulty = "easy"
            elif i % 3 == 1:
                difficulty = "medium"
            else:
                difficulty = "hard"
            self.ai_players[i] = AIPlayer(difficulty)
        
    def start_new_round(self):
        """Start a new round of poker"""
        # Reset game state
        self.deck.reset()
        self.deck.shuffle()
        self.community_cards = []
        self.pot = 0
        self.current_bet = 0
        self.game_stage = "pre-flop"
        self.game_over = False
        
        # Reset players
        for player in self.players:
            player.reset_for_round()
            
        # Deal cards
        for _ in range(2):
            for player in self.players:
                player.add_card(self.deck.deal())
        
        # Place blinds
        self._place_blinds()
        
    def _place_blinds(self):
        """Place small and big blinds"""
        sb_pos = (self.dealer_pos + 1) % len(self.players)
        bb_pos = (self.dealer_pos + 2) % len(self.players)
        
        sb_player = self.players[sb_pos]
        bb_player = self.players[bb_pos]
        
        # Place small blind
        sb_bet = min(self.small_blind, sb_player.chips)
        sb_player.bet(sb_bet)
        self.pot += sb_bet
        self.current_bet = sb_bet
        
        # Place big blind
        bb_bet = min(self.big_blind, bb_player.chips)
        bb_player.bet(bb_bet)
        self.pot += bb_bet
        self.current_bet = bb_bet
        
        # Set current player to the one after the big blind
        self.current_player_idx = (bb_pos + 1) % len(self.players)
        
    def deal_flop(self):
        """Deal the flop (first 3 community cards)"""
        if self.game_stage == "pre-flop":
            # Burn one card, then deal 3
            self.deck.deal()  # Burn
            for _ in range(3):
                self.community_cards.append(self.deck.deal())
            self.game_stage = "flop"
            
    def deal_turn(self):
        """Deal the turn (4th community card)"""
        if self.game_stage == "flop":
            self.deck.deal()  # Burn
            self.community_cards.append(self.deck.deal())
            self.game_stage = "turn"
            
    def deal_river(self):
        """Deal the river (5th community card)"""
        if self.game_stage == "turn":
            self.deck.deal()  # Burn
            self.community_cards.append(self.deck.deal())
            self.game_stage = "river"
            
    def evaluate_hands(self):
        """Evaluate all hands and determine winner(s)"""
        active_players = [p for p in self.players if not p.folded]
        if len(active_players) == 1:
            # Only one player left, they win
            winner = active_players[0]
            winner.chips += self.pot
            return [winner]
        
        # Evaluate all hands
        hand_results = []
        for player in active_players:
            hand_score, best_hand = HandEvaluator.evaluate_hand(player.hand, self.community_cards)
            hand_results.append((player, hand_score, best_hand))
        
        # Find the best hand
        hand_results.sort(key=lambda x: x[1], reverse=True)  # Sort by hand rank
        best_rank = hand_results[0][1]
        
        # Check for ties (same rank)
        winners = []
        for player, rank, hand in hand_results:
            if rank == best_rank:
                winners.append(player)
            else:
                break  # All subsequent results are worse
        
        # Split pot among winners
        pot_share = self.pot // len(winners)
        for winner in winners:
            winner.chips += pot_share
            
        return winners
        
    def next_player(self):
        """Move to the next active player"""
        original_player = self.current_player_idx
        while True:
            self.current_player_idx = (self.current_player_idx + 1) % len(self.players)
            if self.current_player_idx == original_player:
                # All players have had a turn, time to advance to next stage
                return False
            if not self.players[self.current_player_idx].folded and self.players[self.current_player_idx].is_active:
                return True
                
    def can_end_round(self):
        """Check if we can end the current betting round"""
        active_players = [p for p in self.players if not p.folded and p.is_active]
        if len(active_players) <= 1:
            return True
            
        # Check if all active players have matched the current bet
        active_bets = [p.current_bet for p in self.players if not p.folded and p.is_active]
        return len(set(active_bets)) <= 1
        
    def advance_game_stage(self):
        """Advance to the next game stage if round is complete"""
        if not self.can_end_round():
            return False
            
        # Move to next stage
        if self.game_stage == "pre-flop":
            self.deal_flop()
        elif self.game_stage == "flop":
            self.deal_turn()
        elif self.game_stage == "turn":
            self.deal_river()
        elif self.game_stage == "river":
            self.showdown()
        return True
        
    def showdown(self):
        """Showdown - reveal hands and determine winner"""
        self.game_stage = "showdown"
        self.game_over = True
        self.evaluate_hands()
        
    def check_game_over(self):
        """Check if the game is over (one player has all chips or showdown)"""
        active_players = [p for p in self.players if p.chips > 0]
        return len(active_players) <= 1 or self.game_over
        
    def player_action(self, action, amount=0):
        """
        Process a player action (call, raise, fold)
        Returns True if action was successful
        """
        player = self.players[self.current_player_idx]
        
        if player.folded:
            return False
            
        if action == "fold":
            player.fold()
            
        elif action == "call":
            to_call = self.current_bet - player.current_bet
            if to_call > 0:
                actual_call = player.call(to_call)
                self.pot += actual_call
            else:
                # Player is already matched to current bet
                return True
                
        elif action == "raise" and amount > 0:
            # Calculate total bet (call + raise amount)
            to_call = self.current_bet - player.current_bet
            total_bet = to_call + amount
            actual_bet = player.bet(total_bet)
            self.pot += actual_bet
            self.current_bet = player.current_bet
            
        elif action == "check":
            # Only possible if player's current bet equals the current bet
            if player.current_bet == self.current_bet:
                return True
            else:
                return False
        
        return True
        
    def process_ai_turn(self):
        """Process the turn for an AI player"""
        ai_player_idx = self.current_player_idx
        ai_player = self.players[ai_player_idx]
        
        if ai_player.is_human or ai_player.folded:
            return  # Not an AI or already folded
            
        # Get the AI decision
        game_state = {
            "community_cards": self.community_cards,
            "current_bet": self.current_bet,
            "pot": self.pot,
            "players": self.players
        }
        
        ai = self.ai_players[ai_player_idx]
        action, amount = ai.make_decision(ai_player, game_state)
        
        # Execute the action
        if action == "fold":
            ai_player.fold()
        elif action == "call":
            to_call = self.current_bet - ai_player.current_bet
            if to_call > 0:
                actual_call = ai_player.call(to_call)
                self.pot += actual_call
        elif action == "raise" and amount > 0:
            to_call = self.current_bet - ai_player.current_bet
            total_bet = to_call + amount
            actual_bet = ai_player.bet(total_bet)
            self.pot += actual_bet
            self.current_bet = ai_player.current_bet
        elif action == "check" and ai_player.current_bet == self.current_bet:
            # Valid check
            pass
            
        # Move to next player
        self.next_player()
        self.advance_game_stage()