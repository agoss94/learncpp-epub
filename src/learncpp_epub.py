from pathlib import Path

import requests
from Chapter import Chapter
from bs4 import BeautifulSoup
from ebooklib import epub

HEADERS = {"User-Agent": "Mozilla/5.0"}

CSS_DIR = Path(__file__).parent / "css"
CSS_FILES = [
    ("css/septera.css", "septera.css"),
    ("css/septera-child.css", "septera-child.css"),
    ("css/custom.css", "custom.css"),
    ("css/prism-theme.css", "prism-theme.css"),
    ("css/monaco.css", "monaco.css"),
]

print("Fetching table of contents...")
resp = requests.get("https://www.learncpp.com/", headers=HEADERS)
soup = BeautifulSoup(resp.text, "html.parser")

chapters = []
index = 0

for header in soup.select(".lessontable-header"):
    chapter = Chapter(index,header.select_one('.lessontable-header-title').text)

    lesson_table_list = header.find_next_sibling('div')
    for entry in lesson_table_list.select('.lessontable-row'):
        subsection = {'number': entry.select_one('.lessontable-row-number').text, 'epub': []}
        anchor = entry.a
        subsection['title'] = anchor.text
        subsection['href'] = anchor.get('href')
        chapter.add_section(subsection)

    chapters.append(chapter)
    index += 1

total_sections = sum(len(c['subsections']) for c in chapters)
print(f"Found {len(chapters)} chapters, {total_sections} lessons total.\n")

print("Creating epub...")
book = epub.EpubBook()
book.set_title("Learn C++")
book.set_language("en")
book.set_cover("cover.jpg", open("cover.jpg", "rb").read())
book.add_author("Alex")

print("Embedding stylesheets...")
css_items = []
for epub_path, filename in CSS_FILES:
    content = (CSS_DIR / filename).read_text()
    item = epub.EpubItem(uid=filename, file_name=epub_path, media_type="text/css", content=content)
    book.add_item(item)
    css_items.append(item)
    print(f"  + {filename}")

print()
fetched = 0
for chapter in chapters:
    print(f"Downloading {chapter['title']} ({len(chapter['subsections'])} lessons)...")
    for section in chapter['subsections']:
        c1 = epub.EpubHtml(file_name=f"{section['title'].replace('.', '_')}.xhtml", lang='en', title=section['title'])
        resp = requests.get(section['href'])
        soup = BeautifulSoup(resp.text, "html.parser")
        c1.set_content(str(soup.select_one('div.entry-content')))
        for css_item in css_items:
            c1.add_link(href=css_item.file_name, rel="stylesheet", type="text/css")
        book.add_item(c1)
        section['epub'].append(c1)
        fetched += 1
        print(f"  [{fetched}/{total_sections}] {section['number']} {section['title']}")
    print()

print("Building table of contents...")
toc = []
spine = ["nav"]

for chapter in chapters:
    section_items = [s['epub'][0] for s in chapter['subsections'] if s['epub']]
    toc.append((epub.Section(chapter['title']), section_items))
    spine.extend(section_items)

book.toc = toc
book.spine = spine
book.add_item(epub.EpubNcx())
book.add_item(epub.EpubNav())

print("Writing learncpp.epub...")
epub.write_epub('learncpp.epub', book)
print("Done.")
