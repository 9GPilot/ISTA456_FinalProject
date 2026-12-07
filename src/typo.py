from rapidfuzz import process, fuzz


def fix_typos(words, vocab, cutoff=80):
    """
    This function checks each word to see if it is a real word from the
    inventory. If it is not, it looks for the closest real word and swaps it
    in, but only if the two words look close enough. This turns cinamon into
    cinnamon.
    Parameters:
        words - list of word strings to check
        vocab - list of real word strings from the inventory
        cutoff - number from 0 to 100, how close a match has to be
    Returns:
        list of word strings with the typos fixed
    """
    known = set(vocab)  # a set is fast for the "is it already real?" check
    fixed = []
    for w in words:
        if w not in known:
            # fuzz.ratio compares whole words only. The default scorer also
            # allows partial matches, which once turned "drink" into "in".
            match = process.extractOne(w, vocab, scorer=fuzz.ratio, score_cutoff=cutoff)
            if match:
                w = match[0]
        fixed.append(w)
    return fixed
