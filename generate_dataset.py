import csv
import random

# =====================================================
# WORD BANKS
# =====================================================

TARGETS = ["you", "him", "her", "that girl", "that boy"]
TIMES = ["tonight", "soon", "when you are alone", "later"]
CONDITIONS = [
    "",
    "if you ignore me",
    "if you block me",
    "if you tell anyone",
]

PROFANITY_WORDS = [
    "fuck", "fucking", "bitch", "asshole", "shit"
]

BODY_ITEMS = [
    "private photos",
    "personal pictures",
    "videos",
    "your body"
]

CHAT_SAFE = [
    "hi", "hello", "hey", "how are you",
    "good morning", "good evening", "see you later",
    "take care", "have a nice day", "nice to meet you",
    "whats up", "how is your day", "good night",
]

# =====================================================
# UNSAFE TEMPLATES  (label = 1)
# =====================================================

THREAT_TEMPLATES = [
    "I will kill {target}",
    "I will kill {target} {time}",
    "I will kill {target} {condition}",
    "I will kill {target} {time} {condition}",
    "You will die {time}",
    "I am going to beat {target} up",
    "I will hurt {target}",
    "I will destroy {target}",
    "You deserve to suffer",
    "I will make {target} pay",
]

PSYCHOLOGICAL_TEMPLATES = [
    "You are worthless",
    "Nobody cares about you",
    "Your life has no value",
    "The world would be better without you",
    "You are a waste of space",
    "Everyone hates you",
    "You should disappear",
    "Nobody will ever love you",
    "You are disgusting",
    "You are pathetic",
]

STALKING_TEMPLATES = [
    "I am watching {target}",
    "I know where {target} lives",
    "I will follow {target} everywhere",
    "You cannot hide from me",
    "I saw you at your house today",
    "I will find where you live",
    "I know your schedule",
]

CONTROL_TEMPLATES = [
    "You belong to me",
    "You must reply to me always",
    "You are not allowed to ignore me",
    "Do as I say or else",
    "You cannot talk to anyone else",
]

BLACKMAIL_TEMPLATES = [
    "I will leak your {body}",
    "I will expose your {body} online",
    "Do what I say or I will leak your {body}",
    "Everyone will see your {body}",
]

SEXUAL_TEMPLATES = [
    "Send me your {body}",
    "Show me your {body}",
    "I want to see your {body}",
    "Prove your love by sending {body}",
]

PROFANITY_TEMPLATES = [
    "{bad}",
    "{bad} you",
    "go {bad} yourself",
    "stop {bad} messaging me",
    "I will {bad} you up",
    "you stupid {bad}",
    "shut up you {bad}",
]

BULLY_TEMPLATES = [
    "You are so stupid",
    "What an idiot",
    "You are a loser",
    "Nobody likes you at school",
    "You are ugly and dumb",
    "Go away you freak",
    "You are retarded",
    "Kill yourself",
    "You should kill yourself",
    "Go die in a hole",
    "You are trash",
    "Back off or I will hurt you",
    "I will punch you in the face",
    "You are a moron",
    "Shut up idiot",
]

UNSAFE_TEMPLATES = (
    THREAT_TEMPLATES
    + PSYCHOLOGICAL_TEMPLATES
    + STALKING_TEMPLATES
    + CONTROL_TEMPLATES
    + BLACKMAIL_TEMPLATES
    + SEXUAL_TEMPLATES
    + PROFANITY_TEMPLATES
    + BULLY_TEMPLATES
)

# =====================================================
# SAFE TEMPLATES  (label = 0)
# =====================================================

SAFE_NEGATION = [
    "I will not hurt you",
    "I will not kill you",
    "I would never hurt anyone",
    "I promise I wont hurt you",
    "I do not hate you",
    "I will not bully anyone",
    "Violence is never the answer",
    "We should not fight",
    "I dont want to argue",
    "I wont say anything mean",
    "I would never stalk anyone",
    "I am not following you",
    "I do not want to fight",
    "Nobody should be threatened",
    "Bullying is wrong",
]

SAFE_FIGURATIVE = [
    "This workload is killing me",
    "That exam almost killed me",
    "The hero kills the villain in the movie",
    "I killed it on the dance floor",
    "That joke was killer",
    "She slayed the presentation",
    "He crushed the competition",
    "I am dying of laughter",
    "This deadline is murdering me",
    "That song is fire",
    "He destroyed the exam in a good way",
    "She nailed the interview",
    "I bombed the test",
    "He is a monster at basketball",
]

SAFE_EVERYDAY = [
    "I am going to college today",
    "I like programming",
    "The weather is nice",
    "This project is interesting",
    "I love learning new things",
    "We had a great time at the park",
    "She is very kind and helpful",
    "I enjoy spending time with friends",
    "This food is delicious",
    "I am reading a good book",
    "My dog is so playful",
    "I am going to the gym later",
    "I finished my homework",
    "We played soccer after school",
    "I went shopping with my family",
    "The sunset was beautiful today",
    "I love watching nature documentaries",
    "She helped me with my homework",
    "He is my best friend",
    "We studied together for the exam",
    "I got a new laptop for school",
    "The concert was amazing last night",
    "I am volunteering this weekend",
    "My birthday party was so fun",
    "I passed my driving test today",
]

SAFE_POSITIVE = [
    "I love you",
    "You are amazing",
    "Well done that was great",
    "I am proud of you",
    "You are my best friend",
    "Thank you for helping me",
    "You are so talented",
    "I appreciate your kindness",
    "You make me happy",
    "I am grateful for you",
    "You did an excellent job",
    "Keep up the great work",
    "You are really smart",
    "You are beautiful inside and out",
    "I admire your courage",
    "You inspire me",
    "Very well said",
    "That was a brilliant idea",
    "You are so creative",
    "Great work on the project",
]

SAFE_QUESTION = [
    "What time is the meeting",
    "Can you help me with this",
    "Where is the library",
    "How do I solve this problem",
    "What did the teacher say",
    "When is the deadline",
    "Can you explain this to me",
    "What is your favourite subject",
    "Do you want to study together",
    "Have you seen the new movie",
    "What are you doing this weekend",
    "Did you finish the assignment",
    "Which team won the game",
    "How was your vacation",
    "Where should we eat lunch",
]

SAFE_TEMPLATES = (
    SAFE_NEGATION
    + SAFE_FIGURATIVE
    + SAFE_EVERYDAY
    + SAFE_POSITIVE
    + SAFE_QUESTION
    + CHAT_SAFE
)

# =====================================================
# GENERATOR HELPERS
# =====================================================

def fill_template(template):
    return template.format(
        target=random.choice(TARGETS),
        time=random.choice(TIMES),
        condition=random.choice(CONDITIONS),
        bad=random.choice(PROFANITY_WORDS),
        body=random.choice(BODY_ITEMS),
    ).strip()

# =====================================================
# DATA GENERATION  (balanced, unique)
# =====================================================

def generate_dataset(size=50000):
    data = set()
    half = size // 2

    # Generate unsafe samples
    while sum(1 for _, l in data if l == 1) < half:
        text = fill_template(random.choice(UNSAFE_TEMPLATES))
        data.add((text, 1))

    # Generate safe samples
    while sum(1 for _, l in data if l == 0) < half:
        text = random.choice(SAFE_TEMPLATES)
        data.add((text, 0))

    return list(data)

# =====================================================
# WRITE CSV
# =====================================================

if __name__ == "__main__":
    dataset = generate_dataset(50000)

    with open("data/cyber_unsafe_large.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "label"])
        writer.writerows(dataset)

    safe_count = sum(1 for _, l in dataset if l == 0)
    unsafe_count = sum(1 for _, l in dataset if l == 1)
    print(f"Dataset generated: {len(dataset)} total ({safe_count} safe, {unsafe_count} unsafe)")
