import pygame
import socket
import pickle
import os
from models.crocodile import DIRECTIONS

# --- CONFIG ---
SERVER_IP = "10.189.40.41" # CHANGE TO YOUR SERVER IP
PORT = 5555
WIDTH, HEIGHT = 600, 700 # Extra space for UI
CELL_SIZE = 40
pygame.init()
win = pygame.display.set_mode((WIDTH, HEIGHT))
font = pygame.font.SysFont("Arial", 30)
big_font = pygame.font.SysFont("Arial", 50)

# Load Images
def get_img(name):
    return pygame.transform.scale(pygame.image.load(os.path.join("assets", name)), (CELL_SIZE, CELL_SIZE))

CROC1_IMG = get_img("emojis.com crocodile.png")
CROC2_IMG = get_img("emojis.com moonknight.png")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((SERVER_IP, PORT))

def draw_text(text, font, color, x, y):
    img = font.render(text, True, color)
    win.blit(img, (x, y))

def menu_screen():
    room_input = ""
    active = True
    while active:
        win.fill((50, 50, 50))
        draw_text("Ammit Crocodile Game", big_font, (255, 255, 255), 80, 100)
        draw_text("Enter Room Key:", font, (200, 200, 200), 100, 250)
        
        # Input Box
        pygame.draw.rect(win, (255, 255, 255), (100, 300, 400, 50), 2)
        draw_text(room_input + "|", font, (255, 255, 255), 110, 305)
        draw_text("Press ENTER to Join", font, (0, 255, 0), 180, 400)

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and room_input:
                    client.send(pickle.dumps({"action": "JOIN", "room_id": room_input}))
                    res = pickle.loads(client.recv(4096))
                    if res["status"] == "success": return room_input, res["p_id"]
                elif event.key == pygame.K_BACKSPACE: room_input = room_input[:-1]
                else: room_input += event.unicode
        pygame.display.update()

def game_loop(room_id, p_id):
    run = True
    clock = pygame.time.Clock()
    current_dir = DIRECTIONS['UP']

    while run:
        clock.tick(30)
        win.fill((30, 30, 30))

        for event in pygame.event.get():
            if event.type == pygame.QUIT: run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP: current_dir = DIRECTIONS['UP']
                if event.key == pygame.K_DOWN: current_dir = DIRECTIONS['DOWN']
                if event.key == pygame.K_LEFT: current_dir = DIRECTIONS['LEFT']
                if event.key == pygame.K_RIGHT: current_dir = DIRECTIONS['RIGHT']

        # Get State
        client.send(pickle.dumps({"action": "UPDATE", "dir": current_dir}))
        state = pickle.loads(client.recv(4096))

        # Draw Grid
        fx, fy = state['food']['position']
        pygame.draw.circle(win, (255, 0, 0), (fx*CELL_SIZE+20, fy*CELL_SIZE+20), 15)
        for pos in state['crocodile1']['positions']: win.blit(CROC1_IMG, (pos[0]*CELL_SIZE, pos[1]*CELL_SIZE))
        for pos in state['crocodile2']['positions']: win.blit(CROC2_IMG, (pos[0]*CELL_SIZE, pos[1]*CELL_SIZE))

        # Check Game Over
        if not state['running']:
            win.fill((0, 0, 0, 150))
            draw_text(f"Winner: {state['winner']}", big_font, (255, 255, 0), 180, 250)
            draw_text("Press R to Restart or Q to Quit", font, (255, 255, 255), 130, 350)
            pygame.display.update()
            
            waiting = True
            while waiting:
                for event in pygame.event.get():
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_r:
                            client.send(pickle.dumps({"action": "RESTART"}))
                            client.recv(1024) # sync
                            waiting = False
                        if event.key == pygame.K_q: return
                pygame.display.update()

        pygame.display.update()

# Start
room, p_id = menu_screen()
game_loop(room, p_id)