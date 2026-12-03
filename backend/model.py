import torch
import torch.nn as nn
import copy

"""CONSTANTS"""

MUTATION_STRENGTH = 0.1

# PreyBrain is a neural network that takes in 10 inputs and outputs 2 values, which represent the movement of the prey in the x and y directions.
# The network has one hidden layer with 16 neurons and uses the tanh activation function. 
# The mutated_copy method creates a copy of the brain with random mutations applied to its parameters, allowing for evolution over generations.

class PreyBrain(nn.Module):
    def __init__(self):
        super().__init__()

        self.network = nn.Sequential(
            nn.Linear(10, 16),
            nn.Tanh(),
            nn.Linear(16, 2),
            nn.Tanh()
        )

    def forward(self, inputs):
        return self.network(inputs)

    def mutated_copy(self):
        child = copy.deepcopy(self)

        with torch.no_grad():
            for param in child.parameters():
                param.add_(
                    torch.randn_like(param) * MUTATION_STRENGTH
                )

        return child
