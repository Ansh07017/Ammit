import socket
import threading
import pickle
import time
from models.game_state import GameState

SERVER = socket.gethostbyname(socket.gethostname())
PORT = 5555
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((SERVER, PORT))

rooms = {} # { "room_id": {"state": GameState, "players": [conn1, conn2]} }

def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected.")
    current_room = None
    player_id = None

    while True:
        try:
            data = conn.recv(4096)
            if not data: break
            
            msg = pickle.loads(data)
            action = msg.get("action")

            if action == "JOIN":
                room_id = msg.get("room_id")
                if room_id not in rooms:
                    rooms[room_id] = {"state": GameState(room_id), "players": []}
                
                if len(rooms[room_id]["players"]) < 2:
                    rooms[room_id]["players"].append(conn)
                    current_room = room_id
                    player_id = "player1" if len(rooms[room_id]["players"]) == 1 else "player2"
                    conn.send(pickle.dumps({"status": "success", "p_id": player_id}))
                else:
                    conn.send(pickle.dumps({"status": "full"}))

            elif action == "UPDATE":
                room = rooms.get(current_room)
                if room:
                    direction = msg.get("dir")
                    if player_id == "player1":
                        room["state"].crocodile1.change_direction(direction)
                    else:
                        room["state"].crocodile2.change_direction(direction)
                    conn.send(pickle.dumps(room["state"].to_dict()))

            elif action == "RESTART":
                room = rooms.get(current_room)
                if room:
                    room["state"] = GameState(current_room)
                    conn.send(pickle.dumps({"status": "restarted"}))

        except Exception as e:
            print(f"Error: {e}")
            break

    print(f"[DISCONNECT] {addr} disconnected.")
    conn.close()

def game_engine():
    while True:
        for room_id in list(rooms.keys()):
            rooms[room_id]["state"].update()
        time.sleep(0.15)

threading.Thread(target=game_engine, daemon=True).start()
server.listen()
print(f"Server started on {SERVER}")
while True:
    conn, addr = server.accept()
    threading.Thread(target=handle_client, args=(conn, addr)).start()