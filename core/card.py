"""
Card and Deck classes for Texas Poker
"""
import random

class Card:
    SUITS = ['Hearts', 'Diamonds', 'Clubs', 'Spades']
    RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        
    def __str__(self):
        return f"{self.rank} of {self.suit}"
        
    def __repr__(self):
        return self.__str__()
        
    def value(self):
        """Return numeric value of card (2-14)"""
        return self.RANKS.index(self.rank) + 2

class Deck:
    def __init__(self):
        self.cards = []
        self.reset()
        
    def reset(self):
        """Reset the deck to 52 cards"""
        self.cards = [Card(suit, rank) for suit in Card.SUITS for rank in Card.RANKS]
        
    def shuffle(self):
        """Shuffle the deck"""
        random.shuffle(self.cards)
        
    def deal(self):
        """Deal a card from the deck"""
        if len(self.cards) > 0:
            return self.cards.pop()
        else:
            return None