# HiFi Poker

A fully-featured Texas Hold'em poker game with both offline and online multiplayer modes, built with Python and Pygame.

## Features

- **Offline Mode**: Play against AI opponents with 3 difficulty levels (Easy, Medium, Hard)
- **Online Mode**: Play with friends over network (host/join functionality)
- **Full Poker Rules**: Implements Texas Hold'em with proper hand evaluation
- **Interactive UI**: Clean, intuitive interface with game controls

## Requirements

- Python 3.7+
- Pygame 2.0+

## Installation

1. Clone or download this repository
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   Or manually install pygame:
   ```bash
   pip install pygame
   ```

## How to Play

### Offline Mode
1. Run the game: `python main.py`
2. Select "Offline Mode" from the main menu
3. Use left/right arrow keys to select the number of players (2-8)
4. Press Enter to start the game
5. Use keyboard controls during your turn:
   - **C**: Call
   - **R**: Raise
   - **F**: Fold
   - **K**: Check (when no bet is placed)

### Online Mode
1. One player acts as the host:
   - Select "Online Mode" → "Host Game"
   - Start a new game
2. Other players join using the host's IP address:
   - Select "Online Mode" → "Join Game"
   - Enter the host's IP address when prompted
   - Press Enter to connect

## Game Rules

- Each player starts with 1000 chips
- Blinds are automatically placed at the start of each round
- Players can Call, Raise, Fold, or Check based on the game state
- The game follows standard Texas Hold'em rules:
  - Pre-flop, Flop, Turn, River, and Showdown stages
  - Best 5-card hand wins the pot
  - Hand rankings follow standard poker rules

## Project Structure

```
hifi-poker/
├── main.py                 # Main game entry point
├── requirements.txt        # Python dependencies
├── core/                   # Core game logic
│   ├── card.py            # Card and Deck classes
│   ├── hand_evaluator.py  # Hand evaluation logic
│   ├── player.py          # Player class
│   └── game.py            # Main game implementation
├── ui/                     # User interface components
│   ├── menu.py            # Main menu UI
│   └── poker_table.py     # Game table UI
├── ai/                     # AI player logic
│   └── ai_player.py       # AI decision making
├── network/                # Network/multiplayer components
│   ├── server.py          # Game server
│   ├── client.py          # Game client
│   └── network_manager.py # Network manager
└── utils/                  # Utility functions
```

## Controls

### Menu Navigation
- **Arrow Keys**: Navigate menu options
- **Enter**: Select option
- **Left/Right Arrows**: Adjust number of players (in offline mode)

### Game Controls
- **C**: Call (match the current bet)
- **R**: Raise (increase the current bet)
- **F**: Fold (quit the current hand)
- **K**: Check (pass without betting, when possible)

## AI Difficulty Levels

- **Easy**: Makes somewhat random decisions with light strategy
- **Medium**: Considers pot odds and hand strength
- **Hard**: Uses advanced strategy with expected value calculations

## Network Play

The online mode supports 2-8 players in a network game. One player hosts the game and others join using the host's IP address. The host manages the game state and sends updates to all connected clients.

## Development

This game was developed as a complete Texas Hold'em implementation with both single-player (AI) and multiplayer (network) capabilities. The code is modular and organized to allow for easy expansion and maintenance.

## Known Issues

- Graphics could be enhanced with card images
- Additional game variants could be added
- Network reliability could be improved with reconnection logic

## License

This project is available for educational purposes. Feel free to learn from and modify the code.