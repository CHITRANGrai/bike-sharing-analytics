from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto("https://bike-sharing-analytics.vercel.app/", wait_until="networkidle")
    page.wait_for_selector("#kpis .value")
    print("title", page.title())
    print("before", page.locator("#kpis .value").first.inner_text())
    page.select_option("#weather", "light rain")
    page.wait_for_timeout(400)
    print("rain", page.locator("#kpis .value").first.inner_text())
    page.evaluate("() => { state.cross = {field:'hr', value:17}; render(); }")
    page.wait_for_timeout(300)
    print("hour17", page.locator("#kpis .value").first.inner_text(), page.locator("#chip").inner_text(), errors)
    browser.close()
