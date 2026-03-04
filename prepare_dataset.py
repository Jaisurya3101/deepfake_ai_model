import os
import csv

os.makedirs("data", exist_ok=True)

src = "cyberbullying_tweets.csv"
dst = os.path.join("data", "cyber_unsafe_large.csv")

count = 0
with open(src, newline="", encoding="utf-8") as inf, open(dst, "w", newline="", encoding="utf-8") as outf:
    reader = csv.DictReader(inf)
    writer = csv.writer(outf)
    writer.writerow(["text", "label"])  # expected by training script

    for row in reader:
        # try a few common text column names
        text = row.get("tweet_text") or row.get("text") or row.get("tweet") or ""
        label_raw = row.get("cyberbullying_type") or row.get("label") or row.get("class")
        if label_raw is None:
            continue

        # map to binary: 0 = not_cyberbullying / safe, 1 = cyberbullying/unsafe
        label = 0 if str(label_raw).strip().lower() == "not_cyberbullying" else 1

        writer.writerow([text, label])
        count += 1

print(f"Wrote {count} rows to {dst}")
