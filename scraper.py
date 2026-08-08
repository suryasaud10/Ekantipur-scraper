"""
Target: https://ekantipur.com

Both extraction functions use selectors taken directly from DevTools
inspection of the live site (/entertainment and /cartoon).
"""
import json
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright

BASE_URL = "https://ekantipur.com"


def extract_entertainment_news(page) -> list[dict]:
    """Extract the top 5 article cards from the entertainment section.

    Real structure confirmed via DevTools on /entertainment:
      .category-wrapper > .category             (one card)
        .category-description h2 a              -> title
        .category-description .author-name a    -> author (0, 1, or 2 <a> tags)
        .category-image img                     -> image: data-src if lazy,
                                                    else src (some cards load
                                                    eagerly with class="loaded",
                                                    others lazily with
                                                    class="lazy" + data-src)
    """
    page.goto(f"{BASE_URL}/entertainment", wait_until="domcontentloaded")
    page.wait_for_selector(".category-wrapper > .category")

    # The category label ("मनोरञ्जन") isn't repeated per card in this listing,
    # it's shown once in the section header — read it from there instead of
    # hardcoding the string, so it's still page-derived not a literal.
    category = page.locator(".category-name a").first.inner_text().strip()

    cards = page.locator(".category-wrapper > .category").all()

    results = []
    for card in cards[:5]:
        title_el = card.locator(".category-description h2 a").first
        title = title_el.inner_text().strip()

        # Author may be missing entirely, or have 1-2 <a> tags inside author-name
        author_links = card.locator(".category-description .author-name a")
        author_count = author_links.count()
        if author_count == 0:
            author = None
        else:
            author = ", ".join(
                author_links.nth(i).inner_text().strip() for i in range(author_count)
            )

        # Lazy-loaded cards keep the real URL in data-src, not src
        img_el = card.locator(".category-image img").first
        raw_src = img_el.get_attribute("data-src") or img_el.get_attribute("src")
        image_url = urljoin(BASE_URL, raw_src) if raw_src else None

        results.append({
            "title": title,
            "image_url": image_url,
            "category": category,
            "author": author,
        })

    return results


def extract_cartoon_of_the_day(page) -> dict:
    """Extract the Cartoon of the Day: title, image_url, author.

    Real structure confirmed via DevTools on /cartoon:
      .cartoon-wrapper                 (one cartoon card; the first one in
                                        the list is the most recent, i.e.
                                        "of the day" — confirmed by its date
                                        matching the top entertainment story)
        .cartoon-image img             -> image: data-src if lazy, else src
        .cartoon-description p         -> combined "Title - Author" text,
                                          e.g. "गजब छ बा! - अविन". The author
                                          half is sometimes blank.
    """
    page.goto(f"{BASE_URL}/cartoon", wait_until="domcontentloaded")
    page.wait_for_selector(".cartoon-wrapper")

    first_card = page.locator(".cartoon-wrapper").first

    img_el = first_card.locator(".cartoon-image img").first
    raw_src = img_el.get_attribute("data-src") or img_el.get_attribute("src")
    image_url = urljoin(BASE_URL, raw_src) if raw_src else None

    caption = first_card.locator(".cartoon-description p").first.inner_text().strip()

    # Caption combines title and author as "Title - Author"; author half
    # can be empty (trailing " - " with nothing after it)
    if " - " in caption:
        title_part, author_part = caption.split(" - ", 1)
    else:
        title_part, author_part = caption, ""

    return {
        "title": title_part.strip() or None,
        "image_url": image_url,
        "author": author_part.strip() or None,
    }


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # flip to True once verified
        page = browser.new_page()

        entertainment_news = extract_entertainment_news(page)
        cartoon_of_the_day = extract_cartoon_of_the_day(page)

        browser.close()

    output = {
        "entertainment_news": entertainment_news,
        "cartoon_of_the_day": cartoon_of_the_day,
    }

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Wrote output.json — {len(entertainment_news)} entertainment articles, "
          f"cartoon {'complete' if cartoon_of_the_day['title'] else 'PENDING (needs real selectors)'}")


if __name__ == "__main__":
    main()