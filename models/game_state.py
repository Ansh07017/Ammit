from .crocodile import Crocodile, GRID_WIDTH, GRID_HEIGHT
from .food import Food
import streamlit as st

# This acts as our "Database" to share games between different players
@st.cache_resource
def get_game_manager():
    return {} # Stores game_key -> GameState object


class GameState:
    def __init__(self, game_key):
        self.game_key = game_key
        self.crocodile1 = Crocodile((5, 5), 'player1')
        self.crocodile2 = Crocodile((10, 10), 'player2')  # Adjusted start positions
        self.food = Food()
        self.running = True
        self.winner = None

    def update(self):
        if not self.running:
            return

        # Move crocodiles
        self.crocodile1.move()
        self.crocodile2.move()

        # Check collisions with walls (though wrapping, but for game over on self-collision)
        # In original, no wall collision, only self/other collision

        # Check self-collision
        if self.crocodile1.positions[0] in self.crocodile1.positions[1:]:
            self.crocodile1.die()
        if self.crocodile2.positions[0] in self.crocodile2.positions[1:]:
            self.crocodile2.die()

        # Check collision between players
        if self.crocodile1.positions[0] in self.crocodile2.positions:
            self.crocodile1.die()
        if self.crocodile2.positions[0] in self.crocodile1.positions:
            self.crocodile2.die()

        # Check food eating
        if self.crocodile1.positions[0] == self.food.position:
            self.crocodile1.eat()
            occupied = self.crocodile1.positions + self.crocodile2.positions
            self.food.respawn(occupied)
        if self.crocodile2.positions[0] == self.food.position:
            self.crocodile2.eat()
            occupied = self.crocodile1.positions + self.crocodile2.positions
            self.food.respawn(occupied)

        # Check game over
        if not self.crocodile1.alive and not self.crocodile2.alive:
            self.running = False
            self.winner = "Draw"
        elif not self.crocodile1.alive:
            self.running = False
            self.winner = "Player 2"
        elif not self.crocodile2.alive:
            self.running = False
            self.winner = "Player 1"

    def to_dict(self):
        return {
            'game_key': self.game_key,
            'crocodile1': self.crocodile1.to_dict(),
            'crocodile2': self.crocodile2.to_dict(),
            'food': self.food.to_dict(),
            'running': self.running,
            'winner': self.winner
        }

    @classmethod
    def from_dict(cls, data):
        game = cls(data['game_key'])
        game.crocodile1 = Crocodile.from_dict(data['crocodile1'])
        game.crocodile2 = Crocodile.from_dict(data['crocodile2'])
        game.food = Food.from_dict(data['food'])
        game.running = data['running']
        game.winner = data['winner']
        return game
