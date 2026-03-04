import sys
import os

# Redirect stdout to a file for logging, but also keep console output if possible
# Since we are in a weird environment, we will write to both stdout and a log file
class Tee(object):
    def __init__(self, name, mode):
        self.file = open(name, mode)
        self.stdout = sys.stdout
    def __del__(self):
        self.file.close()
    def write(self, data):
        self.file.write(data)
        self.stdout.write(data)
    def flush(self):
        self.file.flush()
        self.stdout.flush()

sys.stdout = Tee('interactive_log.txt', 'w')

# Ensure we can import from the root directory
sys.path.append(os.path.dirname(__file__))

from inference.predict import classify

print("Cyber Safety AI - Interactive Mode")
print("Enter text to analyze (or 'exit' to quit)")
print("-" * 40)

def main():
    while True:
        try:
            text = input("Enter text: ")
        except EOFError:
            break
            
        if text.strip().lower() == 'exit':
            break
            
        if not text.strip():
            continue

        label, prob = classify(text)
        print(f"Result: {label} (Confidence: {prob:.4f})")
        print("-" * 40)

if __name__ == "__main__":
    main()
