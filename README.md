# closet

Know what you own, what's clean, and what to wear.

You say what you're doing and what the weather is, and get a couple of outfits
in your style from what's actually clean. What you wear gets logged, so the
laundry state stays current and the analytics come for free.

**Status:** early. Only the inventory model exists so far.

## How the inventory works

Each distinct type of clothing is one entry with its own quantity. Adidas black
full-length socks and Under Armour black full-length socks are two entries. A
mixed group, such as home socks, is one entry that lists the kinds inside it.
A one-off piece, such as a jacket, is an entry with a quantity of 1.

Every piece is in one of three states:

| State | Meaning |
| --- | --- |
| `clean` | In its spot, ready to wear |
| `wear_again` | Worn, still fine to wear |
| `laundry` | In the hamper, washer or dryer |

After a wear, jeans, hoodies and jackets go to `wear_again`, and everything else
goes to `laundry`. An entry can override that. Nothing in `wear_again` has a wear
limit yet: jeans stay there until you say they need a wash.

See [`examples/inventory.json`](examples/inventory.json) for made-up sample data.

## Your data stays out of this repo

Photos, the real inventory and the wear log are personal. They belong in `data/`
or outside the repo, and `.gitignore` blocks `data/` and image files.

## Tests

No dependencies, Python 3.11 or newer. Tests run locally; there is no CI.

```sh
python3 -m unittest discover -s tests -t .
```

## Next

1. Inventory from photos, one category at a time
2. Closet layout, with a set spot for every entry
3. Outfit suggestions and the wear log
4. Resync from a closet photo when tracking drifts
5. Analytics: most and least worn, cost per wear, laundry forecast, gaps
