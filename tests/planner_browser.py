"""Exercise planner interactions and map behavior at multiple viewport sizes.

Start the prototype at http://127.0.0.1:8000, then run
``uv run --with playwright python tests/planner_browser.py`` from the
repository root. Set PLANNER_DOWNLOADS_ONLY=1 to focus on field downloads.
Google Chrome is required. Map tiles are mocked so the interaction checks do not require map access.
"""

import json
import os
from io import BytesIO

from PIL import Image
from playwright.sync_api import expect, sync_playwright


def expect_scenario_layout(panel):
    """Keep the slider controls inside the panel and clear of each other."""
    slider = panel.get_by_role("slider")
    expect(slider).to_be_visible()
    assert panel.evaluate(
        """panel => ['.what-if-help', '.what-if-status'].every(selector =>
            getComputedStyle(panel.querySelector(selector)).color ===
            getComputedStyle(panel.querySelector('.what-if-range')).color)"""
    )
    bounds = panel.bounding_box()
    assert slider.bounding_box()["width"] >= 160
    controls = [
        control.bounding_box()
        for control in panel.locator(".what-if-options > :visible").all()
    ]
    for i, box in enumerate(controls):
        assert box["x"] >= bounds["x"] + 10
        assert box["x"] + box["width"] <= bounds["x"] + bounds["width"] - 10
        for other in controls[:i]:
            assert (
                box["x"] >= other["x"] + other["width"]
                or other["x"] >= box["x"] + box["width"]
                or box["y"] >= other["y"] + other["height"]
                or other["y"] >= box["y"] + box["height"]
            )


def exercise_zoom(page):
    initial = page.evaluate("map.getZoom()")

    def expect_scale(factor):
        import math

        page.wait_for_function(
            "target => !document.querySelector('.leaflet-zoom-anim') && Math.abs(map.getZoom()-target)<0.01",
            arg=min(page.evaluate("map.getMaxZoom()"), initial + math.log2(factor)),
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
    expect(page.locator("#layerName")).to_have_text("Satellite")
    expect(page.locator(".leaflet-control-attribution")).not_to_contain_text(
        "OpenStreetMap"
    )
    assert boundary.bounding_box() == before


def exercise_all_season_downloads(page, width, collection_requests, download_items):
    loc = page.locator
    page.click("#draw")
    for x, y in [(60, 90), (195, 90), (175, 165), (60, 165)]:
        page.locator("#map").click(position={"x": x, "y": y})
    page.click("#finish")
    page.get_by_role("button", name="Use this name", exact=True).click()
    expect(loc("#regionName")).to_be_visible()
    page.fill("#regionName", "  South field  ")
    page.get_by_role("button", name="Use this name", exact=True).click()
    expect(loc("#name")).to_have_text("South field")
    assert not collection_requests
    page.select_option("#season", "2025")
    assert not collection_requests
    page.click("#collect")
    expect(loc("#stats")).not_to_contain_text("Cropland")
    expect(loc("#salinitySource")).to_have_value("gis")
    expect(loc("#collectionStatus")).to_contain_text("Collecting field data")
    expect(loc("#collect")).to_be_disabled()
    page.select_option("#season", "2026")
    expect(loc("#collect")).to_be_disabled()
    assert len(collection_requests) == 1
    assert collection_requests[0]["name"] == "South field"
    assert "season" not in collection_requests[0]
    assert [item["season"][:4] for item in download_items] == loc("#season option").evaluate_all(
        "(options) => options.map(option => option.value)"
    )
    for item in download_items[:-1]:
        item["state"] = "collected"
    latest = download_items[-1]
    latest.update(state="partial", archive_ready_on="2027-10-05")
    expect(loc("#collectionStatus")).to_contain_text("weather archive is still filling")
    page.click("#downloads")
    panel = page.locator("dialog")
    expect(panel).to_have_class("downloads-dialog")
    assert abs(panel.bounding_box()["width"] - min(540, width * 0.94)) <= 1
    field_item = page.locator(".download-item")
    expect(field_item).to_have_count(1)
    expect(field_item.locator(".download-season")).to_have_count(3)
    expect(field_item.locator(".download-season").filter(has_text="2026-10-01")).to_contain_text("2027-10-05")
    field_item.get_by_role("button", name="Retry / continue").click()
    page.keyboard.press("Escape")
    latest.pop("archive_ready_on")
    latest["state"] = "collected"
    expect(loc("#collect")).to_have_text("All seasons downloaded")
    expect(loc("#collect")).to_be_disabled()
    expect(loc("#stats")).to_contain_text("26 °C")
    page.select_option("#season", "2025")
    expect(loc("#stats")).to_contain_text("25 °C")
    expect(loc("#gisSalinity")).to_contain_text("3.1 dS/m")
    expect(loc("#collect")).to_be_disabled()
    page.click("#downloads")
    expect(page.locator("#content")).to_contain_text("South field")
    downloaded_season = page.locator(".download-season").filter(has_text="2025-10-01")
    downloaded_season.get_by_text("View downloaded data").click()
    salinity_file = downloaded_season.get_by_role("link", name="salinity.json", exact=False)
    expect(salinity_file).to_have_attribute("href", "/downloads/browser-2025/file?name=salinity.json")
    page.keyboard.press("Escape")
    page.fill("#water", "4200")
    page.click("#selection > summary")
    page.locator('#cropChoices input[value="Wheat"]').uncheck()
    page.click("#save")
    page.fill("#fieldName", "My field")
    page.get_by_role("button", name="Save field", exact=True).click()
    expect(loc("#content")).to_contain_text("My field")
    page.reload()
    expect(loc("#name")).to_have_text("Draw your field")
    page.click("#saved")
    page.get_by_text("My field", exact=False).click()
    expect(loc("#water")).to_have_value("4,200")
    expect(loc("#name")).to_have_text("My field")
    expect(loc("#collect")).to_have_text("All seasons downloaded")
    expect(loc("#collect")).to_be_disabled()
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    page.click("#downloads")
    collection = page.locator(".download-item").filter(has_text="2026-10-01")
    collection.get_by_role("button", name="Delete", exact=True).click()
    expect(collection).to_have_count(0)
    expect(page.locator(".download-item")).to_have_count(0)
    page.keyboard.press("Escape")
    expect(loc("#collect")).to_be_enabled()


def exercise(page, width):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route(
        "https://server.arcgisonline.com/**",
        lambda route: route.fulfill(
            content_type="image/svg+xml",
            body='<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"/>',
        ),
    )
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
    collection_requests = []
    download_items = [{"name": "North field", "field_id": "browser-test", "state": "running",
                       "season": "2024-10-01", "issues": {},
                       "files": [{"name": "soil.json", "bytes": 50}]}]

    def downloads_route(route):
        if route.request.method == 'POST':
            collection_requests.append(route.request.post_data_json)
            download_items[:] = [
                {"name": route.request.post_data_json["name"], "field_id": f"browser-{year}",
                 "field_group": "browser-field",
                 "state": "running", "season": f"{year}-10-01", "issues": {},
                 "files": [{"name": "salinity.json", "bytes": 210}]}
                for year in ("2024", "2025", "2026")
            ]
            route.fulfill(json=season_status())
        else:
            route.fulfill(json=download_items)

    def control_route(route):
        group, action = route.request.url.rsplit("/", 2)[-2:]
        states = {}
        for item in download_items[:]:
            if item.get("field_group", item["field_id"]) != group:
                continue
            if action == "delete":
                download_items.remove(item)
                state = "deleted"
            elif item["state"] == "collected":
                continue
            else:
                state = "pausing" if action == "pause" else "running"
                item["state"] = state
            states[item["field_id"]] = state
        route.fulfill(json={"states": states})

    def season_status(points=None):
        jobs = {}
        if collection_requests and (
            points is None or points == collection_requests[-1]["points"]
        ):
            jobs = {item["season"][:4]: item for item in download_items}
        return {
            year: {"field_id": f"browser-{year}",
                   "state": jobs.get(year, {}).get("state", "missing"),
                   "archive_ready_on": jobs.get(year, {}).get("archive_ready_on")}
            for year in ("2024", "2025", "2026")
        }

    page.route("**/downloads/status", lambda route: route.fulfill(
        json=season_status(route.request.post_data_json["points"])
    ))
    page.route("**/downloads", downloads_route)
    page.route("**/downloads/field/browser-*/*", control_route)
    page.route("**/downloads/browser-*/snapshot", lambda route: route.fulfill(
        json={
            "temp": int(route.request.url.split("/")[-2][-4:]) - 2000,
            "salinity_gis": {"ece_ds_m": 3.1, "year": 2024, "depth_cm": [0, 30], "resolution_m": 1000},
        }
    ))
    page.route(
        "**/downloads/browser-test/file?*",
        lambda route: route.fulfill(json={"layers": []}),
    )
    page.route(
        "**/field-map/browser-test",
        lambda route: route.fulfill(
            json={
                "key": "browser-test",
                "points": [
                    [60.502, 41.558],
                    [60.502, 41.562],
                    [60.498, 41.562],
                    [60.498, 41.558],
                ],
                "area_ha": 14.82,
                "season": "2024",
                "months": ["2025-05"],
                "cached_months": [],
                "downloadable_months": ["2025-05"],
                "crops": [],
                "indices": ["NDVI", "EVI", "NDMI"],
            }
        ),
    )
    page.goto(os.environ.get("PLANNER_URL", "http://127.0.0.1:8000"))
    loc = page.locator
    expect(loc("#name")).to_have_text("Draw your field")
    assert not example_requests
    page.click("#downloads")
    expect(page.locator("#content")).to_contain_text("North field")
    page.get_by_role("button", name="View field map").click()
    expect(loc("#name")).to_have_text("North field")
    expect(loc("#fieldMapDownload")).to_be_visible()
    page.click("#downloads")
    page.get_by_text("View downloaded data", exact=True).click()
    page.get_by_role("button", name="View", exact=True).click()
    expect(page.locator("#content pre")).to_contain_text('"layers"')
    page.get_by_role("button", name="Pause", exact=True).click()
    expect(page.locator("#content")).to_contain_text("pausing")
    page.get_by_role("button", name="Continue", exact=True).click()
    expect(page.locator("#content")).to_contain_text("running")
    page.get_by_role("button", name="Delete", exact=True).click()
    expect(page.locator("#content")).to_contain_text("No downloads yet")
    page.keyboard.press("Escape")
    page.click("#reset")
    expect(loc("#name")).to_have_text("Urgench pilot field")
    expect(loc("#layerName")).to_have_text("Satellite")
    expect(loc("#size")).to_have_text("14.82 ha")
    if os.environ.get("PLANNER_DOWNLOADS_ONLY") == "1":
        exercise_all_season_downloads(page, width, collection_requests, download_items)
        assert not errors, errors
        print(width, "download checks passed")
        return
    exercise_zoom(page)
    exercise_layers(page)
    page.click("#openFieldMap")
    page.select_option("#fieldMapLayer", "Wheat")
    expect(loc("#fieldMapStatus")).to_contain_text("pH fit only")
    expect(loc("#fieldMapLegend")).to_be_visible()
    expect(loc("#map img.leaflet-image-layer")).to_have_count(1)
    expect(loc("#fieldMapStatus")).to_contain_text("Hover or tap")
    map_element = loc("#map")
    center = page.evaluate("map.latLngToContainerPoint([41.560, 60.500])")
    map_element.hover(position=center)
    expect(loc(".leaflet-tooltip")).to_have_text("Wheat · 53.3/100")
    loc("#fieldMapLayer").hover()
    expect(loc(".leaflet-tooltip")).to_have_count(0)
    if width < 900:
        map_element.tap(position=center)
    else:
        map_element.click(position=center)
    expect(loc(".leaflet-tooltip")).to_have_text("Wheat · 53.3/100")
    zoom = page.evaluate("map.getZoom()")
    for level in (zoom - 1, zoom):
        page.evaluate("level => map.setZoom(level, {animate: false})", level)
        point = page.evaluate("map.latLngToContainerPoint([41.560, 60.500])")
        with Image.open(BytesIO(map_element.screenshot(scale="css"))) as screenshot:
            assert screenshot.convert("RGB").getpixel(
                (round(point["x"]), round(point["y"]))
            ) == (245, 204, 104)
    page.select_option("#fieldMapLayer", "Barley")
    expect(loc("#map img.leaflet-image-layer")).to_have_attribute(
        "alt", "Barley field zones"
    )
    page.select_option("#fieldMapLayer", "Barley · combined")
    expect(loc("#fieldMapStatus")).to_contain_text("Rain-only scenario")
    expect(loc("#fieldMapStatus")).to_contain_text("Water fit 14.5/100")
    loc("#rainOnlyRank").uncheck()
    expect(loc("#fieldMapStatus")).to_contain_text("Irrigation unknown")
    loc("#rainOnlyRank").check()
    expect(loc("#salinitySource")).to_be_enabled()
    expect(loc("#salinitySource")).to_have_value("gis")
    expect(loc("#salt")).to_be_hidden()
    expect(loc("#gisSalinity")).to_contain_text("GIS estimate")
    expect(loc("#fieldMapStatus")).to_contain_text("GIS estimate")
    loc("#salinitySource").select_option("saturated_paste_extract")
    expect(loc("#salt")).to_be_visible()
    expect(loc("#fieldMapStatus")).to_contain_text("Correct the soil salinity")
    loc("#salt").fill("20")
    loc("#salt").press("Tab")
    expect(loc("#fieldMapStatus")).to_contain_text("Soil salinity fit 40/100")
    loc("#salinitySource").select_option("gis")
    expect(loc("#salt")).to_be_hidden()
    expect(loc("#fieldMapStatus")).to_contain_text("Soil salinity fit 100/100")
    expect(loc("#fieldMapStatus")).to_contain_text("GIS estimate")
    page.fill("#water", "0")
    page.locator("#water").press("Tab")
    expect(loc("#fieldMapStatus")).to_contain_text("Water fit 14.5/100")
    map_scenario = loc("#mapWhatIf")
    map_scenario.get_by_text("What if?", exact=True).click()
    expect_scenario_layout(map_scenario)
    map_scenario.locator("select").select_option("irrigation")
    slider = map_scenario.get_by_role("slider", name="Seasonal irrigation")
    slider.fill("3999")
    slider.press("ArrowRight")
    expect(slider).to_have_value("4000")
    entry = map_scenario.get_by_role("textbox", name="Seasonal irrigation value (m³/ha)")
    expect(entry).to_have_value("4000")
    expect(loc("#fieldMapStatus")).to_contain_text("Water fit 100/100")
    entry.fill("4001")
    expect(slider).to_have_value("4001")
    expect(loc("#fieldMapStatus")).to_contain_text("4,001 m³/ha irrigation")
    expect(loc("#fieldMapStatus")).to_contain_text("Change across the field")
    expect(loc("#fieldMapNeutral")).to_be_visible()
    changed = loc("#map img.leaflet-image-layer").get_attribute("src")
    loc("#fieldMapView").select_option("values")
    expect(loc("#fieldMapNeutral")).to_be_hidden()
    assert loc("#map img.leaflet-image-layer").get_attribute("src") != changed
    expect_scenario_layout(map_scenario)
    map_element.hover(position=center)
    expect(loc(".leaflet-tooltip")).to_contain_text("14.5 → 60.0")
    map_scenario.get_by_role("button", name="Reset scenario").click()
    expect(loc("#fieldMapStatus")).to_contain_text("Water fit 14.5/100")
    page.fill("#water", "")
    loc("#water").press("Tab")
    expect(loc("#fieldMapStatus")).to_contain_text("Rain-only scenario")
    loc("#rainOnlyRank").uncheck()
    expect(loc("#fieldMapStatus")).to_contain_text("Irrigation unknown")
    loc("#rainOnlyRank").check()
    map_scenario.get_by_role("slider", name="pH change").fill("-0.3")
    map_scenario.get_by_role("button", name="Add factor").click()
    map_scenario.get_by_role("slider", name="Temperature change (°C)").fill("2")
    expect(loc("#fieldMapStatus")).to_contain_text("Soil pH -0.30 · Temperature +2.0 °C")
    expect(loc("#fieldMapStatus")).to_contain_text("Temperature fit 66/100")
    map_scenario.get_by_role("button", name="Remove factor").last.click()
    expect(loc("#fieldMapStatus")).to_contain_text("Temperature fit 63.5/100")
    page.select_option("#fieldMapLayer", "EVI")
    expect(loc("#fieldMapMonth")).to_be_visible()
    if loc("#fieldMapMonth option").filter(has_text="saved").count():
        expect(loc("#fieldMapStatus")).to_contain_text("Hover or tap")
        expect(map_scenario.locator("select")).to_be_hidden()
        index_slider = map_scenario.get_by_role("slider", name="EVI change")
        index_slider.fill("0.12")
        expect(loc("#fieldMapStatus")).to_contain_text("What if · EVI +0.120")
        loc("#fieldMapView").select_option("change")
        expect(loc("#fieldMapNeutral")).to_be_visible()
        increase = loc("#map img.leaflet-image-layer").get_attribute("src")
        entry = map_scenario.get_by_role("textbox", name="EVI change value")
        entry.fill("-0,08")
        expect(index_slider).to_have_value("-0.08")
        expect(loc("#fieldMapStatus")).to_contain_text("What if · EVI -0.080")
        assert loc("#map img.leaflet-image-layer").get_attribute("src") != increase
        expect_scenario_layout(map_scenario)
        map_element.hover(position=center)
        expect(loc(".leaflet-tooltip")).to_contain_text("EVI ·")
    else:
        expect(loc("#fieldMapDownload")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    page.select_option("#season", "2025")
    expect(loc("#fieldMap")).to_be_hidden()
    expect(loc("#map img.leaflet-image-layer")).to_have_count(0)
    page.click("#reset")
    expect(loc("#season")).to_have_value("2024")
    page.evaluate("map.setZoom(30, {animate: false})")
    assert page.evaluate("map.getZoom()") == 17
    page.locator("#zoomIn").click(click_count=3, delay=30)
    page.wait_for_timeout(250)
    assert page.evaluate("map.getZoom()") == 17
    assert page.evaluate("tiles.options.maxNativeZoom") == 17
    assert all(
        int(tile.get_attribute("src").split("/tile/")[1].split("/")[0]) <= 17
        for tile in page.locator('img.leaflet-tile[src*="arcgisonline"]').all()
    )
    page.click("#layer")
    page.click("#osm")
    page.evaluate("map.setZoom(19, {animate: false})")
    assert page.evaluate("map.getZoom()") == 19
    page.click("#layer")
    page.click("#satellite")
    page.wait_for_function("() => map.getZoom() === 17")
    page.click("#center")
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    map_height = loc("#map").evaluate("(element) => element.clientHeight")
    page.click("#selection > summary")
    assert loc("#map").evaluate("(element) => element.clientHeight") == map_height
    crop_scroll = page.get_by_role("region", name="Crop choices")
    assert crop_scroll.evaluate("(element) => element.scrollHeight > element.clientHeight")
    crop_scroll.focus()
    page.keyboard.press("End")
    page.wait_for_function("document.querySelector('.crop-scroll').scrollTop > 0")
    page.wait_for_function("""() => {
        const container = map.getContainer()
        const size = map.getSize()
        return size.x === container.clientWidth && size.y === container.clientHeight
    }""")
    choices = loc("#cropChoices input")
    expect(choices).to_have_count(17)
    for choice in choices.all():
        choice.set_checked(choice.input_value() in {"Barley", "Wheat", "Potato", "Onion"})
    expect(loc("#cropChoices input:checked")).to_have_count(4)
    page.click("#selection > summary")
    page.click("#submit")
    expect(loc("#basis")).to_contain_text("Rain-only scenario")
    expect(loc("#salinitySummary")).to_contain_text("GIS estimate")
    expect(loc(".match h2")).to_have_text(["Barley", "Wheat", "Potato", "Onion"])
    page.click("#revise")
    loc("#rainOnlyRank").uncheck()
    page.click("#submit")
    expect(loc("#best")).to_contain_text("Barley")
    expect(loc("#basis")).to_contain_text("irrigation unknown")
    expect(loc(".match")).to_have_count(4)
    analysis_scenario = loc("#analysisWhatIf")
    analysis_scenario.get_by_text("What if?", exact=True).click()
    expect_scenario_layout(analysis_scenario)
    ph_slider = analysis_scenario.get_by_role("slider", name="pH change")
    expect(ph_slider).to_have_attribute("min", "-1")
    expect(ph_slider).to_have_attribute("max", "1")
    expect(ph_slider).to_have_attribute("step", "0.01")
    ph_slider.fill("-0.3")
    entry = analysis_scenario.get_by_role("textbox", name="pH change value")
    expect(entry).to_have_value("-0.30")
    expect(analysis_scenario.locator(".what-if-status")).to_contain_text("Soil pH -0.30")
    barley = loc(".match").filter(has=page.get_by_role("heading", name="Barley", exact=True))
    expect(barley.locator(".crop-score strong")).to_have_text("60 → 63.5 / 100")
    analysis_scenario.get_by_role("button", name="Add factor").click()
    analysis_scenario.get_by_role("slider", name="Temperature change (°C)").fill("2")
    expect(barley.locator(".crop-score strong")).to_have_text("60 → 66 / 100")
    expect(analysis_scenario.locator("select").last.locator("option[value=ph]")).to_have_count(0)
    expect(analysis_scenario.locator("select").first.locator("option[value=salinity]")).to_have_count(1)
    expect(analysis_scenario.locator("select").first.locator("option[value=texture]")).to_have_count(1)
    expect(analysis_scenario.locator("select").first.locator("option[value=radiation]")).to_have_count(1)
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    analysis_scenario.get_by_role("button", name="Remove factor").last.click()
    expect(barley.locator(".crop-score strong")).to_have_text("60 → 63.5 / 100")
    ph_slider.fill("-1")
    expect(entry).to_have_value("-1.00")
    expect(barley.locator(".crop-score strong")).to_have_text("60 → 63.5 / 100")
    expect(barley.locator(".crop-score-delta")).to_have_text("+3.5 points")
    expect(barley.locator(".factors b").first).to_have_text("60 → 100")
    expect(barley.get_by_role("meter", name="Soil pH")).to_have_attribute("value", "100")
    expect(barley.locator(".crop-condition")).to_contain_text("Limiting factor: Temperature")
    # The comparison heading retains the same label while ranking scenario scores.
    expect(loc("#best")).to_have_text("Highest model fit: Onion")
    entry.fill("4.07")
    expect(ph_slider).to_have_attribute("max", "5")
    expect(ph_slider).to_have_value("4.07")
    expect(barley.locator(".crop-score strong")).to_have_text("60 → 0 / 100")
    expect(barley.locator(".crop-condition")).to_contain_text("Outside screening range")
    analysis_scenario.get_by_role("button", name="Reset scenario").click()
    expect(ph_slider).to_have_attribute("max", "1")
    analysis_scenario.locator("select").select_option("NDVI")
    entry = analysis_scenario.get_by_role("textbox", name="NDVI change value")
    entry.fill("2.5")
    expect(entry).to_have_attribute("aria-invalid", "true")
    expect(analysis_scenario.get_by_role("slider")).to_have_value("0")
    entry.fill("0,2")
    expect(entry).to_have_attribute("aria-invalid", "false")
    expect(analysis_scenario.get_by_role("slider")).to_have_value("0.2")
    expect(loc(".scenario-result").first).to_contain_text("NDVI")
    expect(barley.locator(".crop-score-current")).to_have_text("60 / 100")
    expect(barley.locator(".crop-score-original")).to_be_hidden()
    with page.expect_download() as scenario_download:
        page.click("#exportAnalysis")
    report = json.loads(scenario_download.value.path().read_text())
    assert report["scenario"]["input"] == {"factor": "NDVI", "value": 0.2}
    analysis_scenario.get_by_role("button", name="Reset scenario").click()
    expect(loc(".scenario-result").first).to_be_hidden()
    expect(analysis_scenario.get_by_role("slider")).to_have_value("0")
    loc(".match summary").first.click()
    expect(loc(".match").first).to_contain_text("66.4 mm")
    expect(barley.locator(".crop-sources")).to_contain_text(
        "clay loam (22.4% sand, 48.1% silt, 29.5% clay)"
    )
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    with page.expect_download() as download:
        page.click("#exportAnalysis")
    assert download.value.suggested_filename == "earthlab-suitability.json"
    page.click("#revise")
    loc("#salinitySource").select_option("saturated_paste_extract")
    loc("#salt").fill("20")
    page.click("#submit")
    expect(barley.locator(".crop-score-current")).to_have_text("40 / 100")
    expect(barley.locator(".crop-condition")).to_contain_text("Limiting factor: Soil salinity")
    expect(loc("#salinitySummary")).to_be_hidden()
    page.click("#revise")
    page.fill("#water", "4500")
    page.click(".extra summary")
    page.fill("#budget", "150000000")
    page.fill("#salt","3.5")
    page.click("#sampleDemo")
    expect(loc("#outcome")).to_contain_text("barley alone")
    expect(loc(".margin").first).to_contain_text("113,921,412")
    page.get_by_text("Downside", exact=True).click()
    expect(loc("#variation")).to_contain_text("Yield −25%")
    expect(loc("#outcome")).to_contain_text("barley alone")
    page.get_by_text("Upside", exact=True).click()
    expect(loc("#outcome")).to_contain_text("barley alone")
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    page.click("#back")
    loc("#salinitySource").select_option("gis")
    page.click("#sampleDemo")
    expect(loc("#crops")).to_contain_text("Measure root-zone")
    page.click("#back")
    page.click("#reset")
    expect(loc("#water")).to_have_value("")
    page.fill("#water","4500")
    page.fill("#budget", "0")
    page.click("#sampleDemo")
    expect(loc("#outcome")).to_contain_text("No selected crop")
    page.click("#back")
    exercise_all_season_downloads(page, width, collection_requests, download_items)
    page.click("#submit")
    expect(loc("#best")).to_have_text("Insufficient data for this comparison")
    expect(loc("#ranking")).not_to_contain_text("Wheat")
    expect(page.get_by_role("heading", name="Cotton", exact=True)).to_be_visible()
    expect(loc(".match")).to_have_count(16)
    assert not errors, errors
    print(width, "passed")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        for width, height, scheme in [
            (1440, 960, "light"),
            (1440, 960, "dark"),
            (768, 1024, "light"),
            (390, 844, "dark"),
            (320, 680, "light"),
        ]:
            page = browser.new_page(
                viewport={"width": width, "height": height},
                has_touch=width < 900,
                color_scheme=scheme,
            )
            exercise(page, width)
            page.close()
        browser.close()
