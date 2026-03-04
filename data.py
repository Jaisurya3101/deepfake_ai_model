import csv

train_data = []

with open("cyber_unsafe_large.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        train_data.append((row["text"], int(row["label"])))
