import pygame
import socket
import pickle
import os
import struct
from models.crocodile import DIRECTIONS

SERVER_IP = "10.189.40.41" # <--- YOUR SERVER IP
PORT = 5555
WIDTH, HEIGHT = 600, 650
CELL_SIZE = 40
pygame.init()
win = pygame.display.set_mode((WIDTH, HEIGHT))
font = pygame.font.SysFont("Arial", 30)
big_font = pygame.font.SysFont("Arial", 50)

# Networking Helpers
def send_msg(sock, msg):
    data = pickle.dumps(msg)
    sock.sendall(struct.pack('>I', len(data)) + data)

def recv_msg(sock):
    raw_msglen = recvall(sock, 4)
    if not raw_msglen: return None
    msglen = struct.unpack('>I', raw_msglen)[0]
    data = recvall(sock, msglen)
    return pickle.loads(data)

def recvall(sock, n):
    data = bytearray()
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet: return None
        data.extend(packet)
    return data

# Asset Loading
def get_img(name):
    try:
        path = os.path.join("assets", name)
        return pygame.transform.scale(pygame.image.load(path), (CELL_SIZE, CELL_SIZE))
    except:
        s = pygame.Surface((CELL_SIZE, CELL_SIZE))
        s.fill((0, 255, 0))
        return s

CROC1_IMG = get_img("emojis.com crocodile.png")
CROC2_IMG = get_img("emojis.com moonknight.png")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    client.connect((SERVER_IP, PORT))
except:
    print("Could not connect to server!")

def menu_screen():
    room_input = ""
    while True:
        win.fill((40, 40, 40))
        text = big_font.render("Ammit Room Join", True, (255, 255, 255))
        win.blit(text, (WIDTH//2 - text.get_width()//2, 100))
        
        box = pygame.Rect(150, 250, 300, 50)
        pygame.draw.rect(win, (255, 255, 255), box, 2)
        txt = font.render(room_input, True, (255, 255, 255))
        win.blit(txt, (box.x + 10, box.y + 10))
        
        hint = font.render("Type Key & Press Enter", True, (150, 150, 150))
        win.blit(hint, (WIDTH//2 - hint.get_width()//2, 350))

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and room_input:
                    send_msg(client, {"action": "JOIN", "room_id": room_input})
                    res = recv_msg(client)
                    if res and res["status"] == "success": return room_input, res["p_id"]
                elif event.key == pygame.K_BACKSPACE: room_input = room_input[:-1]
                else: room_input += event.unicode
        pygame.display.update()

def game_loop(p_id):
    clock = pygame.time.Clock()
    current_dir = DIRECTIONS['UP']
    
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP: current_dir = DIRECTIONS['UP']
                if event.key == pygame.K_DOWN: current_dir = DIRECTIONS['DOWN']
                if event.key == pygame.K_LEFT: current_dir = DIRECTIONS['LEFT']
                if event.key == pygame.K_RIGHT: current_dir = DIRECTIONS['RIGHT']

        # Sync with Server
        send_msg(client, {"action": "UPDATE", "dir": current_dir})
        state = recv_msg(client)
        if not state: break

        # Draw
        win.fill((20, 20, 20))
        # Food
        fx, fy = state['food']['position']
        pygame.draw.circle(win, (255, 50, 50), (fx*CELL_SIZE+20, fy*CELL_SIZE+20), 12)
        # Crocodiles
        for pos in state['crocodile1']['positions']: win.blit(CROC1_IMG, (pos[0]*CELL_SIZE, pos[1]*CELL_SIZE))
        for pos in state['crocodile2']['positions']: win.blit(CROC2_IMG, (pos[0]*CELL_SIZE, pos[1]*CELL_SIZE))

        # Game Over UI
        if not state['running']:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            win.blit(overlay, (0, 0))
            msg = big_font.render(f"Winner: {state['winner']}", True, (255, 255, 0))
            win.blit(msg, (WIDTH//2 - msg.get_width()//2, 250))
            retry = font.render("Press 'R' to Play Again", True, (255, 255, 255))
            win.blit(retry, (WIDTH//2 - retry.get_width()//2, 350))
            
            keys = pygame.key.get_pressed()
            if keys[pygame.K_r]:
                send_msg(client, {"action": "RESTART"})
                recv_msg(client) # Wait for confirmation

        pygame.display.update()
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    client.connect((SERVER_IP, PORT))
    # If connection is successful, start the game
    room, p_id = menu_screen()
    game_loop(p_id)
except Exception as e:
    print(f"FAILED TO CONNECT: {e}")
    print(f"Check if server.py is running on {SERVER_IP}")
    pygame.quit()