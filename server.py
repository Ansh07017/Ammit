import socket
import threading
import pickle
import time
import struct
from models.game_state import GameState

SERVER = socket.gethostbyname(socket.gethostname())
PORT = 5555
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((SERVER, PORT))

rooms = {} # { room_id: {"state": GameState, "players": [conn1, conn2]} }

def send_msg(sock, msg):
    # Prefix each message with a 4-byte length (network byte order)
    data = pickle.dumps(msg)
    sock.sendall(struct.pack('>I', len(data)) + data)

def recv_msg(sock):
    # Read message length and unpack it into an integer
    raw_msglen = recvall(sock, 4)
    if not raw_msglen: return None
    msglen = struct.unpack('>I', raw_msglen)[0]
    # Read the message data
    data = recvall(sock, msglen)
    return pickle.loads(data)

def recvall(sock, n):
    # Helper function to recv n bytes or return None if EOF is hit
    data = bytearray()
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet: return None
        data.extend(packet)
    return data

def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected.")
    current_room = None
    player_id = None

    while True:
        try:
            msg = recv_msg(conn)
            if not msg: break
            
            action = msg.get("action")

            if action == "JOIN":
                room_id = msg.get("room_id")
                if room_id not in rooms:
                    rooms[room_id] = {"state": GameState(room_id), "players": []}
                
                if len(rooms[room_id]["players"]) < 2:
                    rooms[room_id]["players"].append(conn)
                    current_room = room_id
                    player_id = "player1" if len(rooms[room_id]["players"]) == 1 else "player2"
                    send_msg(conn, {"status": "success", "p_id": player_id})
                else:
                    send_msg(conn, {"status": "full"})

            elif action == "UPDATE":
                room = rooms.get(current_room)
                if room:
                    direction = msg.get("dir")
                    if player_id == "player1":
                        room["state"].crocodile1.change_direction(direction)
                    else:
                        room["state"].crocodile2.change_direction(direction)
                    send_msg(conn, room["state"].to_dict())

            elif action == "RESTART":
                room = rooms.get(current_room)
                if room:
                    room["state"] = GameState(current_room)
                    send_msg(conn, {"status": "restarted"})

        except Exception as e:
            print(f"Error with {addr}: {e}")
            break

    print(f"[DISCONNECT] {addr} disconnected.")
    if current_room in rooms:
        if conn in rooms[current_room]["players"]:
            rooms[current_room]["players"].remove(conn)
    conn.close()

def game_engine():
    while True:
        for rid in list(rooms.keys()):
            if rooms[rid]["state"].running:
                rooms[rid]["state"].update()
        time.sleep(0.12) # Game Speed

threading.Thread(target=game_engine, daemon=True).start()
server.listen()
print(f"Server started on {SERVER}")
while True:
    conn, addr = server.accept()
    threading.Thread(target=handle_client, args=(conn, addr)).start()