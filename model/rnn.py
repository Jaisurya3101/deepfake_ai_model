import numpy as np

class SimpleRNN:
    def __init__(self, embedding_dim, hidden_dim=64):  # 🔥 increased
        self.hidden_dim = hidden_dim
        self.Wx = np.random.randn(hidden_dim, embedding_dim) * 0.01
        self.Wh = np.random.randn(hidden_dim, hidden_dim) * 0.01
        self.b = np.zeros(hidden_dim)

    def forward(self, vectors):
        h = np.zeros(self.hidden_dim)
        states = []
        for x in vectors:
            h = np.tanh(self.Wx @ x + self.Wh @ h + self.b)
            states.append(h.copy())
        return h, states
