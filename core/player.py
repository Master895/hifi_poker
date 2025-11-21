"""
Player class for Texas Poker
"""
from core.card import Card

class Player:
    def __init__(self, name, chips, is_human=False):
        self.name = name
        self.chips = chips
        self.hand = []
        self.current_bet = 0
        self.is_active = True
        self.is_all_in = False
        self.is_human = is_human
        self.folded = False
        
    def add_card(self, card):
        """Add a card to the player's hand"""
        if len(self.hand) < 2:
            self.hand.append(card)
            
    def clear_hand(self):
        """Clear the player's hand"""
        self.hand = []
        self.current_bet = 0
        self.folded = False
        self.is_all_in = False
        self.is_active = True
        
    def bet(self, amount):
        """Place a bet"""
        if amount > self.chips:
            amount = self.chips
            self.is_all_in = True
            
        self.chips -= amount
        self.current_bet += amount
        return amount
        
    def call(self, to_call):
        """Call an amount"""
        return self.bet(to_call)
        
    def raise_bet(self, raise_amount):
        """Raise the bet by a specific amount"""
        return self.bet(raise_amount)
        
    def fold(self):
        """Fold the hand"""
        self.folded = True
        self.is_active = False
        
    def reset_for_round(self):
        """Reset player state for a new round"""
        self.clear_hand()
        self.current_bet = 0
        self.is_all_in = False
        self.is_active = True
        self.folded = False