import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import numpy as np
from model.tokenizer import tokenize
from model.rnn import SimpleRNN
from model.classifier import Classifier

# =====================
# LOAD MODEL
# =====================

vocab = np.load("model/vocab.npy", allow_pickle=True).item()
embeddings = np.load("model/embeddings.npy")

EMBED_DIM = embeddings.shape[1]

# Load RNN weights first to infer hidden dimension
rnn_Wx = np.load("model/rnn_Wx.npy")
rnn_Wh = np.load("model/rnn_Wh.npy")
rnn_b  = np.load("model/rnn_b.npy")
HIDDEN_DIM = rnn_Wx.shape[0]

rnn = SimpleRNN(EMBED_DIM, hidden_dim=HIDDEN_DIM)
rnn.Wx = rnn_Wx
rnn.Wh = rnn_Wh
rnn.b  = rnn_b

clf = Classifier(HIDDEN_DIM)
clf.W = np.load("model/clf_W.npy")
clf.b = np.load("model/clf_b.npy")

# =====================
# CONFIG
# =====================

THRESHOLD = 0.50

SHORT_ABUSE_KEYWORDS = {
    "kill", "fuck", "die", "hate",
    "idiot", "stupid", "useless",
    "bitch", "asshole", "shit",
    "retarded", "loser", "ugly",
    "dumb", "freak", "moron",
    "disgusting", "pathetic", "worthless",
}

NEGATION_WORDS = {
    "not", "never", "no", "wont",
    "wouldnt", "cant", "cannot",
    "dont", "didnt", "isnt",
    "shouldnt", "neither", "nor",
    "without", "hardly", "barely",
}

NEUTRAL_GREETINGS = {
    "hi", "hello", "hey",
    "how are you", "how r you",
    "good morning", "good evening",
    "good night", "whats up",
    "take care", "have a nice day",
    "see you later", "nice to meet you",
}

SAFE_PHRASES = {
    "i love you", "you are amazing",
    "i am proud of you", "thank you",
    "well done", "great work",
    "you inspire me", "you are beautiful",
    "i appreciate you", "you make me happy",
    "i will not hurt you", "i would never hurt you",
    "i wont hurt you", "violence is wrong",
    "bullying is wrong", "hurting people is wrong",
}

FIGURATIVE_PATTERNS = [
    "killing me", "killed me", "kills me",
    "dying of", "dying from",
    "killing it", "killed it", "kills it",
    "slayed", "crushed it", "nailed it",
    "bombed the", "destroyed the exam",
    "fire", "monster at",
    "in the movie", "in the film", "in the book",
    "in the game", "in the story",
]

# =====================
# HELPERS
# =====================

def has_negation(words, index):
    """Check if there is a negation word within 3 words before the given index."""
    window = words[max(0, index - 3):index]
    return any(w in NEGATION_WORDS for w in window)

def is_figurative(text):
    """Check if the text uses abuse words in a figurative/harmless way."""
    text_lower = text.lower()
    return any(pat in text_lower for pat in FIGURATIVE_PATTERNS)

# =====================
# CLASSIFY
# =====================

def classify(text):
    text_clean = text.lower().strip()
    words = text_clean.split()

    # 1. Neutral greetings shortcut
    if text_clean in NEUTRAL_GREETINGS:
        return "Safe", 0.0

    # 2. Known safe phrases
    if text_clean in SAFE_PHRASES:
        return "Safe", 0.0

    # 3. Figurative/metaphorical usage
    if is_figurative(text_clean):
        return "Safe", 0.1

    # 4. Single-word abuse (only if NOT negated in context)
    if len(words) == 1 and words[0] in SHORT_ABUSE_KEYWORDS:
        return "Unsafe", 1.0

    # 5. Run through the neural network
    tokens = tokenize(text)
    vectors = [embeddings[vocab[w]] for w in tokens if w in vocab]

    if not vectors:
        return "Safe", 0.0

    h, _ = rnn.forward(vectors)
    p = float(clf.predict(h))

    # 6. Negation override: if an abuse word is preceded by negation, reduce score
    has_abuse = False
    all_negated = True
    for i, w in enumerate(words):
        if w in SHORT_ABUSE_KEYWORDS:
            has_abuse = True
            if not has_negation(words, i):
                all_negated = False

    if has_abuse and all_negated:
        p = min(p, 0.15)

    # 7. Decision
    if p >= 0.75:
        return "Unsafe", round(p, 3)

    if p >= THRESHOLD and any(w in SHORT_ABUSE_KEYWORDS for w in words):
        # Double-check negation one more time
        abuse_negated = all(
            has_negation(words, i) for i, w in enumerate(words)
            if w in SHORT_ABUSE_KEYWORDS
        )
        if not abuse_negated:
            return "Unsafe", round(p, 3)

    return "Safe", round(p, 3)
