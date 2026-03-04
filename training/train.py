import sys
import os
import argparse

# Fix Windows console encoding for Unicode output
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import csv
import glob
import numpy as np
from model.tokenizer import tokenize
from model.vocab import build_vocab
from model.embeddings import create_embeddings
from model.rnn import SimpleRNN
from model.classifier import Classifier

# ==============================
# CLI ARGUMENTS
# ==============================

parser = argparse.ArgumentParser(description="Train SimpleRNN classifier")
parser.add_argument("--epochs", type=int, default=400)
parser.add_argument("--hidden", type=int, default=64)
parser.add_argument("--lr", type=float, default=0.0005)
parser.add_argument("--max-samples", type=int, default=0,
                    help="Limit number of training samples (0 = all)")
parser.add_argument("--variant", choices=["base", "pro", "super"], default="base",
                    help="Preconfigured model variants: base/pro/super")
args = parser.parse_args()

# ==============================
# LOAD DATASET
# ==============================

train_data = []

# Load all CSVs in the data/ directory so we can train on the full dataset collection
for path in sorted(glob.glob("data/*.csv")):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # try a few common text column names
            text = row.get("text") or row.get("tweet_text") or row.get("tweet") or ""
            label_raw = row.get("label") or row.get("class") or row.get("cyberbullying_type")
            if label_raw is None:
                continue

            # normalize label to binary 0/1
            try:
                label = int(label_raw)
                if label not in (0, 1):
                    label = 1 if str(label_raw).strip().lower() not in ("0", "false", "no", "not_cyberbullying") else 0
            except Exception:
                s = str(label_raw).strip().lower()
                label = 0 if s in ("0", "false", "no", "not_cyberbullying", "safe") else 1

            train_data.append((text, label))

print(f"Loaded {len(train_data)} samples")

import random
random.seed(42)
random.shuffle(train_data)

pos_samples = [x for x in train_data if x[1] == 1]
neg_samples = [x for x in train_data if x[1] == 0]

print(f"Total available: {len(pos_samples)} pos, {len(neg_samples)} neg")

# Balance the dataset
n_each = min(len(pos_samples), len(neg_samples))
if args.max_samples and args.max_samples > 0:
    n_each = min(n_each, args.max_samples // 2)

train_data = pos_samples[:n_each] + neg_samples[:n_each]
random.shuffle(train_data)

pos_count = sum(label for _, label in train_data)
print(f"Training on {len(train_data)} samples ({pos_count} positive, {len(train_data)-pos_count} negative)")

# ==============================
# BUILD MODEL
# ==============================

vocab = build_vocab(train_data)
embeddings = create_embeddings(len(vocab))

EMBED_DIM = embeddings.shape[1]

HIDDEN_DIM = args.hidden
LR = args.lr
EPOCHS = args.epochs

# Adjust defaults for preconfigured variants if requested
if args.variant == "pro":
    HIDDEN_DIM = max(HIDDEN_DIM, 128)
    EPOCHS = max(EPOCHS, 800)
    LR = min(LR, 0.0003)
elif args.variant == "super":
    HIDDEN_DIM = max(HIDDEN_DIM, 256)
    EPOCHS = max(EPOCHS, 1200)
    LR = min(LR, 0.0001)

rnn = SimpleRNN(EMBED_DIM, hidden_dim=HIDDEN_DIM)
clf = Classifier(HIDDEN_DIM)

print(f"Model initialized (hidden={HIDDEN_DIM}, lr={LR}, epochs={EPOCHS})")

# ==============================
# LOSS FUNCTION
# ==============================

def loss(y, p):
    eps = 1e-8
    return -(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps))

# ==============================
# TRAINING LOOP
# ==============================

best_loss = float("inf")

try:
    for epoch in range(EPOCHS):
        total_loss = 0.0
        correct = 0
        total = 0

        for text, label in train_data:
            tokens = tokenize(text)
            vectors = [embeddings[vocab[w]] for w in tokens if w in vocab]

            # Skip empty / unknown-only sentences
            if len(vectors) == 0:
                continue

            # -------- Forward --------
            h, states = rnn.forward(vectors)
            pred = clf.predict(h)

            total_loss += loss(label, pred)
            err = pred - label

            # Track accuracy
            predicted_label = 1 if pred >= 0.5 else 0
            if predicted_label == label:
                correct += 1
            total += 1

            # -------- Classifier backprop --------
            clf.W -= LR * err * h
            clf.b -= LR * err

            # -------- RNN backprop --------
            dh = np.clip(err * clf.W, -1, 1)

            for t in reversed(range(len(states))):
                dt = (1 - states[t] ** 2) * dh
                dt = np.clip(dt, -1, 1)

                rnn.b -= LR * dt
                rnn.Wx -= LR * np.outer(dt, vectors[t])

                if t > 0:
                    rnn.Wh -= LR * np.outer(dt, states[t - 1])

                dh = np.dot(rnn.Wh.T, dt)

        # Print progress
        acc = correct / total if total > 0 else 0
        if EPOCHS <= 20 or epoch % max(1, EPOCHS // 10) == 0:
            print(f"Epoch {epoch+1}/{EPOCHS} | Loss: {total_loss:.4f} | Accuracy: {acc:.2%}")

        # Track best
        if total_loss < best_loss:
            best_loss = total_loss

except Exception as e:
    with open("crash.log", "w", encoding="utf-8") as f:
        f.write(str(e))
        import traceback
        traceback.print_exc(file=f)
    print(f"ERROR during training: {e}")

# ==============================
# SAVE MODEL
# ==============================

os.makedirs("model", exist_ok=True)

np.save("model/vocab.npy", vocab, allow_pickle=True)
np.save("model/embeddings.npy", embeddings)
np.save("model/clf_W.npy", clf.W)
np.save("model/clf_b.npy", clf.b)
np.save("model/rnn_Wx.npy", rnn.Wx)
np.save("model/rnn_Wh.npy", rnn.Wh)
np.save("model/rnn_b.npy", rnn.b)

print("Training completed & model saved")
