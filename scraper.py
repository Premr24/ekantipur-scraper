import json
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright

TARGET_URL = "https://ekantipur.com"
ENTERTAINMENT_URL = "https://ekantipur.com/entertainment"
OUTPUT_PATH = "output.json"


def _clean_text(element) -> str | None:
    if element is None:
        return None
    raw = element.text_content()
    if raw is None:
        return None
    stripped = raw.strip()
    return stripped if stripped else None


def _absolutize_image_url(raw: str | None) -> str | None:
    if raw is None:
        return None
    raw = raw.strip()
    if not raw:
        return None
    if raw.startswith("https://"):
        return raw
    if raw.startswith("//"):
        return "https:" + raw
    return urljoin(TARGET_URL + "/", raw)


def _lazy_img_url(img_el) -> str | None:
    if img_el is None:
        return None
    raw = img_el.get_attribute("data-src")
    if raw is None or not str(raw).strip():
        raw = img_el.get_attribute("src")
    return _absolutize_image_url(raw)


def _find_cartoon_section(page):
    """Resolve the homepage cartoon block without absolute XPaths."""
    for sel in (
        "section.e-section:has(.cartoon-slider)",
        "section.e-section:has(a[href*='/cartoon'])",
        ".editorial-cartoon",
        ".cartoon-post",
    ):
        el = page.query_selector(sel)
        if el is not None:
            return el
    loc = page.get_by_text("व्यंग्यचित्र", exact=False)
    if loc.count() == 0:
        return None
    try:
        handle = loc.first.evaluate_handle(
            "el => el.closest('section') "
            "|| el.closest('.section-news') "
            "|| el.closest('[class*=\"cartoon\"]') "
            "|| el.parentElement"
        )
        return handle.as_element()
    except Exception as exc:
        print(f"Cartoon: header anchor resolution failed: {exc!r}")
        return None


def _cartoon_title_from_slide(slide, img_el) -> str | None:
    if slide is not None:
        for sel in (
            "figcaption",
            ".caption",
            ".slide-title",
            ".cartoon-title",
            ".figure-description h4",
            "h2",
            "h3",
            "h4",
        ):
            node = slide.query_selector(sel)
            t = _clean_text(node)
            if t is not None:
                return t
    if img_el is not None:
        alt = img_el.get_attribute("alt")
        if alt is not None:
            s = alt.strip()
            if s:
                return s
    return None


def _cartoon_author_from_section(section) -> str | None:
    if section is None:
        return None
    for sel in (
        ".author-name",
        ".cartoonist",
        ".author",
        "[class*='author']",
        "p.cartoon-author",
    ):
        node = section.query_selector(sel)
        author = _clean_text(node)
        if author is not None:
            return author
    try:
        blob = section.inner_text()
    except Exception:
        return None
    if blob and "अविन" in blob:
        for line in blob.splitlines():
            if "अविन" in line:
                s = line.strip()
                if s:
                    return s
    return None


def main() -> None:
    """Launch Playwright, scrape entertainment and homepage cartoon, write JSON."""
    output_data = {"entertainment news": [], "cartoon of the day": {}}
    playwright = None
    browser = None

    try:
        playwright = sync_playwright().start()
        browser = playwright.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(ENTERTAINMENT_URL)
        page.wait_for_selector("div.category-wrapper")

        cards = page.query_selector_all("div.category-wrapper > div.category")
        for card in cards[:5]:
            title_el = card.query_selector("div.category-description h2 a")
            title = _clean_text(title_el)

            image_url = None
            img_el = card.query_selector("div.category-image a img")
            if img_el is not None:
                raw_src = img_el.get_attribute("data-src")
                if raw_src is None or not str(raw_src).strip():
                    raw_src = img_el.get_attribute("src")
                image_url = _absolutize_image_url(raw_src)

            author_el = card.query_selector("div.author-name p")
            author = _clean_text(author_el) if author_el is not None else None

            output_data["entertainment news"].append(
                {
                    "title": title,
                    "image_url": image_url,
                    "category": "मनोरञ्जन",
                    "author": author,
                }
            )

        cartoon_payload = {"image_url": None, "title": None, "author": None}
        try:
            page.goto(TARGET_URL, wait_until="domcontentloaded", timeout=60000)
            try:
                page.wait_for_selector(
                    ".cartoon-slider, section.e-section:has(a[href*='/cartoon'])",
                    timeout=20000,
                )
            except Exception as wait_exc:
                print(f"Cartoon: waiting for cartoon widgets: {wait_exc!r}")

            cartoon_section = _find_cartoon_section(page)
            if cartoon_section is None:
                print("Cartoon: section container not found (व्यंग्यचित्र / carousel / editorial hooks).")
            else:
                slide = cartoon_section.query_selector(".swiper-slide-active.c-slide")
                if slide is None:
                    slide = cartoon_section.query_selector(".swiper-slide-active")
                if slide is None:
                    slide = cartoon_section.query_selector(".swiper-slide.c-slide")

                img_el = None
                if slide is not None:
                    img_el = slide.query_selector("figure img, a.loading-img img, img")
                if img_el is None and cartoon_section is not None:
                    img_el = cartoon_section.query_selector("figure img, .cartoon-slider img")

                cartoon_payload["image_url"] = _lazy_img_url(img_el)
                cartoon_payload["title"] = _cartoon_title_from_slide(slide, img_el)
                cartoon_payload["author"] = _cartoon_author_from_section(cartoon_section)

        except Exception as cartoon_exc:
            print(f"Cartoon: extraction error (continuing with partial or empty fields): {cartoon_exc!r}")

        output_data["cartoon of the day"] = cartoon_payload

        with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)

    except Exception as exc:
        print(f"Scraper failed: {exc!r}")
        raise

    finally:
        if browser is not None:
            try:
                browser.close()
            except Exception as close_exc:
                print(f"Warning: browser.close() raised: {close_exc!r}")
        if playwright is not None:
            try:
                playwright.stop()
            except Exception as stop_exc:
                print(f"Warning: playwright.stop() raised: {stop_exc!r}")


if __name__ == "__main__":
    main()
