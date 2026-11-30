# Photo Book Creator

Reusable local Python tool for travel books. The included Central Asia / Tashkent project is reconstructed from the existing ten-page review PDF using its selected photo numbers and text. It is a draft, not historical verification. Other chapters are not included yet. The layout is a new approximation, not the original source code.

## Mac setup (once)
Install Python 3.11 or newer from python.org if needed. Open Terminal, type `cd ` (including the space), drag the unzipped Photo_Book_Creator folder into Terminal and press Return. Then run:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Build Tashkent
Run these from the same folder (activate the environment again in a new Terminal session):

```sh
python photo_book_generator.py --book books/central-asia/book.json --out output/central-asia --mode review
python photo_book_generator.py --book books/central-asia/book.json --out output/central-asia --mode final
python photo_book_generator.py --book books/central-asia/book.json --out output/central-asia --mode html
```

Find review.pdf, final.pdf, photo_register.csv and web/index.html inside output/central-asia in Finder. Open index.html in Safari. Print final.pdf from Preview, using US Letter landscape, fit to printable area. Draft review has an extra 110-point review strip and is not intended for printing. Save comments in Preview using File > Save; reopen to confirm. The yes/no controls are mutually exclusive. Extract saved form responses with:

```sh
python review_form.py output/central-asia/review.pdf output/central-asia/comments.json
```

Edit book.json to implement changes, then rebuild. Save a separate copy of the reviewed PDF first; rebuilding overwrites review.pdf. Reviews do not automatically change the book. The final PDF removes review fields by rebuilding, not flattening.

## New books and chapters
Duplicate books/central-asia into a differently named folder. Edit book.json with the new title and ordered pages. Each page has country, city, title, subtitle, text and photos (file relative to book folder, original, caption, selection and editing). Use 1–4 photos per page. Only include selected images in pages; use the optional manual selection CSV for undecided or discarded photos. The generated register covers placed images only. Keep originals backed up separately. Copy edited versions into photos; this tool fits images without cropping or generative edits. Change book_template.json for global formatting. Use a different output folder per book.

## GitHub and privacy
Create a private repository named Photo-Book-Creator. Upload the Python files, template, requirements, README, .gitignore, example JSON and blank selection CSV. Do not upload your personal book folder or output unless intentionally sharing with repository collaborators. .gitignore excludes personal files when using Git locally; it does not protect manual web uploads. Keep the local complete package backed up separately. GitHub Pages is not a private viewing solution for ordinary personal accounts. For invitation-only sharing, upload final.pdf to Google Drive or OneDrive and restrict to specific people with Viewer permission. For a web page, use an authenticated hosting service and deploy the entire web folder, including photos; this package does not implement login or hosting. Viewer access cannot prevent screenshots or all copying.

## Limitations
Built-in PDF fonts support common Western text; other scripts may need embedded fonts. Professional printer bleed, color profiles and binding gutters are not configured. Review historical claims and names before publication. The HTML and PDF layouts are related but not identical. No account or internet access is required to build after dependencies are installed.
