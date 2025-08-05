import os

def load_regulations_text(folder_path="regulations"):
    """
    Loads regulation .txt files (ITAR, 10 CFR 810, EAR) from the given folder path.
    Returns a dictionary with keys: 'itar', '10cfr810', 'ear'
    """
    filenames = {
        "itar": "itar.txt",
        "10cfr810": "10cfr810.txt",
        "ear": "ear.txt"
    }

    regulations = {}

    for key, filename in filenames.items():
        path = os.path.join(folder_path, filename)
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                regulations[key] = f.read()

    return regulations
