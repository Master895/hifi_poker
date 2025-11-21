"""
Poker game client for online multiplayer
"""
import socket
import json
import threading

class PokerClient:
    def __init__(self, host='localhost', port=5555):
        self.host = host
        self.port = port
        self.client_socket = None
        self.player_id = None
        self.game_state = {}
        self.running = False
        
    def connect(self):
        """Connect to the poker server"""
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            self.running = True
            
            # Start listening for messages from server
            thread = threading.Thread(target=self.receive_messages)
            thread.daemon = True
            thread.start()
            
            return True
        except Exception as e:
            print(f"Failed to connect to server: {e}")
            return False
    
    def receive_messages(self):
        """Receive messages from the server"""
        while self.running:
            try:
                data = self.client_socket.recv(1024).decode('utf-8')
                if not data:
                    break
                    
                message = json.loads(data)
                self.handle_server_message(message)
            except:
                break
    
    def handle_server_message(self, message):
        """Handle a message from the server"""
        msg_type = message.get('type')
        
        if msg_type == 'player_id':
            self.player_id = message.get('data')
            print(f"Assigned player ID: {self.player_id}")
        elif msg_type == 'game_state':
            self.game_state = message.get('data')
    
    def send_action(self, action, amount=0):
        """Send a player action to the server"""
        message = {
            'type': 'player_action',
            'action': action,
            'amount': amount
        }
        try:
            self.client_socket.send(json.dumps(message).encode('utf-8'))
        except:
            pass  # Server might be disconnected
    
    def disconnect(self):
        """Disconnect from the server"""
        self.running = False
        if self.client_socket:
            self.client_socket.close()