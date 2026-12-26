"""BUG 1: any 13 to 19 digit run is treated as a card number, so tracking numbers and phone pairs get masked too."""
import re
CARD = re.compile(r"(?<!\d)\d(?:[\s-]?\d){12,18}(?!\d)")


def find_cards(text):
    return [m.group(0) for m in CARD.finditer(text)]
