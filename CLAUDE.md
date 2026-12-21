# Store order pad

A phone and tablet order form for a buyer who orders for a group of liquor stores. It is a static site on GitHub Pages: https://nickle74.github.io/store-order-pad/

## How it fits together

- `index.html`: the whole app (HTML, CSS and plain JavaScript, no build step, no libraries).
- `data/order-sheet.xlsx`: the source data. The owner replaces this file to update items and sales.
- `build_data.py`: turns the `Order Pad` tab of the Excel file into `data.json` (stores, items, per-store lines).
- `.github/workflows/publish.yml`: on every push to `main`, builds `data.json` and deploys the site. `data.json` is not committed.

Pushing to `main` is the deploy. It takes about a minute; check with `gh run list`.

## Decisions already made

- The buyer picks a store, sets case (CS) and bottle (BTL) quantities, and can add items that are not on the form.
- One order can span several stores. It is sent as one message with a blank recipient (Email, Text or Copy). There is no per-division routing and no rep contact list in the app.
- Sent order format: each account, then each division as a heading, then one line per item: `Item name - size - pack - #item number - quantity`. Typed-in items go in a `NOT ON FORM` block. No supplier names.
- Item rows show cost, retail and cases against last year. Warehouse inventory is hidden for now (the data is still in `data.json`).
- Layout is tuned for phones: short header, CS and BTL steppers stacked on the right of each row.
- The in-progress order is saved in the browser's localStorage under `orderpad.v1`. Keep that key and its shape working when changing the app.
- Everything in this repository and on the site is public.

## Testing

Build the data, serve the folder, and check at a 390px-wide viewport:

    python build_data.py data/order-sheet.xlsx data.json
    python -m http.server 8000
