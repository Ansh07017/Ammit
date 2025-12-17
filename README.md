# Ammit Crocodile Game

A multiplayer crocodile-themed game inspired by Snake, built with Streamlit for web deployment. Players control crocodiles to eat food and grow while avoiding collisions with each other and walls.

## Features

- **Multiplayer Gameplay**: Two players can play simultaneously on the same device or over a local network.
- **Game Key System**: Use a game key to join or create game sessions.
- **Real-time Updates**: Game state updates in real-time using Streamlit's session state.
- **Web-Compatible**: Designed for Streamlit Cloud, no Pygame dependencies.
- **Greek Mythology Theme**: Named after Ammit, the Egyptian goddess depicted as a crocodile.

## Architecture

The project follows a modular structure for maintainability:

- `models/`: Core game logic classes (Crocodile, Food, GameState).
- `views/`: Streamlit UI components and app logic.
- `utils/`: Networking utilities for potential future multiplayer over WiFi.
- `main.py`: Entry point to run the Streamlit app.
- `requirements.txt`: Python dependencies.

## Installation

1. Clone or download the project.
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the app:
   ```
   streamlit run main.py
   ```

## How to Play

1. Enter a game key to create or join a session.
2. Use the buttons to control your crocodile:
   - Player 1: W/A/S/D keys (Up/Down/Left/Right).
   - Player 2: Arrow keys.
3. Eat the food (🍎) to grow longer.
4. Avoid colliding with walls, your own body, or the other player.
5. The game ends when a player collides; the survivor wins.

## Controls

- **Player 1**: W (Up), A (Left), S (Down), D (Right)
- **Player 2**: Arrow keys (Up, Down, Left, Right)

## Multiplayer Over WiFi/Hotspot

For local network multiplayer (without internet):
- Run the app on one device.
- Other players connect via the same WiFi/hotspot.
- Use the game key to join the session.
- Note: Full networking implementation is in `utils/networking.py` but simplified for Streamlit session state.

## Requirements

- Python 3.7+
- Streamlit
- python-socketio (for future networking)

## Deployment

Deployable on Streamlit Cloud. Ensure the app runs locally first.

## Contributing

Feel free to enhance with better graphics, sound, or full networking.

## License

Open-source. Use at your own risk.
