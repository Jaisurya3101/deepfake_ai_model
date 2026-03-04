#!/usr/bin/env python
from inference.predict import classify

test_cases = [
    "kill you",
    "hlo",
    "hey in tis i need to amke this in taht deep fake and i needthat to tell this mess is harrestnebt or not a like athta ll",
]

for text in test_cases:
    label, confidence = classify(text)
    print(f"Text: {text!r}")
    print(f"  Result: {label}")
    print(f"  Confidence: {confidence}\n")
