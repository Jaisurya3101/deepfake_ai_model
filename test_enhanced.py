#!/usr/bin/env python
from inference.predict import classify

def explain_with_classification(text):
    """Classify text and explain word-by-word contributions."""
    # Get main classification
    label, confidence = classify(text)
    
    # Get word-level scores
    words = text.split()
    print(f"\n{'='*70}")
    print(f"Input: {text}")
    print(f"{'='*70}")
    print(f"Overall Result: {label}")
    print(f"Overall Confidence: {confidence}")
    print(f"\nWord-by-word breakdown:")
    print("-" * 40)
    
    for i in range(len(words)):
        partial = " ".join(words[:i+1])
        _, word_prob = classify(partial)
        print(f"  {words[i]:20s} → {word_prob:.3f}")
    
    print(f"{'='*70}\n")

# Test with the sample inputs
test_cases = [
    "kill you",
    "hlo",
    "I love you",
]

for text in test_cases:
    explain_with_classification(text)
