import numpy as np

def create_embeddings(vocab_size, dim=16):
    return np.random.randn(vocab_size + 1, dim)
