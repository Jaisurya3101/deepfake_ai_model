from inference.predict import classify

def explain(sentence):
    words = sentence.split()
    for i in range(len(words)):
        partial = " ".join(words[:i+1])
        label, prob = classify(partial)
        print(words[i], "→", prob)
