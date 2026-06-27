# Plan: learncpp.com → EPUB Generator

## Context

The existing script in `src/learncpp-epub.py` already scrapes learncpp.com's homepage and builds a structured dict of chapters and lessons with their URLs. The goal is to extend it to:
1. Fetch each lesson page and extract the main article content
2. Assemble everything into a valid EPUB file with a proper nested table of contents and the provided cover image (`src/cover.jpg`)

---

## New Dependency

Install **ebooklib**, the standard Python EPUB library:

```
pip install ebooklib
```

Add a `requirements.txt` at the project root listing:
```
requests
beautifulsoup4
ebooklib
```

---

## Implementation

Rewrite `src/learncpp-epub.py` in-place with the following phases:

### Phase 1 — Scrape TOC (already exists, keep as-is)

The `chapters` list is already built correctly. No changes needed here.

### Phase 2 — Fetch lesson content

For each `subsection['href']`, fetch the page with `requests.get()` and extract the article body.

The main content on learncpp.com lessons lives inside:
```
div.entry-content
```
Strip any unwanted sub-elements (e.g. comment sections, quiz widgets) by calling `.decompose()` on them before serialising.

Return the inner HTML as a string.

Add a small polite delay (`time.sleep(0.5)`) between requests to avoid hammering the server.

### Phase 3 — Build EPUB with ebooklib

```python
from ebooklib import epub
```

**Book setup:**

```python
book = epub.EpubBook()
book.set_title("Learn C++")
book.set_language("en")
book.set_cover("cover.jpg", open("src/cover.jpg", "rb").read())
```

**Per chapter/lesson loop:**

For each `chapter` in `chapters`:
- Create an `epub.EpubHtml` item per subsection (file_name = `c{chapter_idx}_s{subsection_idx}.xhtml`)
- Set its `title`, `content` (the fetched HTML), and `lang = "en"`
- Add it to the book with `book.add_item(item)`

**TOC:**

Build a nested list of `epub.Section` + list-of-items:
```python
book.toc = [
    (epub.Section(chapter['title']), [item1, item2, ...]),
    ...
]
```

**Spine** (reading order):
```python
book.spine = ['nav', item1, item2, ...]  # flat list of all items in order
```

**Required NCX and Nav items:**
```python
book.add_item(epub.EpubNcx())
book.add_item(epub.EpubNav())
```

**Write output:**
```python
epub.write_epub("learncpp.epub", book)
```

---

## File Changes

| File | Action |
|------|--------|
| `src/learncpp-epub.py` | Rewrite in-place |
| `requirements.txt` | Create at project root |

---

## Verification

1. Run `pip install -r requirements.txt` in the `.venv`
2. Run `python src/learncpp-epub.py` — it will print progress and write `learncpp.epub`
3. Open `learncpp.epub` in an EPUB reader (e.g. Calibre, or the GNOME Books app) and verify:
   - Cover image appears
   - TOC is nested (chapter → lessons)
   - Lesson content is readable
