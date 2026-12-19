# Store order pad

A phone and tablet order form for the store buyer. It is published with GitHub Pages.

## Update the items, sales or rep contacts

1. Open the `data` folder on github.com.
2. Choose **Add file > Upload files** and upload the new Excel export **with the name `order-sheet.xlsx`**, so it replaces the old one.
3. Choose **Commit changes**. The site rebuilds itself in about two minutes.

The Excel file needs these tabs:

- **Order Pad**: the item rows, with the header on row 2 and the same columns as today.
- **Contacts**: `Division`, `Name`, `Email`, `Cell`. One row per division.
- **LastRun** (optional): the date of the data.

## Files

- `index.html`: the app.
- `build_data.py`: turns the Excel file into the `data.json` the app reads.
- `.github/workflows/publish.yml`: runs the build and publishes the site on every change.

Everything in this repository and on the site is public, including costs and rep contact details.
