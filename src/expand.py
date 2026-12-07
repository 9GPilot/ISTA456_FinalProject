# Hand-made map from a word people type to related words in the inventory.
# Add a line here to teach the search a new synonym.
SYN = {
    "snack": ["nuts", "chips", "crackers", "granola"],
    "breakfast": ["cereal", "oatmeal", "jam", "coffee"],
    "sweet": ["sugar", "honey", "chocolate", "jam"],
    "dessert": ["chocolate", "cookies"],
    "drink": ["beverage", "coffee", "tea"],
    "cereal": ["flakes", "bran", "cheerios"],
    "noodles": ["pasta", "spaghetti", "penne"],
    "pasta": ["spaghetti", "penne", "noodles"],
    "lunch": ["sandwich", "soup", "peanut"],
    "dinner": ["pasta", "rice", "soup", "beans"],
    "salty": ["chips", "pretzels", "crackers"],
    "oil": ["olive", "vegetable"],
}


def expand_query(words):
    """
    This function looks at each word and checks the SYN dictionary for
    related words. For example snack gives nuts, chips, and crackers. The
    original words are not included in the answer.
    Parameters:
        words - list of word strings from the user
    Returns:
        list of extra word strings, empty if there are none
    """
    extra = []
    for w in words:
        extra += SYN.get(w, [])
    return extra
