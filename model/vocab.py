from model.tokenizer import tokenize

def build_vocab(data):
    vocab = {}
    idx = 1
    for sentence, _ in data:
        for word in tokenize(sentence):
            if word not in vocab:
                vocab[word] = idx
                idx += 1
    return vocab
