# Working Notes

## 1. Selectors I found

**Entertainment section** (`/entertainment`):

* Article card: `.category-wrapper > .category`
* Title: `h2 a`
* Author: `.author-name a`
* Image: `img` inside `.category-image`
* Image URL: check `data-src` first, then `src`
* Category: `.category-name a` from the page header

**Cartoon of the Day**:

* I still need to inspect `/cartoon` and find the correct selectors before adding it.

## 2. What I asked the AI

I first asked AI to create a Playwright scraper for eKantipur that extracts 5 entertainment articles and the Cartoon of the Day.

The first code used guessed selectors. It ran without errors, but the output was incorrect.

After that, I copied the actual HTML from Chrome DevTools and asked AI to rewrite the scraper using the real HTML structure.

## 3. One thing it got wrong

**What it did wrong:**
The first AI-generated code used selectors that were not actually present on the website.

**How I noticed:**
I checked `output.json` and found that `image_url` and `author` were `null`. The cartoon image was also incorrect and showed the website logo.

**What I changed:**
I opened Chrome DevTools and inspected the actual article HTML. I found the correct selectors, such as `.category-wrapper > .category` and `.category-image`. I also changed the image extraction to check `data-src` first because eKantipur uses lazy-loaded images.

