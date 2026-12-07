import csv
import re

from src.config import DATA_PATH
from src.index import load_inventory

COLUMNS = ["item_id", "name", "tags", "description", "location_room",
           "location_shelf", "quantity", "expiry"]
# Item ids start with a letter for the room: P001 is a pantry item.
ROOM_PREFIX = {"Pantry": "P", "Garage": "G"}


def check_item(item):
    """
    This function checks that the values for an item follow the rules in the
    tagging guide. It stops with a clear message if one of them breaks a rule.
    Parameters:
        item - dictionary of column names and the new values to check
    Returns:
        None
    """
    for column, value in item.items():
        if "," in value:
            raise ValueError(f"The {column} cannot hold a comma")
    if "name" in item and not item["name"].strip():
        raise ValueError("The name cannot be empty")
    if "quantity" in item and not item["quantity"].isdigit():
        raise ValueError("The quantity must be a whole number")
    if item.get("expiry") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", item["expiry"]):
        raise ValueError("The expiry must look like 2027-03-01, or be blank")


def clean_tags(tags):
    """
    This function tidies a tag string so it follows the tagging guide. It
    makes the tags lowercase and removes extra spaces around the semicolons.
    Parameters:
        tags - string of tags separated by semicolons
    Returns:
        string of tidy tags separated by semicolons
    """
    return ";".join([t.strip() for t in tags.lower().split(";") if t.strip()])


def next_item_id(rows, room):
    """
    This function makes the next free item id for a room. If the pantry
    already has P001 to P072, the next id is P073.
    Parameters:
        rows - list of item dictionaries from load_inventory
        room - string holding the room name
    Returns:
        string holding the new item id
    """
    prefix = ROOM_PREFIX.get(room, room[:1].upper())
    numbers = [int(r["item_id"][1:]) for r in rows
               if r["item_id"].startswith(prefix) and r["item_id"][1:].isdigit()]
    return f"{prefix}{max(numbers, default=0) + 1:03d}"


def write_inventory(path, rows):
    """
    This function saves all the items back to the inventory file.
    Parameters:
        path - Path or string holding the file name and file type
        rows - list of item dictionaries to save
    Returns:
        None
    """
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def add_item(path, item):
    """
    This function adds a new item to the inventory file. It gives the item
    the next free id for its room.
    Parameters:
        path - Path or string holding the file name and file type
        item - dictionary with name, tags, description, location_room,
               location_shelf, quantity, and expiry
    Returns:
        string holding the new item id
    """
    rows = load_inventory(path)
    new_item = {column: item.get(column, "").strip() for column in COLUMNS}
    new_item["tags"] = clean_tags(new_item["tags"])
    check_item(new_item)
    new_item["item_id"] = next_item_id(rows, new_item["location_room"])
    rows.append(new_item)
    write_inventory(path, rows)
    return new_item["item_id"]


def edit_item(path, item_id, changes):
    """
    This function changes one or more columns of an item that is already in
    the inventory file. The item id itself cannot be changed.
    Parameters:
        path - Path or string holding the file name and file type
        item_id - string holding the id of the item to change
        changes - dictionary of column names and their new values
    Returns:
        None
    """
    if "item_id" in changes or any(c not in COLUMNS for c in changes):
        raise ValueError("Only the existing columns can be changed, and not item_id")
    if "tags" in changes:
        changes["tags"] = clean_tags(changes["tags"])
    check_item(changes)
    rows = load_inventory(path)
    for row in rows:
        if row["item_id"] == item_id:
            row.update(changes)
            write_inventory(path, rows)
            return
    raise ValueError(f"No item with the id {item_id}")


def main():
    """
    This function runs a small console menu for adding and editing items. It
    asks the user questions, then saves the answers to the inventory file.
    It stops when the user types nothing.
    Parameters:
        None
    Returns:
        None
    """
    while True:
        choice = input("add or edit? (a/e, blank to quit) ").strip().lower()
        if not choice:
            break
        try:
            if choice == "a":
                item = {c: input(f"{c}: ") for c in COLUMNS[1:]}
                print("Added", add_item(DATA_PATH, item))
            elif choice == "e":
                item_id = input("item_id: ").strip()
                column = input("column to change: ").strip()
                edit_item(DATA_PATH, item_id, {column: input("new value: ").strip()})
                print("Saved")
        except (ValueError, FileNotFoundError) as error:
            print(error)  # show the problem and ask again


if __name__ == "__main__":
    main()
