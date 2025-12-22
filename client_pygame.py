import pygame
import socket
import pickle
import os

# --- NETWORK SETTINGS ---
SERVER_IP = "10.189.40.41" # <--- REPLACE WITH THE IP SHOWN ON SERVER TERMINAL
PORT = 5555

pygame.init()
WIDTH, HEIGHT = 600, 600
CELL_SIZE = 40 # 15x15 grid * 40px = 600px
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ammit Multiplayer")

# Load Assets
def load_img(name):
    path = os.path.join("assets", name)
    img = pygame.image.load(path)
    return pygame.transform.scale(img, (CELL_SIZE, CELL_SIZE))

CROC1_IMG = load_img("emojis.com crocodile.png")
CROC2_IMG = load_img("emojis.com moonknight.png")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((SERVER_IP, PORT))
my_id = client.recv(2048).decode() # Receive 'player1' or 'player2'
print(f"You are {my_id}")

def draw_window(state):
    win.fill((30, 30, 30))
    
    # Draw Food
    fx, fy = state['food']['position']
    pygame.draw.circle(win, (255, 0, 0), (fx*CELL_SIZE + 20, fy*CELL_SIZE + 20), 15)

    # Draw Croc 1
    for pos in state['crocodile1']['positions']:
        win.blit(CROC1_IMG, (pos[0]*CELL_SIZE, pos[1]*CELL_SIZE))

    # Draw Croc 2
    for pos in state['crocodile2']['positions']:
        win.blit(CROC2_IMG, (pos[0]*CELL_SIZE, pos[1]*CELL_SIZE))

    pygame.display.update()

def main():
    run = True
    clock = pygame.time.Clock()
    from models.crocodile import DIRECTIONS

    while run:
        clock.tick(60)
        new_dir = "get"

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP: new_dir = str(DIRECTIONS['UP'])
                if event.key == pygame.K_DOWN: new_dir = str(DIRECTIONS['DOWN'])
                if event.key == pygame.K_LEFT: new_dir = str(DIRECTIONS['LEFT'])
                if event.key == pygame.K_RIGHT: new_dir = str(DIRECTIONS['RIGHT'])

        # Send input and get updated state
        try:
            client.send(str.encode(new_dir))
            data = client.recv(4096)
            state = pickle.loads(data)
            draw_window(state)
        except:
            run = False
            print("Server disconnected")

    pygame.quit()

main()