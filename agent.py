# agent.py

import heapq
import math
import random

from logic_engine import KnowledgeBase


class GreedyGridAgent:
    """A simple agent that moves randomly around the grid."""

    def __init__(self):
        self.actions_pool = ["Up", "Down", "Left", "Right"]

    def sense_and_act(self, percept: dict) -> str:
        return random.choice(self.actions_pool)


class SearchAgent:
    """An informed search agent that uses the A* Search algorithm."""

    def __init__(self, active_algo="AStar"):
        self.active_algo = active_algo
        self.plan = []
        self.kb = KnowledgeBase()
        self.kb.tell_rule(["TargetVisible", "HasDust"], "SafeToEngage")
        self.kb.tell_rule(["SafeToEngage", "BloodseekerMissing"], "Retreat")

    def manhattan_distance(self, pos, goal):
        """
        Calculate Manhattan Distance.

        Formula:
        h(n) = |x1 - x2| + |y1 - y2|
        """
        x1, y1 = pos
        x2, y2 = goal

        return abs(x1 - x2) + abs(y1 - y2)

    def euclidean_distance(self, pos, goal):
        """
        Calculate Euclidean Distance.

        Formula:
        h(n) = sqrt((x1 - x2)^2 + (y1 - y2)^2)
        """
        x1, y1 = pos
        x2, y2 = goal

        return math.sqrt(
            (x1 - x2) ** 2
            + (y1 - y2) ** 2
        )

    def astar_search(
        self,
        start_pos,
        goal_pos,
        walls,
        grid_size,
        heuristic_type="manhattan",
        tile_facts=None
    ):
        """
        Find a path from start_pos to goal_pos using A* Search.

        Priority queue tuple:
        (f_cost, g_cost, current_pos, path_taken)
        """
        if tile_facts is None:
            tile_facts = {}

        priority_queue = []
        reached_states = set()

        # Select the heuristic function
        if heuristic_type == "euclidean":
            heuristic = self.euclidean_distance
        else:
            heuristic = self.manhattan_distance

        # Calculate the starting-node costs
        initial_g_cost = 0
        initial_h_cost = heuristic(start_pos, goal_pos)
        initial_f_cost = initial_g_cost + initial_h_cost

        # Add the starting node to the priority queue
        heapq.heappush(
            priority_queue,
            (
                initial_f_cost,
                initial_g_cost,
                start_pos,
                []
            )
        )

        # The environment stores positions as (x, y)
        movements = [
            ("Up", 0, 1),
            ("Down", 0, -1),
            ("Left", -1, 0),
            ("Right", 1, 0)
        ]

        width, height = grid_size

        while priority_queue:
            (
                f_cost,
                g_cost,
                current_pos,
                path_taken
            ) = heapq.heappop(priority_queue)

            # Check whether the goal was reached
            if current_pos == goal_pos:
                return path_taken

            # Skip previously reached states
            if current_pos in reached_states:
                continue

            reached_states.add(current_pos)

            current_x, current_y = current_pos

            # Expand all four neighbouring positions
            for action, change_x, change_y in movements:
                new_x = current_x + change_x
                new_y = current_y + change_y

                neighbor = (new_x, new_y)

                # Check the grid boundaries
                within_bounds = (
                    0 <= new_x < width
                    and 0 <= new_y < height
                )

                # Process only valid neighbours
                if (
                    within_bounds
                    and neighbor not in walls
                    and neighbor not in reached_states
                ):
                    self.kb.clear_facts()
                    for fact in tile_facts.get(neighbor, []):
                        self.kb.tell_fact(fact)
                    self.kb.forward_chain()
                    if "Retreat" in self.kb.facts:
                        continue

                    new_g_cost = g_cost + 1
                    new_h_cost = heuristic(
                        neighbor,
                        goal_pos
                    )
                    new_f_cost = (
                        new_g_cost + new_h_cost
                    )

                    new_path = path_taken + [action]

                    heapq.heappush(
                        priority_queue,
                        (
                            new_f_cost,
                            new_g_cost,
                            neighbor,
                            new_path
                        )
                    )

        # Return an empty list when no valid path exists
        return []

    def sense_and_act(self, percept: dict) -> str:
        """
        Use A* Search to find and move towards the closest
        remaining food item.
        """
        if self.active_algo == "AStar":
            current_pos = tuple(
                percept["agent_pos"]
            )

            remaining_food = [
                tuple(food)
                for food in percept.get(
                    "remaining_food",
                    []
                )
            ]

            walls = {
                tuple(wall)
                for wall in percept.get(
                    "walls",
                    set()
                )
            }

            grid_size = tuple(
                percept.get(
                    "grid_size",
                    (10, 10)
                )
            )

            # Create a new plan when the current plan is empty
            if not self.plan and remaining_food:
                # Select the closest food using Manhattan Distance
                goal_pos = min(
                    remaining_food,
                    key=lambda food:
                    self.manhattan_distance(
                        current_pos,
                        food
                    )
                )

                tile_facts = {
                    (1, 0): ['TargetVisible', 'HasDust', 'BloodseekerMissing'],
                    (0, 1): ['TargetVisible', 'HasDust'],
                }

                # Calculate the path using A* Search
                self.plan = self.astar_search(
                    start_pos=current_pos,
                    goal_pos=goal_pos,
                    walls=walls,
                    grid_size=grid_size,
                    heuristic_type="manhattan",
                    tile_facts=tile_facts
                )

            # Return one action from the planned path
            if self.plan:
                return self.plan.pop(0)

            return "Stay"

        # Fallback for an unsupported algorithm
        return random.choice(
            ["Up", "Down", "Left", "Right"]
        )