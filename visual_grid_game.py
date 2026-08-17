import random
import tkinter as tk

from agent import SearchAgent


class VisualGridHuntGame:
    """
    Grid environment for Practical 03.

    The SearchAgent can see the global world model and
    use BFS, DFS, or UCS to plan paths to food.
    """

    def __init__(
        self,
        width=10,
        height=10,
        num_food=10,
        num_opponents=0,
        num_traps=0,
        custom_walls=None,
    ):
        self.width = width
        self.height = height

        self.agent_pos = [4, 2]
        self.agent_direction = "Down"

        # =================================================
        # WALLS
        # =================================================

        if custom_walls is not None:
            self.walls = set(custom_walls)

        else:
            self.walls = {
                (2, 2),
                (2, 3),
                (5, 5),
                (6, 5),
                (3, 7),
            }

        # =================================================
        # FOOD
        # =================================================

        self.food_positions = set()

        while len(self.food_positions) < num_food:

            fx = random.randint(
                0,
                self.width - 1
            )

            fy = random.randint(
                0,
                self.height - 1
            )

            food_pos = (
                fx,
                fy
            )

            if (
                food_pos != tuple(self.agent_pos)
                and food_pos not in self.walls
            ):
                self.food_positions.add(
                    food_pos
                )

        # =================================================
        # OPTIONAL OPPONENTS
        # =================================================

        self.opponents = []

        while len(self.opponents) < num_opponents:

            ox = random.randint(
                0,
                self.width - 1
            )

            oy = random.randint(
                0,
                self.height - 1
            )

            opponent_pos = [
                ox,
                oy
            ]

            if (
                tuple(opponent_pos) != tuple(self.agent_pos)
                and tuple(opponent_pos) not in self.walls
                and tuple(opponent_pos) not in self.food_positions
                and opponent_pos not in self.opponents
            ):
                self.opponents.append(
                    opponent_pos
                )

        # =================================================
        # OPTIONAL TOXIC TRAPS
        # =================================================

        self.toxic_traps = set()

        while len(self.toxic_traps) < num_traps:

            tx = random.randint(
                0,
                self.width - 1
            )

            ty = random.randint(
                0,
                self.height - 1
            )

            trap_pos = (
                tx,
                ty
            )

            opponent_positions = {
                tuple(opponent)
                for opponent in self.opponents
            }

            if (
                trap_pos != tuple(self.agent_pos)
                and trap_pos not in self.walls
                and trap_pos not in self.food_positions
                and trap_pos not in opponent_positions
            ):
                self.toxic_traps.add(
                    trap_pos
                )

        self.score = 0
        self.steps = 0
        self.collision = False

    # =====================================================
    # PRACTICAL 03 - EXPOSE WORLD MODEL
    # =====================================================

    def get_percept(self) -> dict:

        x, y = self.agent_pos

        if self.agent_direction == "Up":
            ahead = (
                x,
                y + 1
            )

        elif self.agent_direction == "Down":
            ahead = (
                x,
                y - 1
            )

        elif self.agent_direction == "Left":
            ahead = (
                x - 1,
                y
            )

        else:
            ahead = (
                x + 1,
                y
            )

        ahead_x, ahead_y = ahead

        outside_grid = (
            ahead_x < 0
            or ahead_x >= self.width
            or ahead_y < 0
            or ahead_y >= self.height
        )

        wall_ahead = (
            outside_grid
            or ahead in self.walls
        )

        food_here = (
            tuple(self.agent_pos)
            in self.food_positions
        )

        return {
            "wall_ahead": wall_ahead,
            "food_here": food_here,

            # Practical 03 world model
            "grid_size": (
                self.width,
                self.height
            ),

            "walls": list(
                self.walls
            ),

            "all_food": list(
                self.food_positions
            ),
        }

    # =====================================================
    # MOVEMENT METHODS
    # =====================================================

    def turn_left(self):

        left_turns = {
            "Up": "Left",
            "Left": "Down",
            "Down": "Right",
            "Right": "Up",
        }

        self.agent_direction = (
            left_turns[
                self.agent_direction
            ]
        )

    def turn_right(self):

        right_turns = {
            "Up": "Right",
            "Right": "Down",
            "Down": "Left",
            "Left": "Up",
        }

        self.agent_direction = (
            right_turns[
                self.agent_direction
            ]
        )

    def get_forward_position(self):

        x, y = self.agent_pos

        if self.agent_direction == "Up":
            return [
                x,
                y + 1
            ]

        elif self.agent_direction == "Down":
            return [
                x,
                y - 1
            ]

        elif self.agent_direction == "Left":
            return [
                x - 1,
                y
            ]

        else:
            return [
                x + 1,
                y
            ]

    # =====================================================
    # EXECUTE ACTION
    # =====================================================

    def execute_action(
        self,
        action
    ):

        if action == "NoOp":
            return

        self.steps += 1
        self.collision = False

        if action == "Suck":

            current_pos = tuple(
                self.agent_pos
            )

            if current_pos in self.food_positions:

                self.food_positions.remove(
                    current_pos
                )

                self.score += 20

                print(
                    f"Food collected at {current_pos}"
                )

            return

        elif action == "TurnLeft":

            self.turn_left()
            return

        elif action == "TurnRight":

            self.turn_right()
            return

        elif action == "MoveForward":

            new_pos = (
                self.get_forward_position()
            )

        else:

            print(
                f"Unknown action: {action}"
            )

            return

        new_x, new_y = new_pos

        outside_grid = (
            new_x < 0
            or new_x >= self.width
            or new_y < 0
            or new_y >= self.height
        )

        if (
            outside_grid
            or tuple(new_pos) in self.walls
        ):

            print(
                "Wall ahead. Cannot move."
            )

        else:

            self.agent_pos = (
                new_pos
            )

    # =====================================================
    # END CONDITION
    # =====================================================

    def is_done(self):

        return (
            len(self.food_positions) == 0
            or self.steps >= 500
            or self.collision
        )


# =========================================================
# GRAPHICAL USER INTERFACE
# =========================================================

class GridGameGUI:

    def __init__(
        self,
        root,
        width=10,
        height=10,
        num_food=10,
        walls=None,
    ):

        self.root = root

        self.root.title(
            "IT3012 Practical 03 - Uninformed Search"
        )

        self.env = VisualGridHuntGame(
            width=width,
            height=height,
            num_food=num_food,
            num_opponents=0,
            num_traps=0,
            custom_walls=walls,
        )

        # =================================================
        # PRACTICAL 03 SEARCH AGENT
        # =================================================

        self.agent = SearchAgent()

        # Change between BFS / DFS / UCS
        self.agent.active_algo = "UCS"

        max_canvas_dimension = 600

        self.cell_size = max(
            20,
            min(
                max_canvas_dimension
                // self.env.width,

                max_canvas_dimension
                // self.env.height,
            ),
        )

        canvas_width = (
            self.env.width
            * self.cell_size
        )

        canvas_height = (
            self.env.height
            * self.cell_size
        )

        self.canvas = tk.Canvas(
            root,
            width=canvas_width,
            height=canvas_height,
            bg="white",
        )

        self.canvas.pack()

        self.label = tk.Label(
            root,
            text=(
                f"Algorithm: "
                f"{self.agent.active_algo} | "
                "Score: 0 | Steps: 0"
            ),
            font=(
                "Arial",
                14
            ),
        )

        self.label.pack(
            pady=10
        )

        self.start_button = tk.Button(
            root,
            text="Start Simulation",
            command=self.run_loop,
            font=(
                "Arial",
                12
            ),
            bg="#000066",
            fg="white",
        )

        self.start_button.pack(
            pady=5
        )

        self.legend_label = tk.Label(
            root,
            text=(
                "Blue: Agent | "
                "Orange: Food | "
                "Grey: Wall"
            ),
            font=(
                "Arial",
                10
            ),
        )

        self.legend_label.pack(
            pady=5
        )

        self.draw_grid()

    # =====================================================
    # DRAW GRID
    # =====================================================

    def draw_grid(self):

        self.canvas.delete(
            "all"
        )

        # ---------------------------------------------
        # Draw cells and walls
        # ---------------------------------------------

        for x in range(
            self.env.width
        ):

            for y in range(
                self.env.height
            ):

                x1 = (
                    x
                    * self.cell_size
                )

                y1 = (
                    (
                        self.env.height
                        - 1
                        - y
                    )
                    * self.cell_size
                )

                x2 = (
                    x1
                    + self.cell_size
                )

                y2 = (
                    y1
                    + self.cell_size
                )

                if (
                    x,
                    y
                ) in self.env.walls:

                    color = "#64748b"

                else:

                    color = "#f1f5f9"

                self.canvas.create_rectangle(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill=color,
                    outline="#cbd5e1",
                )

                if (
                    (x, y)
                    in self.env.walls
                ):

                    self.canvas.create_text(
                        x1
                        + self.cell_size
                        / 2,

                        y1
                        + self.cell_size
                        / 2,

                        text="W",

                        fill="white",

                        font=(
                            "Arial",
                            8,
                            "bold",
                        ),
                    )

        # ---------------------------------------------
        # Draw food
        # ---------------------------------------------

        for (
            food_x,
            food_y
        ) in self.env.food_positions:

            offset = (
                self.cell_size
                * 0.25
            )

            x1 = (
                food_x
                * self.cell_size
                + offset
            )

            y1 = (
                (
                    self.env.height
                    - 1
                    - food_y
                )
                * self.cell_size
                + offset
            )

            self.canvas.create_oval(
                x1,
                y1,

                x1
                + self.cell_size
                * 0.5,

                y1
                + self.cell_size
                * 0.5,

                fill="#f59e0b",
                outline="#d97706",
            )

        # ---------------------------------------------
        # Draw agent
        # ---------------------------------------------

        agent_x, agent_y = (
            self.env.agent_pos
        )

        offset = (
            self.cell_size
            * 0.15
        )

        x1 = (
            agent_x
            * self.cell_size
            + offset
        )

        y1 = (
            (
                self.env.height
                - 1
                - agent_y
            )
            * self.cell_size
            + offset
        )

        self.canvas.create_oval(
            x1,
            y1,

            x1
            + self.cell_size
            * 0.7,

            y1
            + self.cell_size
            * 0.7,

            fill="#000066",
            outline="#1e3a8a",
        )

        # Show facing direction
        self.canvas.create_text(
            x1
            + self.cell_size
            * 0.35,

            y1
            + self.cell_size
            * 0.35,

            text=(
                self.env.agent_direction[0]
            ),

            fill="white",

            font=(
                "Arial",
                10,
                "bold",
            ),
        )

    # =====================================================
    # RUN SIMULATION
    # =====================================================

    def run_loop(self):

        self.start_button.config(
            state="disabled"
        )

        def step():

            if not self.env.is_done():

                percept = (
                    self.env.get_percept()
                )

                action = (
                    self.agent.sense_and_act(
                        percept
                    )
                )

                self.env.execute_action(
                    action
                )

                print(
                    f"Algorithm: "
                    f"{self.agent.active_algo} | "
                    f"Position: "
                    f"{self.env.agent_pos} | "
                    f"Facing: "
                    f"{self.env.agent_direction} | "
                    f"Action: {action}"
                )

                self.draw_grid()

                self.label.config(
                    text=(
                        f"Algorithm: "
                        f"{self.agent.active_algo} | "
                        f"Score: "
                        f"{self.env.score} | "
                        f"Steps: "
                        f"{self.env.steps} | "
                        f"Action: {action}"
                    )
                )

                self.root.after(
                    250,
                    step
                )

            else:

                if (
                    len(
                        self.env.food_positions
                    )
                    == 0
                ):

                    end_text = (
                        f"{self.agent.active_algo} "
                        f"Completed! | "
                        f"Score: "
                        f"{self.env.score} | "
                        f"Steps: "
                        f"{self.env.steps}"
                    )

                else:

                    end_text = (
                        "Simulation ended | "
                        f"Score: "
                        f"{self.env.score} | "
                        f"Steps: "
                        f"{self.env.steps}"
                    )

                self.label.config(
                    text=end_text
                )

                self.start_button.config(
                    state="normal"
                )

        step()


# =========================================================
# U-SHAPED WALL ENVIRONMENT
# =========================================================

u_shaped_walls = {
    (2, 1),
    (2, 2),
    (2, 3),
    (2, 4),
    (2, 5),

    (3, 1),
    (4, 1),
    (5, 1),
    (6, 1),

    (6, 2),
    (6, 3),
    (6, 4),
    (6, 5),
}


# =========================================================
# START APPLICATION
# =========================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = GridGameGUI(
        root,
        width=10,
        height=10,
        num_food=10,
        walls=u_shaped_walls,
    )

    root.mainloop()