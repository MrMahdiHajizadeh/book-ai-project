def count_words(text: str) -> int:
    return len([part for part in text.split() if part.strip()])
