# visual_grid_game.py

import random
import tkinter as tk

from agent import SearchAgent


class VisualGridHuntGame:
    """A Pacman-style grid environment."""

    def __init__(
        self,
        width=10,
        height=10,
        num_food=10,
        num_opponents=2,
        custom_walls=None
    ):
        self.width = width
        self.height = height
        self.agent_pos = [0, 0]

        if custom_walls is not None:
            self.walls = set(custom_walls)
        else:
            self.walls = {
                (2, 2),
                (2, 3),
                (5, 5),
                (6, 5),
                (3, 7)
            }

        # Generate food positions
        self.food_positions = set()

        while len(self.food_positions) < num_food:
            food_x = random.randint(0, self.width - 1)
            food_y = random.randint(0, self.height - 1)
            food_position = (food_x, food_y)

            if (
                food_position != (0, 0)
                and food_position not in self.walls
            ):
                self.food_positions.add(food_position)

        # Generate opponent positions
        self.opponents = []

        while len(self.opponents) < num_opponents:
            opponent_x = random.randint(0, self.width - 1)
            opponent_y = random.randint(0, self.height - 1)
            opponent_position = [opponent_x, opponent_y]

            if (
                tuple(opponent_position) != (0, 0)
                and tuple(opponent_position) not in self.walls
                and tuple(opponent_position)
                not in self.food_positions
            ):
                self.opponents.append(opponent_position)

        self.score = 0
        self.steps = 0
        self.collision = False

        # Allow enough steps for A* to collect the food
        self.maximum_steps = width * height * 2

    def get_percept(self) -> dict:
        """
        Return information required by SearchAgent.

        The food coordinates, walls and grid size are included
        so the agent can perform A* Search.
        """
        return {
            "agent_pos": list(self.agent_pos),

            "opponent_positions": [
                list(opponent)
                for opponent in self.opponents
            ],

            "smells_food":
                tuple(self.agent_pos)
                in self.food_positions,

            "hit_wall":
                tuple(self.agent_pos)
                in self.walls,

            "collision": self.collision,
            "score": self.score,

            # A* requires the actual food coordinates
            "remaining_food": list(self.food_positions),

            # A* also requires walls and grid dimensions
            "walls": set(self.walls),
            "grid_size": (self.width, self.height)
        }

    def execute_action(self, action: str):
        self.steps += 1
        new_position = list(self.agent_pos)

        if action == "Up":
            new_position[1] = min(
                self.height - 1,
                new_position[1] + 1
            )

        elif action == "Down":
            new_position[1] = max(
                0,
                new_position[1] - 1
            )

        elif action == "Left":
            new_position[0] = max(
                0,
                new_position[0] - 1
            )

        elif action == "Right":
            new_position[0] = min(
                self.width - 1,
                new_position[0] + 1
            )

        # Do not allow the agent to move into a wall
        if tuple(new_position) in self.walls:
            self.score -= 5
        else:
            self.agent_pos = new_position

        current_position = tuple(self.agent_pos)

        # Collect food
        if current_position in self.food_positions:
            self.food_positions.remove(current_position)
            self.score += 20

        # Move opponents
        for opponent in self.opponents:
            movement = random.choice(
                ["Up", "Down", "Left", "Right", "Stay"]
            )

            if (
                movement == "Up"
                and opponent[1] < self.height - 1
            ):
                opponent[1] += 1

            elif (
                movement == "Down"
                and opponent[1] > 0
            ):
                opponent[1] -= 1

            elif (
                movement == "Left"
                and opponent[0] > 0
            ):
                opponent[0] -= 1

            elif (
                movement == "Right"
                and opponent[0] < self.width - 1
            ):
                opponent[0] += 1

            if opponent == self.agent_pos:
                self.score -= 50
                self.collision = True

    def is_done(self) -> bool:
        return (
            len(self.food_positions) == 0
            or self.steps >= self.maximum_steps
            or self.collision
        )


class GridGameGUI:
    """Tkinter interface for the visual grid environment."""

    def __init__(
        self,
        root,
        width=10,
        height=10,
        num_food=12,
        num_opponents=2,
        walls=None
    ):
        self.root = root
        self.root.title(
            "IT3012 - A* Informed Search Grid Hunt"
        )

        self.env = VisualGridHuntGame(
            width=width,
            height=height,
            num_food=num_food,
            num_opponents=num_opponents,
            custom_walls=walls
        )

        # Inject SearchAgent instead of ModelBasedAgent
        self.agent = SearchAgent(active_algo="AStar")

        max_canvas_dimension = 600

        self.cell_size = max(
            20,
            min(
                max_canvas_dimension // self.env.width,
                max_canvas_dimension // self.env.height
            )
        )

        canvas_width = self.env.width * self.cell_size
        canvas_height = self.env.height * self.cell_size

        self.canvas = tk.Canvas(
            root,
            width=canvas_width,
            height=canvas_height,
            bg="white"
        )
        self.canvas.pack()

        self.label = tk.Label(
            root,
            text="Algorithm: A* | Score: 0 | Steps: 0",
            font=("Arial", 14)
        )
        self.label.pack(pady=10)

        self.button = tk.Button(
            root,
            text="Start A* Simulation",
            command=self.run_loop,
            font=("Arial", 12),
            bg="#000066",
            fg="white"
        )
        self.button.pack(pady=5)

        self.draw_grid()

    def draw_grid(self):
        self.canvas.delete("all")

        for x in range(self.env.width):
            for y in range(self.env.height):
                x1 = x * self.cell_size

                y1 = (
                    self.env.height - 1 - y
                ) * self.cell_size

                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                if (x, y) in self.env.walls:
                    colour = "#64748b"
                else:
                    colour = "#f1f5f9"

                self.canvas.create_rectangle(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill=colour,
                    outline="#cbd5e1"
                )

                if (
                    self.cell_size >= 40
                    and (x, y) in self.env.walls
                ):
                    self.canvas.create_text(
                        x1 + self.cell_size / 2,
                        y1 + self.cell_size / 2,
                        text="W",
                        fill="white",
                        font=("Arial", 8, "bold")
                    )

        # Draw food
        for food_x, food_y in self.env.food_positions:
            offset = self.cell_size * 0.25

            x1 = food_x * self.cell_size + offset

            y1 = (
                self.env.height - 1 - food_y
            ) * self.cell_size + offset

            self.canvas.create_oval(
                x1,
                y1,
                x1 + self.cell_size * 0.5,
                y1 + self.cell_size * 0.5,
                fill="#f59e0b",
                outline="#d97706"
            )

        # Draw opponents
        for opponent_x, opponent_y in self.env.opponents:
            offset = self.cell_size * 0.2

            x1 = opponent_x * self.cell_size + offset

            y1 = (
                self.env.height - 1 - opponent_y
            ) * self.cell_size + offset

            self.canvas.create_rectangle(
                x1,
                y1,
                x1 + self.cell_size * 0.6,
                y1 + self.cell_size * 0.6,
                fill="#990000",
                outline="#7a0000"
            )

        # Draw the A* agent
        agent_x, agent_y = self.env.agent_pos
        offset = self.cell_size * 0.15

        x1 = agent_x * self.cell_size + offset

        y1 = (
            self.env.height - 1 - agent_y
        ) * self.cell_size + offset

        self.canvas.create_oval(
            x1,
            y1,
            x1 + self.cell_size * 0.7,
            y1 + self.cell_size * 0.7,
            fill="#000066",
            outline="#1e3a8a"
        )

    def run_loop(self):
        self.button.config(state="disabled")

        def step():
            if not self.env.is_done():
                # SearchAgent chooses the action using A*
                percept = self.env.get_percept()
                action = self.agent.sense_and_act(percept)

                self.env.execute_action(action)

                self.draw_grid()

                remaining_count = len(
                    self.env.food_positions
                )

                self.label.config(
                    text=(
                        f"Algorithm: A* | "
                        f"Score: {self.env.score} | "
                        f"Steps: {self.env.steps} | "
                        f"Food: {remaining_count} | "
                        f"Action: {action}"
                    )
                )

                self.root.after(250, step)

            else:
                if self.env.collision:
                    end_text = (
                        "Collision! Game Over! "
                        f"Final Score: {self.env.score}"
                    )

                elif len(self.env.food_positions) == 0:
                    end_text = (
                        "A* completed the search! "
                        f"Final Score: {self.env.score} | "
                        f"Steps: {self.env.steps}"
                    )

                else:
                    end_text = (
                        "Maximum step limit reached. "
                        f"Final Score: {self.env.score}"
                    )

                self.label.config(text=end_text)
                self.button.config(state="normal")

        step()


if __name__ == "__main__":
    root = tk.Tk()

    app = GridGameGUI(
        root,
        width=12,
        height=12,
        num_food=15,
        num_opponents=0
    )

    root.mainloop()