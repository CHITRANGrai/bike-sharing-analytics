from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1400, "height": 900})
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto("http://127.0.0.1:8772/index.html", wait_until="networkidle")
    page.wait_for_selector("#kpis .value")
    before = page.locator("#kpis .value").first.inner_text()
    page.screenshot(path=str(OUT / "executive.png"), full_page=True)
    page.select_option("#weather", "light rain")
    page.wait_for_timeout(300)
    print("before", before, "rain", page.locator("#kpis .value").first.inner_text(), errors)
    page.goto("http://127.0.0.1:8772/drill.html", wait_until="networkidle")
    page.wait_for_selector("#riderChart")
    page.screenshot(path=str(OUT / "drill.png"), full_page=True)
    page.goto("http://127.0.0.1:8772/details.html", wait_until="networkidle")
    page.wait_for_selector("#rows tr")
    page.screenshot(path=str(OUT / "details.png"), full_page=False)
    browser.close()
