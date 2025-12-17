import random

# Game settings (shared constants)
GRID_WIDTH = 15  # Adjusted for web display
GRID_HEIGHT = 15
DIRECTIONS = {
    'UP': (0, -1),
    'DOWN': (0, 1),
    'LEFT': (-1, 0),
    'RIGHT': (1, 0)
}

class Crocodile:
    def __init__(self, start_pos, player_id):
        self.player_id = player_id  # 'player1' or 'player2'
        # Start with 3 positions for larger initial size
        self.positions = [start_pos, (start_pos[0]-1, start_pos[1]), (start_pos[0]-2, start_pos[1])]
        self.direction = random.choice(list(DIRECTIONS.values()))
        self.grow = False
        self.alive = True

    def move(self):
        if not self.alive:
            return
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

    def die(self):
        self.alive = False

    def to_dict(self):
        # For serialization in session_state
        return {
            'player_id': self.player_id,
            'positions': self.positions,
            'direction': self.direction,
            'grow': self.grow,
            'alive': self.alive
        }

    @classmethod
    def from_dict(cls, data):
        croc = cls(data['positions'][0], data['player_id'])
        croc.positions = data['positions']
        croc.direction = data['direction']
        croc.grow = data['grow']
        croc.alive = data['alive']
        return croc
