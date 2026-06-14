"""
Unit tests for Snake entity — movement, growth, collision detection, direction control.
"""
import unittest
from src.config import GRID_WIDTH, GRID_HEIGHT, SNAKE_INITIAL_LENGTH, DIR_UP, DIR_DOWN, DIR_LEFT, DIR_RIGHT
from src.snake import Snake


class TestSnakeInitialization(unittest.TestCase):
    """Tests for snake creation and initial state."""

    def test_snake_starts_alive(self):
        snake = Snake()
        self.assertTrue(snake.alive)

    def test_initial_length_matches_config(self):
        snake = Snake()
        self.assertEqual(snake.length(), SNAKE_INITIAL_LENGTH)

    def test_initial_direction_is_right(self):
        snake = Snake()
        self.assertEqual(snake.direction, DIR_RIGHT)
        self.assertEqual(snake.next_direction, DIR_RIGHT)

    def test_head_is_at_grid_center(self):
        snake = Snake()
        head_x, head_y = snake.get_head()
        self.assertEqual(head_x, GRID_WIDTH // 2)
        self.assertEqual(head_y, GRID_HEIGHT // 2)

    def test_initial_body_is_horizontal_line_to_left(self):
        snake = Snake()
        body = snake.get_body()
        self.assertEqual(len(body), SNAKE_INITIAL_LENGTH)
        head_x, head_y = snake.get_head()
        for i in range(1, len(body)):
            seg_x, seg_y = body[i]
            self.assertEqual(seg_y, head_y, "All body segments should share same y")
            self.assertEqual(seg_x, head_x - i, "Body should extend left from head")

    def test_grow_pending_starts_false(self):
        snake = Snake()
        self.assertFalse(snake.grow_pending)


class TestSnakeDirection(unittest.TestCase):
    """Tests for direction change logic."""

    def setUp(self):
        self.snake = Snake()

    def test_set_direction_up(self):
        self.snake.set_direction(DIR_UP)
        self.assertEqual(self.snake.next_direction, DIR_UP)

    def test_set_direction_down(self):
        self.snake.set_direction(DIR_DOWN)
        self.assertEqual(self.snake.next_direction, DIR_DOWN)

    def test_cannot_reverse_horizontally(self):
        # Snake starts moving RIGHT. Cannot immediately go LEFT.
        self.snake.direction = DIR_RIGHT
        self.snake.set_direction(DIR_LEFT)
        self.assertEqual(self.snake.next_direction, DIR_RIGHT,
                         "Should ignore reversal attempt")

    def test_cannot_reverse_vertically(self):
        # Snake must be traveling UP for DOWN to be a reversal
        self.snake.direction = DIR_UP
        self.snake.next_direction = DIR_UP
        self.snake.set_direction(DIR_DOWN)
        self.assertEqual(self.snake.next_direction, DIR_UP,
                         "Should ignore reversal attempt")

    def test_can_turn_perpendicular_from_right(self):
        self.snake.direction = DIR_RIGHT
        self.snake.set_direction(DIR_UP)
        self.assertEqual(self.snake.next_direction, DIR_UP)
        self.snake.set_direction(DIR_DOWN)
        self.assertEqual(self.snake.next_direction, DIR_DOWN)

    def test_can_turn_perpendicular_from_left(self):
        self.snake.direction = DIR_LEFT
        self.snake.set_direction(DIR_UP)
        self.assertEqual(self.snake.next_direction, DIR_UP)
        self.snake.set_direction(DIR_DOWN)
        self.assertEqual(self.snake.next_direction, DIR_DOWN)

    def test_can_turn_perpendicular_from_up(self):
        self.snake.direction = DIR_UP
        self.snake.set_direction(DIR_LEFT)
        self.assertEqual(self.snake.next_direction, DIR_LEFT)
        self.snake.set_direction(DIR_RIGHT)
        self.assertEqual(self.snake.next_direction, DIR_RIGHT)

    def test_can_turn_perpendicular_from_down(self):
        self.snake.direction = DIR_DOWN
        self.snake.set_direction(DIR_LEFT)
        self.assertEqual(self.snake.next_direction, DIR_LEFT)
        self.snake.set_direction(DIR_RIGHT)
        self.assertEqual(self.snake.next_direction, DIR_RIGHT)


class TestSnakeMovement(unittest.TestCase):
    """Tests for snake motion on the grid."""

    def setUp(self):
        self.snake = Snake()

    def test_move_updates_head_position(self):
        self.snake.set_direction(DIR_UP)
        old_head = self.snake.get_head()
        self.snake.move()
        new_head = self.snake.get_head()
        self.assertEqual(new_head, (old_head[0], old_head[1] - 1))

    def test_move_down(self):
        self.snake.set_direction(DIR_DOWN)
        old_head = self.snake.get_head()
        self.snake.move()
        new_head = self.snake.get_head()
        self.assertEqual(new_head, (old_head[0], old_head[1] + 1))

    def test_move_left(self):
        # Need to turn from initial RIGHT
        self.snake.set_direction(DIR_UP)
        self.snake.move()
        self.snake.set_direction(DIR_LEFT)
        old_head = self.snake.get_head()
        self.snake.move()
        new_head = self.snake.get_head()
        self.assertEqual(new_head, (old_head[0] - 1, old_head[1]))

    def test_move_right(self):
        old_head = self.snake.get_head()
        self.snake.move()
        new_head = self.snake.get_head()
        self.assertEqual(new_head, (old_head[0] + 1, old_head[1]))

    def test_body_follows_head_without_growth(self):
        snake = Snake()
        self.assertEqual(snake.length(), SNAKE_INITIAL_LENGTH)
        body_before = list(snake.get_body())
        snake.move()
        self.assertEqual(snake.length(), SNAKE_INITIAL_LENGTH,
                         "Length unchanged when no food eaten")
        body_after = snake.get_body()
        # Head is new; every previous segment shifted by 1 (tail removed)
        self.assertNotEqual(body_before[0], body_after[0], "Head must move")
        self.assertEqual(body_before[0], body_after[1],
                         "Old head becomes second segment")

    def test_grow_increases_length(self):
        initial_len = self.snake.length()
        self.snake.grow()
        self.snake.move()
        self.assertEqual(self.snake.length(), initial_len + 1)

    def test_grow_pending_cleared_after_move(self):
        self.snake.grow()
        self.assertTrue(self.snake.grow_pending)
        self.snake.move()
        self.assertFalse(self.snake.grow_pending)

    def test_multiple_moves_maintain_continuity(self):
        """After many moves, body segments should be adjacent."""
        snake = Snake()
        for _ in range(10):
            snake.move()
        body = snake.get_body()
        for i in range(len(body) - 1):
            dx = abs(body[i][0] - body[i + 1][0])
            dy = abs(body[i][1] - body[i + 1][1])
            self.assertTrue(dx + dy == 1,
                            f"Segments {i} and {i+1} must be adjacent, got ({dx},{dy})")


class TestSnakeCollision(unittest.TestCase):
    """Tests for wall and self collision detection."""

    def test_head_inside_grid_no_wall_collision(self):
        snake = Snake()
        # Head starts at center — safe
        self.assertFalse(snake.collides_with_wall())

    def test_wall_collision_left(self):
        snake = Snake()
        # Move to left wall
        snake.direction = DIR_LEFT
        snake.next_direction = DIR_LEFT
        head_x = snake.get_head()[0]
        for _ in range(head_x + 1):
            snake.move()
        self.assertTrue(snake.collides_with_wall())

    def test_wall_collision_right(self):
        snake = Snake()
        head_x = snake.get_head()[0]
        moves_to_wall = GRID_WIDTH - 1 - head_x + 1
        for _ in range(moves_to_wall):
            snake.move()
        self.assertTrue(snake.collides_with_wall())

    def test_wall_collision_top(self):
        snake = Snake()
        snake.set_direction(DIR_UP)
        head_y = snake.get_head()[1]
        for _ in range(head_y + 1):
            snake.move()
        self.assertTrue(snake.collides_with_wall())

    def test_wall_collision_bottom(self):
        snake = Snake()
        snake.set_direction(DIR_DOWN)
        head_y = snake.get_head()[1]
        moves_to_wall = GRID_HEIGHT - 1 - head_y + 1
        for _ in range(moves_to_wall):
            snake.move()
        self.assertTrue(snake.collides_with_wall())

    def test_no_self_collision_initially(self):
        snake = Snake()
        self.assertFalse(snake.collides_with_self())

    def test_self_collision_requires_long_body(self):
        """Self-collision requires the snake to be long enough to hit itself."""
        snake = Snake()
        # A snake of length 3 can't hit itself in open space
        # Grow it to a long snake
        for _ in range(20):
            snake.grow()
            snake.move()
        # Now it's long but still moving straight — no self collision
        self.assertFalse(snake.collides_with_self(),
                         "Moving straight shouldn't cause self-collision")

    def test_self_collision_detected(self):
        """Simulate a tight coil that hits itself."""
        snake = Snake()
        # Build a snake that curls into itself
        # Pattern: RIGHT, DOWN, LEFT, UP creates a loop
        # Grow snake long enough first
        for _ in range(10):
            snake.grow()
            snake.move()

        # Now turn: RIGHT → DOWN → LEFT → UP (this will hit itself)
        snake.set_direction(DIR_DOWN)
        snake.move()
        snake.set_direction(DIR_LEFT)
        snake.move()
        snake.set_direction(DIR_UP)
        snake.move()
        self.assertTrue(snake.collides_with_self(),
                        "Snake should collide with itself after coiling")

    def test_direction_updates_each_move(self):
        snake = Snake()
        snake.set_direction(DIR_DOWN)
        self.assertEqual(snake.next_direction, DIR_DOWN)
        self.assertEqual(snake.direction, DIR_RIGHT)  # not yet applied
        snake.move()
        self.assertEqual(snake.direction, DIR_DOWN)  # applied after move


if __name__ == "__main__":
    unittest.main()
