import sys
import os
print("Stdout check")
sys.stderr.write("Stderr check\n")

print(f"CWD: {os.getcwd()}")
print(f"__file__: {__file__}")

try:
    import numpy
    print(f"Numpy: {numpy.__version__}")
except ImportError as e:
    print(f"Numpy failed: {e}")

try:
    # Try the path manipulation from train.py
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from model.tokenizer import tokenize
    print("Model import successful")
except Exception as e:
    print(f"Model import failed: {e}")
