Tagging Guide

Each item is one row in inventory.csv with these columns:
item_id,name,tags,description,location_room,location_shelf,quantity,expiry

item_id: P001, P002... for pantry items and G001, G002... for garage items. Never reuse an id.

name: brand and product as written on the package or tool, like "Cheerios" or "DeWalt 20V Cordless Drill".

tags: all lowercase, separated by semicolons with no spaces, like nuts;snack;baking. Use 2 to 5 tags.
- The first tag is the plain category word you would type to find it (cereal, drill, spice, tape).
- Add what it is used for (breakfast, baking, dinner, snack, power tool, hand tool).
- Add taste or type if it matters (sweet, salty, spicy, cordless).
- Add other names people call it (oatmeal and oats, beverage).
- Do not worry about plurals, the search handles nut and nuts.
- Do not repeat the whole name in the tags.

description: one short plain sentence about what it looks like or how it is stored. No commas.

location_room: Pantry or Garage for now.

location_shelf: the shelf as you would say it out loud, like "Shelf 3" or "Workbench Shelf 1". Pantry shelves count from the top.

quantity: a whole number.

expiry: YYYY-MM-DD, or leave blank if it does not expire.

Rules for the file
- No commas inside any field because it is a csv.
- One item per row, one row per type of item (not per can).
- Before saving a new item ask: what would I type when I am looking for this? If that word is not in the name or tags, add it.
