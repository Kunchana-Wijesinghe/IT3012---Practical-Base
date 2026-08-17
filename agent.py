from collections import deque
import heapq


class SearchAgent:
    """
    Goal-Based / Planning Agent for Practical 03.

    The agent creates a complete path to a food location
    using BFS, DFS, or UCS and then executes that plan
    one action at a time.
    """

    def __init__(self):
        # Stores executable environment actions
        self.plan = []

        # Change this to BFS, DFS, or UCS
        self.active_algo = "BFS"

        # Initial state must match the environment
        self.current_position = (4, 2)
        self.direction = "Down"

        # Used only for displaying/debugging the latest plan
        self.current_goal = None
        self.last_search_path = []

    # =====================================================
    # GET VALID NEIGHBOURS
    # =====================================================

    def get_neighbors(self, state, grid_size, walls):
        """
        Return valid neighbouring cells that are
        inside the grid and are not walls.
        """

        x, y = state
        width, height = grid_size

        possible_moves = [
            ((x, y + 1), "Up"),
            ((x, y - 1), "Down"),
            ((x - 1, y), "Left"),
            ((x + 1, y), "Right"),
        ]

        neighbors = []

        for next_state, move_direction in possible_moves:
            next_x, next_y = next_state

            inside_grid = (
                0 <= next_x < width
                and 0 <= next_y < height
            )

            if (
                inside_grid
                and next_state not in walls
            ):
                neighbors.append(
                    (next_state, move_direction)
                )

        return neighbors

    # =====================================================
    # BREADTH-FIRST SEARCH
    # =====================================================

    def bfs_search(self, start, goal, grid_size, walls):
        """
        Breadth-First Search.

        Uses a FIFO queue and explores shallowest
        nodes first.
        """

        frontier = deque()

        frontier.append(
            (start, [])
        )

        reached = {start}

        while frontier:

            current_state, path = frontier.popleft()

            if current_state == goal:
                return path

            for next_state, move_direction in self.get_neighbors(
                current_state,
                grid_size,
                walls
            ):

                if next_state not in reached:

                    reached.add(next_state)

                    new_path = (
                        path
                        + [move_direction]
                    )

                    frontier.append(
                        (
                            next_state,
                            new_path
                        )
                    )

        return None

    # =====================================================
    # DEPTH-FIRST SEARCH
    # =====================================================

    def dfs_search(self, start, goal, grid_size, walls):
        """
        Depth-First Search.

        Uses a LIFO stack and explores the deepest
        available node first.
        """

        frontier = []

        frontier.append(
            (start, [])
        )

        reached = {start}

        while frontier:

            current_state, path = frontier.pop()

            if current_state == goal:
                return path

            for next_state, move_direction in self.get_neighbors(
                current_state,
                grid_size,
                walls
            ):

                if next_state not in reached:

                    reached.add(next_state)

                    new_path = (
                        path
                        + [move_direction]
                    )

                    frontier.append(
                        (
                            next_state,
                            new_path
                        )
                    )

        return None

    # =====================================================
    # UNIFORM-COST SEARCH
    # =====================================================

    def ucs_search(self, start, goal, grid_size, walls):
        """
        Uniform-Cost Search.

        Uses a priority queue ordered by the total
        path cost g(n).
        """

        frontier = []

        heapq.heappush(
            frontier,
            (
                0,
                start,
                []
            )
        )

        reached = {
            start: 0
        }

        while frontier:

            current_cost, current_state, path = (
                heapq.heappop(frontier)
            )

            if current_state == goal:
                return path

            # Ignore old expensive queue entries
            if current_cost > reached[current_state]:
                continue

            for next_state, move_direction in self.get_neighbors(
                current_state,
                grid_size,
                walls
            ):

                # Each movement has equal cost
                step_cost = 1

                new_cost = (
                    current_cost
                    + step_cost
                )

                if (
                    next_state not in reached
                    or new_cost < reached[next_state]
                ):

                    reached[next_state] = new_cost

                    new_path = (
                        path
                        + [move_direction]
                    )

                    heapq.heappush(
                        frontier,
                        (
                            new_cost,
                            next_state,
                            new_path
                        )
                    )

        return None

    # =====================================================
    # SELECT THE CLOSEST FOOD
    # =====================================================

    def find_closest_food(self, all_food):
        """
        Select the food pellet with the smallest
        Manhattan distance from the current position.
        """

        if not all_food:
            return None

        x, y = self.current_position

        closest_food = min(
            all_food,
            key=lambda food: (
                abs(food[0] - x)
                + abs(food[1] - y)
            )
        )

        return tuple(closest_food)

    # =====================================================
    # CONVERT SEARCH PATH INTO PHYSICAL ACTIONS
    # =====================================================

    def convert_path_to_actions(self, path):
        """
        Convert directions such as:

        ['Up', 'Up', 'Right']

        into actual environment commands such as:

        ['TurnRight', 'MoveForward', ...]
        """

        actions = []

        temp_direction = self.direction

        directions = [
            "Up",
            "Right",
            "Down",
            "Left",
        ]

        for target_direction in path:

            current_index = directions.index(
                temp_direction
            )

            target_index = directions.index(
                target_direction
            )

            difference = (
                target_index
                - current_index
            ) % 4

            # Already facing correct direction
            if difference == 0:
                pass

            # 90 degrees right
            elif difference == 1:
                actions.append(
                    "TurnRight"
                )

                temp_direction = (
                    target_direction
                )

            # 180-degree turn
            elif difference == 2:
                actions.append(
                    "TurnRight"
                )

                actions.append(
                    "TurnRight"
                )

                temp_direction = (
                    target_direction
                )

            # 90 degrees left
            elif difference == 3:
                actions.append(
                    "TurnLeft"
                )

                temp_direction = (
                    target_direction
                )

            # After facing the correct direction,
            # move into the next state
            actions.append(
                "MoveForward"
            )

        return actions

    # =====================================================
    # UPDATE INTERNAL AGENT STATE
    # =====================================================

    def update_state_after_action(self, action):
        """
        Keep the SearchAgent's internal position and
        direction synchronized with the environment.
        """

        directions = [
            "Up",
            "Right",
            "Down",
            "Left",
        ]

        if action == "TurnRight":

            index = directions.index(
                self.direction
            )

            self.direction = directions[
                (index + 1) % 4
            ]

        elif action == "TurnLeft":

            index = directions.index(
                self.direction
            )

            self.direction = directions[
                (index - 1) % 4
            ]

        elif action == "MoveForward":

            x, y = self.current_position

            if self.direction == "Up":
                self.current_position = (
                    x,
                    y + 1
                )

            elif self.direction == "Down":
                self.current_position = (
                    x,
                    y - 1
                )

            elif self.direction == "Left":
                self.current_position = (
                    x - 1,
                    y
                )

            elif self.direction == "Right":
                self.current_position = (
                    x + 1,
                    y
                )

    # =====================================================
    # CREATE A NEW OFFLINE PLAN
    # =====================================================

    def create_plan(self, percept):
        """
        Find a target food pellet and run the currently
        selected search algorithm.
        """

        all_food = percept["all_food"]

        if not all_food:
            return []

        goal = self.find_closest_food(
            all_food
        )

        self.current_goal = goal

        grid_size = percept[
            "grid_size"
        ]

        walls = set(
            percept["walls"]
        )

        start = self.current_position

        # ---------------------------------------------
        # Run the selected search algorithm
        # ---------------------------------------------

        if self.active_algo == "BFS":

            path = self.bfs_search(
                start,
                goal,
                grid_size,
                walls
            )

        elif self.active_algo == "DFS":

            path = self.dfs_search(
                start,
                goal,
                grid_size,
                walls
            )

        elif self.active_algo == "UCS":

            path = self.ucs_search(
                start,
                goal,
                grid_size,
                walls
            )

        else:
            print(
                "Unknown search algorithm:",
                self.active_algo
            )

            return []

        if path is None:

            print(
                f"No path found to {goal}"
            )

            return []

        self.last_search_path = path

        print()
        print(
            "======================================"
        )
        print(
            f"Algorithm: {self.active_algo}"
        )
        print(
            f"Start: {start}"
        )
        print(
            f"Goal: {goal}"
        )
        print(
            f"Search Path: {path}"
        )
        print(
            f"Path Length: {len(path)}"
        )
        print(
            "======================================"
        )
        print()

        # Convert directions into actions
        actions = self.convert_path_to_actions(
            path
        )

        # Food must be collected after arriving
        actions.append(
            "Suck"
        )

        return actions

    # =====================================================
    # SENSE AND ACT
    # =====================================================

    def sense_and_act(self, percept):
        """
        Create a complete plan when no plan exists,
        then execute one action from the plan at a time.
        """

        # If already standing on food and no plan exists,
        # collect it immediately.
        if (
            percept["food_here"]
            and not self.plan
        ):
            return "Suck"

        # Create a new plan when the old one is finished
        if not self.plan:

            self.plan = self.create_plan(
                percept
            )

        # Safety fallback
        if not self.plan:
            return "NoOp"

        # Execute the first action
        action = self.plan.pop(0)

        # Keep the internal state synchronized
        self.update_state_after_action(
            action
        )

        return action