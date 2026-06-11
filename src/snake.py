"""
Snake entity — position, movement, growth, and collision detection.
"""
from src.config import (
    GRID_WIDTH, GRID_HEIGHT, SNAKE_INITIAL_LENGTH,
    DIR_UP, DIR_DOWN, DIR_LEFT, DIR_RIGHT,
)


class Snake:
    def __init__(self):
        # Body: list of (x, y) grid positions. Head is body[0].
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.body = [(start_x, start_y)]
        # Build initial tail to the left of the head
        for i in range(1, SNAKE_INITIAL_LENGTH):
            self.body.append((start_x - i, start_y))
        self.direction = DIR_RIGHT
        self.next_direction = DIR_RIGHT
        self.grow_pending = False
        self.alive = True

    # --- Direction ---

    def set_direction(self, new_dir):
        """Queue a direction change. Reversals are ignored (deadly in tick)."""
        # Prevent reversing directly (e.g. going right, can't go left immediately)
        if (new_dir[0] == -self.direction[0] and
                new_dir[1] == -self.direction[1]):
            return
        self.next_direction = new_dir

    # --- Movement ---

    def move(self):
        """Advance the snake by one cell. Called on each game tick."""
        self.direction = self.next_direction
        head = self.body[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])
        self.body.insert(0, new_head)

        if self.grow_pending:
            self.grow_pending = False
        else:
            self.body.pop()  # remove tail

    def grow(self):
        """Schedule a growth — tail won't be removed on next move."""
        self.grow_pending = True

    # --- Accessors ---

    def get_head(self):
        return self.body[0]

    def get_body(self):
        return self.body

    def length(self):
        return len(self.body)

    # --- Collision ---

    def collides_with_wall(self):
        """Check if head is outside the grid boundary."""
        x, y = self.body[0]
        return x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT

    def collides_with_self(self):
        """Check if head overlaps any other body segment."""
        head = self.body[0]
        return head in self.body[1:]
