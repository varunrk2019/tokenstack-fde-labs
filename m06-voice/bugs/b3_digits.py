"""BUG 3: the digit table only knows the textbook words. Callers say 'oh' for zero; STT writes 'for' for four."""
DIGIT = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9"}


def spoken_digits(text):
    """'one oh oh one' -> '1001'. Returns the longest run of digit words."""
    best = cur = ""
    for w in text.lower().split():
        if w in DIGIT:
            cur += DIGIT[w]; best = max(best, cur, key=len)
        else:
            cur = ""
    return best
