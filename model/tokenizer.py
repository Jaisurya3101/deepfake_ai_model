import string

def tokenize(sentence):
    sentence = sentence.lower()
    for ch in string.punctuation:
        sentence = sentence.replace(ch, "")
    return sentence.split()
