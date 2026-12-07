# Data Description

## What is in this folder

- `inventory.csv`: the searchable inventory, one row per type of item.
- `tagging_guide.md`: the rules used to write the tags and other columns.
- The test queries are in `../queries/test_queries.md`.

## About the data

The inventory has **112 items**: 72 in the Pantry (ids `P001` to `P072`) and 40 in the Garage (ids `G001` to `G040`). It is **example data written for this project**, built to look like a real home pantry and garage. It is not a record of a real household. Shelf numbers are made up. To use your own home, replace the rows and keep the same columns.

## Columns

| Column | What it holds | Example |
|---|---|---|
| `item_id` | Unique id. `P` for pantry, `G` for garage, then three digits. | `G001` |
| `name` | Brand and product name. | `DeWalt 20V Cordless Drill` |
| `tags` | 2 to 5 lowercase words separated by semicolons, with no spaces. The first tag is the plain category word. | `drill;power tool;cordless;tool` |
| `description` | One short plain sentence. No commas. | `Yellow and black cordless drill with battery` |
| `location_room` | `Pantry` or `Garage` for now. | `Garage` |
| `location_shelf` | Where in the room the item is. Pantry shelves count from the top. | `Workbench Shelf 1` |
| `quantity` | A whole number. | `1` |
| `expiry` | `YYYY-MM-DD`, or blank if it does not expire. | `2027-03-01` |

Search only reads `name`, `tags`, and `description`. A match in the name counts 3 times, tags 2 times, and the description 1 time.

## Rules for the file

- No commas inside any field, because it is a CSV file.
- One row per type of item, not per can or box.
- The full rules are in `tagging_guide.md`.
- To add or change items safely, use `python -m src.inventory_editor`, which checks these rules.

## Test queries

`../queries/test_queries.md` has 15 test queries. Each one is a `Query:` line followed by an `Expected Output:` line that lists the item ids that are right answers. The queries cover exact names ("almonds"), categories ("cereal", "wrench"), typos ("cinamon", "cereel"), and words that are not in the data ("drink", "dessert"). The right answers were chosen by the project author from the item tags, so they are not an independent judgment.
