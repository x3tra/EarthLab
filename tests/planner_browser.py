"""Exercise planner interactions and map behavior at multiple viewport sizes.

Start the prototype at http://127.0.0.1:8015, then run
``uv run --with playwright python tests/planner_browser.py`` from the
repository root. Google Chrome is required. Street tiles are mocked and the
local pilot image is used so the interaction checks do not require map access.
"""

import os

from playwright.sync_api import expect, sync_playwright


def exercise_zoom(page):
    # Measure the scale of the local basemap, independent of tile latency.
    image = page.locator("#map .leaflet-image-layer").first
    width = image.bounding_box()["width"]

    def expect_scale(factor):
        page.wait_for_function(
            """target => !document.querySelector('.leaflet-zoom-anim') &&
              Math.abs(document.querySelector('#map .leaflet-image-layer')
                .getBoundingClientRect().width - target) < 5""",
            arg=width * factor,
        )

    page.locator("#map").hover()
    page.mouse.wheel(0, 90)
    expect_scale(0.5)
    page.locator("#zoomOut").click(click_count=3, delay=30)
    expect_scale(1 / 16)
    page.click("#center")
    expect_scale(1)
    page.locator("#map").hover()
    for _ in range(8):
        page.mouse.wheel(0, -22.5)
    expect_scale(4)
    page.click("#center")
    expect_scale(1)


def exercise_layers(page):
    boundary = page.locator("#map .leaflet-overlay-pane path").first
    before = boundary.bounding_box()
    page.click("#layer")
    page.click("#osm")
    expect(page.locator("#layerName")).to_have_text("OpenStreetMap")
    expect(page.locator(".leaflet-control-attribution a")).to_have_attribute(
        "href", "https://www.openstreetmap.org/copyright"
    )
    page.wait_for_selector(
        'img.leaflet-tile-loaded[src^="https://tile.openstreetmap.org/"]'
    )
    assert boundary.bounding_box() == before
    page.click("#layer")
    page.click("#satellite")
    expect(page.locator("#layerName")).to_have_text("Pilot image")
    expect(page.locator(".leaflet-control-attribution")).not_to_contain_text(
        "OpenStreetMap"
    )
    assert boundary.bounding_box() == before


def exercise(page, width):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route("https://server.arcgisonline.com/**", lambda route: route.abort())
    page.route(
        "https://tile.openstreetmap.org/**",
        lambda route: route.fulfill(
            content_type="image/svg+xml",
            body='<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"/>',
        ),
    )
    page.set_default_timeout(5000)
    example_requests = []
    page.on(
        "request",
        lambda request: (
            example_requests.append(request.url)
            if request.url.endswith("/demo")
            else None
        ),
    )
    page.goto(os.environ.get("PLANNER_URL", "http://127.0.0.1:8015"))
    loc = page.locator
    expect(loc("#name")).to_have_text("Draw your field")
    assert not example_requests
    page.click("#reset")
    expect(loc("#layerName")).to_have_text("Pilot image")
    expect(loc("#size")).to_have_text("14.82 ha")
    exercise_zoom(page)
    exercise_layers(page)
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    page.click("#submit")
    expect(loc("#outcome")).to_contain_text("barley alone")
    expect(loc(".margin").first).to_contain_text("74,119,331")
    page.get_by_text("Downside", exact=True).click()
    expect(loc("#outcome")).to_contain_text("No eligible")
    page.get_by_text("Upside", exact=True).click()
    expect(loc("#outcome")).to_contain_text("barley alone")
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    page.click("#back")
    page.check("#unknown")
    page.click("#submit")
    expect(loc("#crops")).to_contain_text("Measure root-zone")
    page.click("#back")
    page.click("#reset")
    page.fill("#budget", "0")
    page.click("#submit")
    expect(loc("#outcome")).to_contain_text("Neither")
    page.click("#back")
    page.click("#draw")
    for x, y in [(60, 90), (195, 90), (175, 165), (60, 165)]:
        page.locator("#map").click(position={"x": x, "y": y})
    page.click("#finish")
    expect(loc("#name")).to_have_text("Custom field")
    expect(loc("#stats")).not_to_contain_text("Cropland")
    expect(loc("#unknown")).to_be_checked()
    expect(loc("#collectionStatus")).to_have_text(
        "Soil and weather data saved on the server.", timeout=15000
    )
    page.fill("#budget", "35000000")
    page.fill("#water", "4200")
    page.click("#save")
    page.fill("#fieldName", "My field")
    page.get_by_role("button", name="Save field", exact=True).click()
    expect(loc("#content")).to_contain_text("My field")
    page.reload()
    expect(loc("#name")).to_have_text("Draw your field")
    page.click("#saved")
    page.get_by_text("My field", exact=False).click()
    expect(loc("#budget")).to_have_value("35,000,000")
    expect(loc("#name")).to_have_text("My field")
    page.click("#submit")
    expect(loc("#crops")).to_contain_text("Measure root-zone")
    assert not errors, errors
    print(width, "passed")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        for width, height in [(1440, 960), (768, 1024), (390, 844), (320, 680)]:
            page = browser.new_page(
                viewport={"width": width, "height": height}, has_touch=width < 900
            )
            exercise(page, width)
            page.close()
        browser.close()
