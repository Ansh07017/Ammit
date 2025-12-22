import socket
import threading
import pickle
import time
from models.game_state import GameState

# Settings
SERVER = socket.gethostbyname(socket.gethostname()) # Automatically gets your IP
PORT = 5555
ADDR = (SERVER, PORT)

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(ADDR)

print(f"[STARTING] Server is starting on {SERVER}...")

game = GameState("multiplayer")

def handle_client(conn, player):
    global game
    conn.send(str.encode(player)) # Tell client if they are p1 or p2
    
    while True:
        try:
            data = conn.recv(2048).decode()
            if not data: break

            # Receive direction update from client
            if data != "get":
                direction = eval(data) # Convert string back to tuple
                if player == "player1":
                    game.crocodile1.change_direction(direction)
                else:
                    game.crocodile2.change_direction(direction)

            # Send back the whole game state
            conn.sendall(pickle.dumps(game.to_dict()))
        except:
            break

    print("Lost connection")
    conn.close()

def game_loop():
    while True:
        if game.running:
            game.update()
        time.sleep(0.1) # Game Speed

# Start game logic in background
threading.Thread(target=game_loop, daemon=True).start()

server.listen(2)
print("[LISTENING] Waiting for connections...")
player_count = 0
while True:
    conn, addr = server.accept()
    player_count += 1
    p_id = "player1" if player_count == 1 else "player2"
    print(f"Connected to: {addr} as {p_id}")
    threading.Thread(target=handle_client, args=(conn, p_id)).start()