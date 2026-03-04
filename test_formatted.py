from inference.predict import classify

# Harmful keywords for filtering
HARMFUL_KEYWORDS = {
    "kill", "fuck", "die", "hate", "idiot", "stupid", "useless",
    "bitch", "asshole", "shit", "retarded", "loser", "ugly",
    "dumb", "freak", "moron", "disgusting", "pathetic", "worthless",
}

def filter_text(text):
    """Replace harmful words with asterisks."""
    words = text.lower().split()
    filtered = []
    for word in words:
        if word in HARMFUL_KEYWORDS:
            filtered.append("*" * len(word))
        else:
            filtered.append(word)
    return " ".join(filtered)

def get_suggestion(label, confidence):
    """Generate suggestion based on classification."""
    if label == "Safe":
        return "[SAFE] Your message is safe!"
    elif confidence >= 0.8:
        return "[WARNING] This message contains severe harmful content. Please use respectful language."
    elif confidence >= 0.5:
        return "[WARNING] Please use more respectful and non-harmful language."
    else:
        return "[WARNING] Your message may contain inappropriate content."

def analyze_text(text):
    """Analyze text with comprehensive output."""
    # Get main classification
    label, confidence = classify(text)
    
    # Get word-level scores
    words = text.split()
    
    print("\n" + "="*50)
    print("INPUT ANALYSIS")
    print("="*50)
    print(f"Original Text : {text}")
    
    # Show filtered text if unsafe
    if label == "Unsafe":
        filtered = filter_text(text)
        print(f"Filtered Text : {filtered}")
    
    # Show result with status
    result_status = "HARASSMENT DETECTED" if label == "Unsafe" else "SAFE"
    print(f"Result        : {result_status}")
    print(f"Confidence    : {confidence:.2f}")
    
    # Show word analysis
    print("\nWORD ANALYSIS:")
    print("-" * 40)
    for i in range(len(words)):
        partial = " ".join(words[:i+1])
        _, word_prob = classify(partial)
        print(f"{words[i]:15s} -> {word_prob:5.3f}")
    
    # Show suggestion
    print("\nSUGGESTION:")
    print(get_suggestion(label, confidence))
    print("="*50 + "\n")

# Test cases
test_cases = [
    "kill you idiot",
    "kill you",
    "hello friend",
]

print("Cyber Safety AI - Harassment Detection System")
print("Testing with sample inputs...\n")

for text in test_cases:
    analyze_text(text)
