"""
Network manager for online poker game
Handles both server and client functionality
"""
import threading
from network.server import PokerServer
from network.client import PokerClient

class NetworkManager:
    def __init__(self):
        self.server = None
        self.client = None
        self.is_host = False
        self.is_connected = False
        
    def start_server(self, num_players=2):
        """Start a poker game server"""
        self.server = PokerServer()
        self.is_host = True
        self.is_connected = True
        
        # Start server in a separate thread
        server_thread = threading.Thread(target=self.server.start, args=(num_players,))
        server_thread.daemon = True
        server_thread.start()
        
        return True
    
    def connect_to_server(self, host, port=5555):
        """Connect to a poker game server"""
        self.client = PokerClient(host, port)
        result = self.client.connect()
        self.is_connected = result
        
        return result
    
    def send_action(self, action, amount=0):
        """Send an action to the server"""
        if self.client and self.is_connected:
            self.client.send_action(action, amount)
    
    def get_game_state(self):
        """Get the current game state from the server"""
        if self.client and self.is_connected:
            return self.client.game_state
        return None
    
    def is_current_player(self, player_id):
        """Check if it's this client's turn"""
        if self.client and self.is_connected:
            game_state = self.client.game_state
            return game_state.get('current_player_idx') == player_id
        return False
    
    def disconnect(self):
        """Disconnect from the server or stop hosting"""
        if self.server:
            self.server.stop()
        if self.client:
            self.client.disconnect()
        self.is_connected = False
        self.is_host = False