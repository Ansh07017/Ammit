#working forward to create agame based on snake and a multiplayer game but instead of snakes we would have crocodile in it ,with one food and two players in it ,a multiplayer game where two players can play against each other controlling their crocodiles to eat the food and grow longer while avoiding collisions with each other and the walls.One more thing it would be hostd on streamlit and using a same code they enter into a game
import streamlit as st
import random
import numpy as np
import pygame
from pygame.locals import *
import threading

# Game settings
WIDTH, HEIGHT = 600, 400
CELL_SIZE = 20
FPS = 10
GRID_WIDTH = WIDTH // CELL_SIZE
GRID_HEIGHT = HEIGHT // CELL_SIZE
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
DIRECTIONS = {
    'UP': (0, -1),
    'DOWN': (0, 1),
    'LEFT': (-1, 0),
    'RIGHT': (1, 0)
}
class Crocodile:
    def __init__(self, color, start_pos):
        self.color = color
        self.positions = [start_pos]
        self.direction = random.choice(list(DIRECTIONS.values()))
        self.grow = False

    def move(self):
        head_x, head_y = self.positions[0]
        dir_x, dir_y = self.direction
        new_head = ((head_x + dir_x) % GRID_WIDTH, (head_y + dir_y) % GRID_HEIGHT)
        if not self.grow:
            self.positions.pop()
        else:
            self.grow = False
        self.positions.insert(0, new_head)

    def change_direction(self, new_direction):
        if (new_direction[0] * -1, new_direction[1] * -1) != self.direction:
            self.direction = new_direction

    def eat(self):
        self.grow = True
class Food:
    def __init__(self):
        self.position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))

    def respawn(self, occupied_positions):
        while True:
            new_position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if new_position not in occupied_positions:
                self.position = new_position
                break
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('Multiplayer Crocodile Game')
        self.clock = pygame.time.Clock()
        self.crocodile1 = Crocodile(GREEN, (5, 5))
        self.crocodile2 = Crocodile(BLUE, (15, 15))
        self.food = Food()
        self.running = True

    def draw_grid(self):
        for x in range(0, WIDTH, CELL_SIZE):
            for y in range(0, HEIGHT, CELL_SIZE):
                rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, WHITE, rect, 1)

    def draw_crocodile(self, crocodile):
        for pos in crocodile.positions:
            rect = pygame.Rect(pos[0] * CELL_SIZE, pos[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self.screen, crocodile.color, rect)

    def draw_food(self):
        rect = pygame.Rect(self.food.position[0] * CELL_SIZE, self.food.position[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(self.screen, RED, rect)

    def check_collisions(self):
        if self.crocodile1.positions[0] in self.crocodile2.positions:
            self.running = False
        if self.crocodile2.positions[0] in self.crocodile1.positions:
            self.running = False

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == QUIT:
                    self.running = False
                elif event.type == KEYDOWN:
                    if event.key == K_w:
                        self.crocodile1.change_direction(DIRECTIONS['UP'])
                    elif event.key == K_s:
                        self.crocodile1.change_direction(DIRECTIONS['DOWN'])
                    elif event.key == K_a:
                        self.crocodile1.change_direction(DIRECTIONS['LEFT'])
                    elif event.key == K_d:
                        self.crocodile1.change_direction(DIRECTIONS['RIGHT'])
                    elif event.key == K_UP:
                        self.crocodile2.change_direction(DIRECTIONS['UP'])
                    elif event.key == K_DOWN:
                        self.crocodile2.change_direction(DIRECTIONS['DOWN'])
                    elif event.key == K_LEFT:
                        self.crocodile2.change_direction(DIRECTIONS['LEFT'])
                    elif event.key == K_RIGHT:
                        self.crocodile2.change_direction(DIRECTIONS['RIGHT']) 
            self.crocodile1.move()
            self.crocodile2.move()
            self.check_collisions()
            if self.crocodile1.positions[0] == self.food.position:
                self.crocodile1.eat()
                occupied_positions = self.crocodile1.positions + self.crocodile2.positions
                self.food.respawn(occupied_positions)
            if self.crocodile2.positions[0] == self.food.position:
                self.crocodile2.eat()
                occupied_positions = self.crocodile1.positions + self.crocodile2.positions
                self.food.respawn(occupied_positions)
            self.screen.fill(BLACK)
            self.draw_grid()
            self.draw_crocodile(self.crocodile1)
            self.draw_crocodile(self.crocodile2)
            self.draw_food()
            pygame.display.flip()
            self.clock.tick(FPS)
        pygame.quit()
def start_game():
    game = Game()
    game.run()
st.title("Multiplayer Ammit Game")
if st.button("Start Game"):
    game_thread = threading.Thread(target=start_game)
    game_thread.start()
    st.write("Game is running in a separate window. Use W/A/S/D for Player 1 and Arrow Keys for Player 2.")
# Note: Pygame opens a separate window for the game, so ensure your environment supports it. and u havent added a specific key so when opened in stremlit cloud server they can use it and get into one game
# Also, multiplayer over the internet would require networking code which is not included here. This is a local multiplayer game.
# Players can control their crocodiles using keyboard inputs.
# Player 1 controls: W (up), A (left), S (down), D (right)
# Player 2 controls: Arrow keys (up, down, left, right)
# To run this code, ensure you have Streamlit and Pygame installed in your Python environment.
#what if using local multiplayer game,i.e can be played using wifi or hotspot using bt or hotspot without internet?
# For local multiplayer over WiFi or hotspot, we would need to implement networking using sockets or a library like `socketio`. This would allow two players on the same network to connect to each other and share game state.
# However, implementing such a feature is quite complex and would require a significant amount of additional code to handle connections, data transmission, and synchronization between the two players.
    
 