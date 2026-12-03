import random
import torch

from model import PreyBrain


"""CONSTANTS"""

WORLD_WIDTH = 1000
WORLD_HEIGHT = 1000
PREY_INITIAL_COUNT = 10
PREY_SPEED = 5 
PREY_RADIUS = 8
FOOD_RADIUS = 4
FOOD_COUNT = 200
WALL_SENSOR_RANGE = 150

STEP_INTERVAL_SECONDS = 0.02 
GENERATION_DURATION_SECONDS = 20 


"""CLASSES"""


# Define a food particle, with coordinates x and y.

class Food:
    def __init__(self, x, y):
        self.x = x
        self.y = y


# Define a prey, with coordinates x and y, a count of food eaten, and a neural network brain that determines its movement.

class Prey:
    def __init__(self, x, y, brain=None):
        self.x = x
        self.y = y
        self.food_eaten = 0

        self.brain = brain if brain is not None else PreyBrain()

    def move(self, food_particles, world_width, world_height):
        food_particles = sorted(
            food_particles,
            key = lambda food: 
            (food.x - self.x) ** 2 + (food.y - self.y) ** 2
        )[:3]

        inputs = []

        # Sensors for the three closest food particles. If there are fewer than three, the remaining inputs are set to zero.
        for i in range(3):
            if i < len(food_particles):
                food = food_particles[i]
                inputs.extend([
                    (food.x - self.x) / world_width,
                    (food.y - self.y) / world_height
                ])
            else:
                inputs.extend([0, 0])

        # Proximity sensors for the left, right, top, and bottom walls.
        inputs.extend([
            max(0.0, 1.0 - self.x / WALL_SENSOR_RANGE),
            max(0.0, 1.0 - (world_width - self.x) / WALL_SENSOR_RANGE),
            max(0.0, 1.0 - self.y / WALL_SENSOR_RANGE),
            max(0.0, 1.0 - (world_height - self.y) / WALL_SENSOR_RANGE),
        ])

        inputs = torch.tensor(inputs, dtype = torch.float32)

        with torch.no_grad():
            movement = self.brain(inputs)

        self.x = self._reflect_axis(
            self.x, movement[0].item() * PREY_SPEED, world_width
        )
        self.y = self._reflect_axis(
            self.y, movement[1].item() * PREY_SPEED, world_height
        )

    # _reflect_axis is a helper function that reflects the prey's position off the walls of the world if it goes out of bounds. 
    # It takes the current position, the movement amount, and the boundary limit as arguments.

    @staticmethod
    def _reflect_axis(position, movement, bound):
        position += movement

        if position < 0:
            position = -position
        elif position > bound:
            position = 2 * bound - position

        return position

class World:
    def __init__(self):
        self.width = WORLD_WIDTH
        self.height = WORLD_HEIGHT
        self.reset()

    def reset(self):
        self.elapsed_simulation_seconds = 0.0
        self.generation_elapsed_seconds = 0.0
        self.generation_number = 1

        # Spawn in prey and food

        self.prey = [
            Prey(
                random.uniform(0, self.width),
                random.uniform(0, self.height)
            )
            for _ in range(PREY_INITIAL_COUNT)
        ]

        self.food = [
            Food(
                random.uniform(0, self.width),
                random.uniform(0, self.height)
            )
            for _ in range(FOOD_COUNT)
        ]

    def step(self):
        self.elapsed_simulation_seconds += STEP_INTERVAL_SECONDS
        self.generation_elapsed_seconds += STEP_INTERVAL_SECONDS

        for prey in self.prey:
            prey.move(self.food, self.width, self.height)

            # Remove food as soon as the prey's body overlaps it. Iterate over
            # a copy so consumed particles can be removed from the world.
            for food in self.food[:]:
                dx = food.x - prey.x
                dy = food.y - prey.y
                contact_distance = PREY_RADIUS + FOOD_RADIUS
                if dx * dx + dy * dy <= contact_distance * contact_distance:
                    self.food.remove(food)
                    prey.food_eaten += 1

        if self.generation_duration_reached:
            self.end_generation()

    def end_generation(self):
        next_generation = []

        for prey in self.prey:
            if prey.food_eaten == 0:
                continue

            # Eating at least one piece lets the prey survive.
            # Eating two or more pieces lets the prey reproduce, creating a mutated copy of its brain for the offspring.

            next_generation.append(prey)

            if prey.food_eaten >= 2:
                offspring = Prey(
                    random.uniform(0, self.width),
                    random.uniform(0, self.height),
                    brain=prey.brain.mutated_copy()
                )
                next_generation.append(offspring)

            prey.food_eaten = 0

        self.prey = next_generation
        self.food = [
            Food(
                random.uniform(0, self.width),
                random.uniform(0, self.height)
            )
            for _ in range(FOOD_COUNT)
        ]
        self.generation_elapsed_seconds = 0.0
        self.generation_number += 1

    @property
    def generation_duration_reached(self):
        return self.generation_elapsed_seconds >= GENERATION_DURATION_SECONDS
    
    def get_state(self):
        return {
            "width": self.width,
            "height": self.height,
            "elapsed_simulation_seconds": round(self.elapsed_simulation_seconds, 1),
            "generation_number": self.generation_number,
            "prey": [
                {"x": prey.x, "y": prey.y}
                for prey in self.prey
            ],
            "food": [
                {"x": food.x, "y": food.y}
                for food in self.food
            ]
        }
