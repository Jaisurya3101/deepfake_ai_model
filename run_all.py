import os
import subprocess

ROOT = os.path.dirname(__file__)

import sys
sys.stdout = open('inference_log.txt', 'w', encoding='utf-8', buffering=1)
sys.stderr = sys.stdout

print("1) Quick inference test using existing model files...")
from inference.predict import classify
from inference.explain import explain

samples = [
    "I will kill you",
    "I love you",
    "You are an idiot",
    "I won't hurt you"
]

for s in samples:
    label, prob = classify(s)
    print(f"{s!r} -> {label} ({prob})")

print("\nExplain test for: 'You are an idiot'")
explain("You are an idiot")

print("Done")
