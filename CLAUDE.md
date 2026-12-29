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
- Shared with the general app by the owner's request: the Inter font, item names shown with one capital per word (trade abbreviations such as PET and 10PK stay in capitals; the sent order keeps the file's capitals), and the single sideways-scrolling filter row (In order, category, subcategory, supplier, brand, division, sort, with Clear). This app keeps its own green colors.
- Both apps have a dropdown beside the search bar (All, Item, Brand, Supplier) that limits what a search looks through. In the general app, Brand falls back to the product group when the file has no brand column.
- Both apps also have, kept on the device only: starred "My usuals" (a filter beside In order), "Past orders" (an order is saved whenever it is emailed, texted, copied or downloaded; "Order this again" reloads it), a case-break hint that offers to turn full cases of bottles into cases, and a "Process Runner File" button that shares or downloads the order as a CSV in the rep's Process Runner upload layout. Its eleven columns and their order were given by the owner (`PR_HEADERS` in each app): document type always ZBTO, sold-to and ship-to both the customer number, requested delivery the next business day, customer reference, pricing date and sales order # blank, then material number, quantity, sales unit (CS or BTL, one row each) and item description. The file is named for the store (or the typed account in the general app) and the date. The sent message and the email subject state how many manual (typed-in) items the order has. When the file itself is shared, a short note with the same count goes along as the message text, and the count is also in the file name (for example `... 2026-12-29 (2 manual).csv`), because some mail apps drop the note. Typed-in items go at the bottom of the file; the add-item form has an optional item number, which fills the material number, and it is blank otherwise (the owner asked for this). Storage keys: `orderpad.favs.v1` and `orderpad.history.v1` here, `orderpad.general.favs.v1` and `orderpad.general.history.v1` in the general app. Keep them readable when changing the apps.
- `sw.js` at the site root is a service worker for both apps: network first with a saved copy as fallback, so the apps open with no signal after one visit. Because it is network first, a normal push still reaches users.
- The in-progress order is saved in the browser's localStorage under `orderpad.v1`. Keep that key and its shape working when changing the app.
- Everything in this repository and on the site is public.

## Testing

Build the data, serve the folder, and check at a 390px-wide viewport:

    python build_data.py data/order-sheet.xlsx data.json
    python -m http.server 8000

## The general order pad (`general/`)

A second app at https://nickle74.github.io/store-order-pad/general/ for any account. It uses the Airtable look from the public `design-md/airtable/DESIGN.md` (white canvas, near-black buttons, Inter in place of the licensed Haas font); those styles are the last block of its stylesheet, layered over the original layout rules. The header and the review ticket's title band are burgundy (`--header-bg`). Dark mode follows the phone's setting and can be switched with the round button in the header (saved in localStorage as `orderpad.theme`); every color goes through the tokens at the top of that block, with light values first and dark values after.

- `general/index.html`: the app. No store picker; the buyer types the account on the review screen. Division is a dropdown. Filters are four dropdowns (category, subcategory, supplier, brand) that narrow each other, plus an In Order toggle and a Clear button; the owner asked for dropdowns in place of the earlier chips. They sit in one sideways-scrolling row to leave the most room for the item list; keep it to one row.
- `general/build_data.py`: turns the owner's order-form CSV into `general/data.json`. The source since December 2026 is the rolling-12-month form in their Google Drive "Order Form" folder, named like `Order_Form Nov26 R12.csv`; they replace it each month with the new month. The script matches columns by name and also still reads the earlier `Order Pad.csv` layout.
- The rolling-12 form has no division, bottles-per-case, bottle-cost or brand columns. The app hides what the file lacks: the division dropdown, pack size, the price range and order estimate, and the case-break hint. It shows the PIM price tier on each item in place of a price, and offers product group and price tier as filters in place of brand. If the owner adds `Division`, `Bottles Per Case`, `Appx Btl Cost` or `Brand` columns, those features return with no code change.
- Bottle shots: tapping an item's name opens a sheet with a large picture (when one exists), details and the steppers. Pictures are `general/img/<12-digit UPC>.webp`, copied by the build script from the owner's `Nickle74/price-checker` repository (`docs/img`), and matched on the file's UPC column. UPCs that Excel rounded to scientific notation cannot be matched; the owner is working on a CSV with UPCs as text. The owner chose this tap-to-view layout over thumbnails in rows because only a minority of items have pictures.
- Pricing links (both apps): the header has a "Click here for pricing" link to the owner's ordering site (`https://shop.sgproof.com/?login=true`), and every item number links to that site's search for the number (`PRICING_SEARCH` in `general/index.html`, `.../sgws/en/usd/search?text=<item number>`). The search shows nothing to signed-out visitors, so whether item numbers match there could only be checked by the owner while signed in.
- The header shows the data month (for example "12 months through Nov 2026"), taken from the file name.
- `general/data.json` is committed, because the CSV holds sales volumes the owner does not want public. It carries no volumes: only each item's rank by 9L cases within its subcategory, an overall popularity position, and the change against last year.
- Prices show as an estimate range: bottle cost minus 10% to plus 10%, each rounded to the dollar.
- To refresh each month: download the newest `Order_Form ... R12.csv` from the Drive folder, clone `Nickle74/price-checker` for its pictures, run `python general/build_data.py <csv> general/data.json "<its Drive file name>" <price-checker>/docs/img` (the name supplies the data month), check the item count and the header date, commit and push. Do not commit the CSV.
