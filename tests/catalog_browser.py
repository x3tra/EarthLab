"""Verify stale API handling and the restarted planner in Chrome."""

import os

from playwright.sync_api import expect, sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    for width in [320, 390, 768, 1440]:
        page = browser.new_page(viewport={"width": width, "height": 900})
        page.route("https://**/*", lambda r: r.abort())
        errors = []
        page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
        page.route(
            "**/crop-options",
            lambda r: r.fulfill(json=[{"crop": "Barley", "variety": "Dobrinya 3"}]),
        )
        page.goto(os.environ.get("PLANNER_URL", "http://localhost:8015"))
        page.click("#selection > summary")
        expect(page.locator("#count")).to_have_text("Crop catalogue unavailable")
        expect(page.get_by_role("alert")).to_contain_text("server needs restarting")
        page.click("#reset")
        expect(page.locator("#count")).to_have_text("Crop catalogue unavailable")
        assert not errors, errors
        page.unroute("**/crop-options")
        page.reload()
        expect(page.locator("#cropChoices input")).to_have_count(17)
        expect(page.locator("#count")).to_have_text("4 of 17 ready · 4 selected")
        assert page.evaluate("document.documentElement.scrollWidth") <= width
        page.close()
        print(width, "passed")
    browser.close()
