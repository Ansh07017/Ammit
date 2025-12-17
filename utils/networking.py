import socketio
import threading
import time

# Global variables for networking
sio = socketio.Server(cors_allowed_origins='*')
app = socketio.WSGIApp(sio)
games = {}  # game_key -> GameState

@sio.event
def connect(sid, environ):
    print(f'Client {sid} connected')

@sio.event
def disconnect(sid):
    print(f'Client {sid} disconnected')

@sio.event
def join_game(sid, data):
    game_key = data['game_key']
    player_id = data['player_id']
    if game_key not in games:
        from models.game_state import GameState
        games[game_key] = GameState(game_key)
    game = games[game_key]
    sio.enter_room(sid, game_key)
    sio.emit('game_state', game.to_dict(), room=game_key)

@sio.event
def update_direction(sid, data):
    game_key = data['game_key']
    player_id = data['player_id']
    direction = data['direction']
    if game_key in games:
        game = games[game_key]
        if player_id == 'player1':
            game.crocodile1.change_direction(direction)
        elif player_id == 'player2':
            game.crocodile2.change_direction(direction)

def game_loop():
    while True:
        for game_key, game in games.items():
            game.update()
            sio.emit('game_state', game.to_dict(), room=game_key)
        time.sleep(0.5)  # Adjust for game speed

def start_server():
    threading.Thread(target=game_loop, daemon=True).start()
    # Note: In Streamlit, we can't run a server like this directly.
    # This is for local multiplayer; for Streamlit Cloud, we'd need a separate server.
    # For simplicity, we'll use session_state for single-page multiplayer.
