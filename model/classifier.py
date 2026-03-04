import numpy as np

class Classifier:
    def __init__(self, hidden_dim):
        self.W = np.random.randn(hidden_dim)
        self.b = 0.0

    def sigmoid(self, x):
        return 1 / (1 + np.exp(-x))

    def predict(self, h):
        return self.sigmoid(np.dot(self.W, h) + self.b)
