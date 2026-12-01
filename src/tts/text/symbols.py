"""Character inventory for English (Latin) and Hindi/Marathi (Devanagari)."""

PAD, BOS, EOS, UNK = "<pad>", "<bos>", "<eos>", "<unk>"
SPECIAL = [PAD, BOS, EOS, UNK]

LANGUAGES = {"en": 0, "hi": 1, "mr": 2}

PUNCT = list(" .,!?;:'\"-()।॥")
LATIN = list("abcdefghijklmnopqrstuvwxyz")
# Devanagari block U+0900..U+097F (covers Hindi and Marathi, incl. ळ)
DEVANAGARI = [chr(c) for c in range(0x0900, 0x0980)]

SYMBOLS = SPECIAL + PUNCT + LATIN + DEVANAGARI
SYMBOL_TO_ID = {s: i for i, s in enumerate(SYMBOLS)}
