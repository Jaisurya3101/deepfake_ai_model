Cyber Safety AI Project

This project detects unsafe language including cyber harassment,
stalking behavior, manipulative language, and child safety risks.
The system is built from scratch using a custom RNN model without
pretrained NLP libraries.

Features:
- Large CSV dataset
- Context-aware detection
- Negation & metaphor handling
- Stalking & grooming patterns
- Offline CLI-based inference

## Usage

### Interactive Mode
Run the interactive tool to chat with the AI and check text in real-time:
```bash
python check_text.py
```
(Type 'exit' to quit)

### Batch File Processing
Analyze a text file (default: input.txt):
```bash
python process_file.py --file input.txt
```
Results are saved to `output.txt`.

