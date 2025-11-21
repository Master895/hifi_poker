"""
AI Player logic for Texas Poker
"""
import random
from core.hand_evaluator import HandEvaluator

class AIPlayer:
    def __init__(self, difficulty="medium"):
        self.difficulty = difficulty  # easy, medium, hard
    
    def make_decision(self, player, game_state):
        """
        Make a decision for the AI player based on game state
        Returns (action, amount) where action is one of: fold, call, raise, check
        """
        # Get current game information
        current_bet = game_state["current_bet"]
        player_bet = player.current_bet
        to_call = current_bet - player_bet
        player_chips = player.chips
        
        # Evaluate hand strength
        hand_strength = self.evaluate_hand_strength(player, game_state)
        
        # Basic decision making based on difficulty level
        if self.difficulty == "easy":
            return self._easy_decision(hand_strength, to_call, player_chips)
        elif self.difficulty == "medium":
            return self._medium_decision(hand_strength, to_call, player_chips, game_state)
        else:  # hard
            return self._hard_decision(hand_strength, to_call, player_chips, game_state)
    
    def evaluate_hand_strength(self, player, game_state):
        """
        Evaluate the strength of the player's hand
        Returns a value between 0 and 1 representing hand strength
        """
        community_cards = game_state["community_cards"]
        hand_evaluator = HandEvaluator()
        
        # Evaluate best possible hand
        if len(community_cards) >= 3:  # At least flop
            score, best_hand = hand_evaluator.evaluate_hand(player.hand, community_cards)
            # Normalize the score (0-1 scale based on maximum possible score)
            # Hand rank goes from 0-9, with additional value info
            hand_rank = score[0]
            strength = hand_rank / 9.0
        else:
            # Before flop, evaluate based on pocket pair or high cards
            ranks = [card.value() for card in player.hand]
            suit_match = player.hand[0].suit == player.hand[1].suit
            
            # Check for pocket pair
            if ranks[0] == ranks[1]:
                strength = min(0.7, ranks[0] / 14.0)  # Pocket pairs get high value
            else:
                # High cards and suited cards
                high_card = max(ranks) / 14.0
                low_card = min(ranks) / 14.0
                
                # Bonus for suited cards and connected cards
                suited_bonus = 0.1 if suit_match else 0
                connected_bonus = 0.1 if abs(ranks[0] - ranks[1]) <= 1 else 0
                
                strength = high_card + low_card*0.3 + suited_bonus + connected_bonus
                strength = min(1.0, strength)
        
        return min(1.0, strength)
    
    def _easy_decision(self, hand_strength, to_call, player_chips):
        """Easy AI decision making - mostly random"""
        # With easy AI, decisions are mostly random with slight bias toward hand strength
        rand = random.random()
        
        if hand_strength < 0.3:  # Weak hand
            if rand < 0.7:  # 70% fold
                return "fold", 0
            elif rand < 0.85:  # 15% call
                return "call", 0
            else:  # 15% check if possible
                return "check", 0
        elif hand_strength < 0.6:  # Medium hand
            if rand < 0.4:  # 40% fold
                return "fold", 0
            elif rand < 0.8:  # 40% call
                return "call", 0
            else:  # 20% check or raise
                if to_call == 0:
                    return "check", 0
                else:
                    return "call", 0
        else:  # Strong hand
            if rand < 0.2:  # 20% check or call
                return "check" if to_call == 0 else "call", 0
            else:  # 80% call or raise
                if to_call == 0:
                    return "check", 0
                else:
                    # Small raise
                    raise_amount = min(player_chips, max(10, int(player_chips * 0.1)))
                    return "raise", raise_amount
    
    def _medium_decision(self, hand_strength, to_call, player_chips, game_state):
        """Medium AI decision making"""
        # Calculate pot odds
        pot_size = game_state["pot"]
        pot_odds = to_call / (pot_size + to_call) if (pot_size + to_call) > 0 else 0
        
        # Compare hand strength to pot odds
        if hand_strength < pot_odds * 1.5:  # Fold if hand strength is much lower than pot odds
            return "fold", 0
        elif hand_strength > pot_odds * 2:  # Raise if hand strength is much higher
            raise_amount = min(player_chips, max(20, int(pot_size * 0.25)))
            return "raise", raise_amount
        else:  # Hand strength is in between pot odds
            if to_call == 0:
                # If no bet to call, check or make small bet
                if hand_strength > 0.5:
                    return "check", 0
                else:
                    return "check", 0
            else:
                # Call if we can afford it
                return "call", 0
    
    def _hard_decision(self, hand_strength, to_call, player_chips, game_state):
        """Hard AI decision making - more sophisticated"""
        pot_size = game_state["pot"]
        total_pot_after_call = pot_size + to_call
        
        # Calculate expected value based on hand strength
        expected_value = hand_strength * total_pot_after_call - to_call
        
        if expected_value < 0:  # Negative expected value, fold
            return "fold", 0
        elif expected_value > pot_size * 0.3:  # Much higher EV, raise aggressively
            # Calculate raise amount based on hand strength and pot size
            raise_percentage = min(0.5, hand_strength)  # Cap at 50% of chips
            raise_amount = min(player_chips, max(30, int(pot_size * raise_percentage)))
            return "raise", raise_amount
        elif to_call == 0:  # If no bet to call and positive EV
            # Only check if hand is weak, otherwise bet to protect hand
            if hand_strength > 0.4:
                bet_amount = min(player_chips, max(10, int(pot_size * 0.1)))
                return "raise", bet_amount
            else:
                return "check", 0
        else:  # Call if moderate EV
            return "call", 0