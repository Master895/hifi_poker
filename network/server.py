"""
Poker game server for online multiplayer
"""
import socket
import json
import threading
from core.game import PokerGame

class PokerServer:
    def __init__(self, host='localhost', port=5555):
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients = []
        self.game = None
        self.running = False
        
    def start(self, num_players=2):
        """Start the poker server"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(num_players)
        
        print(f"Server listening on {self.host}:{self.port}")
        
        self.game = PokerGame(num_players)
        self.running = True
        
        # Accept players
        for i in range(num_players):
            client_socket, addr = self.server_socket.accept()
            print(f"Player {i+1} connected from {addr}")
            self.clients.append({
                'socket': client_socket,
                'addr': addr,
                'id': i
            })
            
            # Send player ID to client
            self.send_to_client(client_socket, {'type': 'player_id', 'data': i})
        
        # Start the game
        self.game.start_new_round()
        self.broadcast_game_state()
        
        # Start handling client connections
        for client in self.clients:
            thread = threading.Thread(target=self.handle_client, args=(client,))
            thread.start()
    
    def handle_client(self, client):
        """Handle messages from a client"""
        while self.running:
            try:
                data = client['socket'].recv(1024).decode('utf-8')
                if not data:
                    break
                    
                message = json.loads(data)
                self.process_client_message(client, message)
            except:
                break
        
        print(f"Client {client['addr']} disconnected")
        self.clients.remove(client)
        client['socket'].close()
    
    def process_client_message(self, client, message):
        """Process a message from a client"""
        msg_type = message.get('type')
        
        if msg_type == 'player_action':
            # Process player action
            action = message.get('action')
            amount = message.get('amount', 0)
            
            # Only process if it's the current player's turn
            if client['id'] == self.game.current_player_idx:
                success = self.game.player_action(action, amount)
                if success:
                    # Move to next player after processing human action
                    self.game.next_player()
                    self.game.advance_game_stage()
                    self.broadcast_game_state()
    
    def broadcast_game_state(self):
        """Send the current game state to all clients"""
        game_state = {
            'type': 'game_state',
            'data': {
                'players': [
                    {
                        'name': p.name,
                        'chips': p.chips,
                        'current_bet': p.current_bet,
                        'is_active': p.is_active,
                        'is_all_in': p.is_all_in,
                        'folded': p.folded,
                        'hand': [str(card) for card in p.hand] if p.is_human else [],
                        'is_human': p.is_human
                    } for p in self.game.players
                ],
                'community_cards': [str(card) for card in self.game.community_cards],
                'pot': self.game.pot,
                'current_bet': self.game.current_bet,
                'game_stage': self.game.game_stage,
                'current_player_idx': self.game.current_player_idx,
                'game_over': self.game.game_over
            }
        }
        
        self.broadcast_to_clients(game_state)
    
    def send_to_client(self, client_socket, message):
        """Send a message to a specific client"""
        try:
            client_socket.send(json.dumps(message).encode('utf-8'))
        except:
            pass  # Client might have disconnected
    
    def broadcast_to_clients(self, message):
        """Send a message to all clients"""
        for client in self.clients:
            self.send_to_client(client['socket'], message)
    
    def stop(self):
        """Stop the server"""
        self.running = False
        for client in self.clients:
            client['socket'].close()
        if self.server_socket:
            self.server_socket.close()