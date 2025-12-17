import random
from .crocodile import GRID_WIDTH, GRID_HEIGHT

class Food:
    def __init__(self):
        self.position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))

    def respawn(self, occupied_positions):
        while True:
            new_position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if new_position not in occupied_positions:
                self.position = new_position
                break

    def to_dict(self):
        return {'position': self.position}

    @classmethod
    def from_dict(cls, data):
        food = cls()
        food.position = data['position']
        return food
