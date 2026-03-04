import sys
import os

# Ensure we can import from the root directory
sys.path.append(os.path.dirname(__file__))

from inference.predict import classify

# Redirect stdout to a file because capturing it is failing
sys.stdout = open('output.txt', 'w', encoding='utf-8')


def process_file(filename="input.txt"):
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found.")
        return

    print(f"Processing '{filename}'...\n")
    print(f"{'Text':<30} | {'Label':<10} | {'Confidence':<10}")
    print("-" * 56)

    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            text = line.strip()
            if not text:
                continue
            
            label, prob = classify(text)
            print(f"{text:<30} | {label:<10} | {prob:.4f}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", default="input.txt", help="Path to input file")
    args = parser.parse_args()
    
    process_file(args.file)
