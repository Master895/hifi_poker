"""
Hand evaluation logic for Texas Hold'em Poker
"""
from core.card import Card

class HandEvaluator:
    @staticmethod
    def evaluate_hand(player_cards, community_cards):
        """
        Evaluate the best 5-card hand from player's 2 cards + 5 community cards
        Returns a tuple (hand_rank, hand_value) where hand_rank is 0-9 (9 being royal flush)
        """
        all_cards = player_cards + community_cards
        best_hand = None
        best_score = (-1, [])
        
        # Generate all possible 5-card combinations
        from itertools import combinations
        for combo in combinations(all_cards, 5):
            score = HandEvaluator._evaluate_five_card_hand(list(combo))
            if score[0] > best_score[0]:
                best_score = score
                best_hand = list(combo)
                
        return best_score, best_hand
    
    @staticmethod
    def _evaluate_five_card_hand(cards):
        """
        Evaluate a 5-card poker hand
        Returns (rank, value) where rank is 0-9 (9 being royal flush)
        """
        # Sort cards by rank
        sorted_cards = sorted(cards, key=lambda c: c.value())
        ranks = [card.value() for card in sorted_cards]
        suits = [card.suit for card in sorted_cards]
        
        is_flush = len(set(suits)) == 1
        is_straight = all(ranks[i]+1 == ranks[i+1] for i in range(4))
        
        # Check for special straight (A-2-3-4-5)
        low_straight = [2, 3, 4, 5, 14] == ranks
        
        # Royal flush (10-J-Q-K-A)
        if is_flush and ranks == [10, 11, 12, 13, 14]:
            return (9, [14])  # Royal Flush
        
        # Straight flush
        if is_flush and (is_straight or low_straight):
            high_card = 14 if low_straight else ranks[4]
            return (8, [high_card])  # Straight Flush
        
        # Four of a kind
        rank_counts = {}
        for rank in ranks:
            rank_counts[rank] = rank_counts.get(rank, 0) + 1
            
        if 4 in rank_counts.values():
            four_rank = [rank for rank, count in rank_counts.items() if count == 4][0]
            kicker = [rank for rank in ranks if rank != four_rank][0] 
            return (7, [four_rank, kicker])  # Four of a Kind
        
        # Full house
        if 3 in rank_counts.values() and 2 in rank_counts.values():
            three_rank = [rank for rank, count in rank_counts.items() if count == 3][0]
            two_rank = [rank for rank, count in rank_counts.items() if count == 2][0]
            return (6, [three_rank, two_rank])  # Full House
        
        # Flush
        if is_flush:
            return (5, sorted(ranks, reverse=True))  # Flush
        
        # Straight
        if is_straight or low_straight:
            high_card = 5 if low_straight else ranks[4]
            return (4, [high_card])  # Straight
        
        # Three of a kind
        if 3 in rank_counts.values():
            three_rank = [rank for rank, count in rank_counts.items() if count == 3][0]
            kickers = sorted([rank for rank in ranks if rank != three_rank], reverse=True)
            return (3, [three_rank] + kickers[:2])  # Three of a Kind
        
        # Two pair
        if list(rank_counts.values()).count(2) == 2:
            two_ranks = [rank for rank, count in rank_counts.items() if count == 2]
            two_ranks.sort(reverse=True)
            kicker = [rank for rank in ranks if rank not in two_ranks][0]
            return (2, two_ranks + [kicker])  # Two Pair
        
        # One pair
        if 2 in rank_counts.values():
            two_rank = [rank for rank, count in rank_counts.items() if count == 2][0]
            kickers = sorted([rank for rank in ranks if rank != two_rank], reverse=True)
            return (1, [two_rank] + kickers[:3])  # One Pair
        
        # High card
        return (0, sorted(ranks, reverse=True))  # High Card