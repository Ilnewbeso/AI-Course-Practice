import re
from collections import Counter
import string

def count_words(text):
    if not text or not isinstance(text, str):
        return 0
    words = [word for word in re.split(r'\s+', text.strip()) if word]
    return len(words)

def count_sentences(text):
    if not text or not isinstance(text, str):
        return 0
    sentences = re.split(r'[.!?]+', text)
    sentences = [s for s in sentences if s.strip()]
    return len(sentences)

def average_word_length(text):
    if not text or not isinstance(text, str):
        return 0
    words = [word for word in re.split(r'\s+', text.strip()) if word]
    
    if not words:
        return 0
    total_chars = sum(len(word) for word in words)
    return total_chars / len(words)

def top_n_words(text, n=5):
    if not text or not isinstance(text, str) or n <= 0:
        return []
    text = text.lower()
    for punctuation in string.punctuation:
        text = text.replace(punctuation, ' ')
    words = [word for word in re.split(r'\s+', text) if word]
    word_counts = Counter(words)
    return word_counts.most_common(n)