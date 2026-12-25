"""Check planner and crop-price preferences against a running local server."""

import os

from playwright.sync_api import expect, sync_playwright

URL = os.environ.get("PLANNER_URL", "http://127.0.0.1:8000")


def exercise(page):
    """Switch preferences without losing inputs, then navigate and reload."""
    page.route("https://**/*", lambda route: route.abort())
    page.goto(URL)
    info = page.request.get(f"{URL}/api/version").json()
    version_label = page.locator("#appVersion")
    expected_version = f"v{info['version']}"
    if info["revision"] != "unknown":
        expected_version += f" · {info['revision']}"
    expect(version_label).to_be_visible()
    expect(version_label).to_have_text(expected_version)
    root = page.locator("html")
    language = page.locator("#languagePreference")
    theme = page.locator("#themePreference")

    expect(root).to_have_attribute("data-theme", "dark")
    language.select_option("ru")
    expect(page.locator("#planner h1")).to_have_text("Планировщик поля")
    page.locator("#water").fill("1200")
    theme.select_option("light")
    expect(root).to_have_attribute("data-theme", "light")
    language.select_option("uz")
    expect(page.locator("#water")).to_have_value("1200")
    expect(page.locator("#submit")).to_have_text("Dalani tahlil qilish")
    page.locator("#reset").click()
    page.locator("#submit").click()
    expect(page.locator("#analysis h1")).to_be_visible()
    expect(page.locator("#analysis h1")).to_have_text("Ekinlar uchun yaroqlilik")

    page.locator("#pricesNav").click()
    expect(version_label).to_be_visible()
    expect(version_label).to_have_text(expected_version)
    expect(root).to_have_attribute("lang", "uz")
    expect(root).to_have_attribute("data-theme", "light")
    expect(page.locator("h1")).to_have_text("Ekin narxlari")
    expect(page.locator("#status")).to_contain_text("Jadvaldagi qatorlar")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    theme.select_option("dark")
    page.reload()
    expect(root).to_have_attribute("data-theme", "dark")
    language.select_option("en")
    expect(page.locator("h1")).to_have_text("Crop prices")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        for width in (360, 768, 1280):
            page = browser.new_page(
                viewport={"width": width, "height": 900}, color_scheme="dark"
            )
            exercise(page)
            page.close()
        browser.close()
