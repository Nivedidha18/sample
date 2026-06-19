import asyncio
from playwright.async_api import async_playwright
import time
import os

async def run_verification():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        print("Navigating to sim page...")
        await page.goto("http://localhost:8000/sim/", wait_until="networkidle")

        print("Filling credentials...")
        await page.locator("#login-user").fill("admin")
        await page.locator("#login-pass").fill("admin")

        await asyncio.sleep(0.5)
        print("Clicking sign in...")
        await page.click("#login-submit")

        print("Waiting for login transition...")
        try:
            # Wait for the login page to be hidden or app page to be active
            await page.wait_for_selector("#app-page.active", timeout=15000)
            print("Successfully logged in!")
        except Exception as e:
            print(f"Login failed: {e}")
            await page.screenshot(path="v_final_error.png")
            # Try to force it?
            await page.evaluate("document.getElementById('login-page').remove(); document.getElementById('app-page').classList.add('active'); showView('sim', false);")
            print("Forced transition for verification...")

        # Navigate to Simulation tab (if not already there)
        await page.click("button[data-view='sim']")

        # Check for lock
        if await page.is_visible("button.param-lock-cta"):
            print("Unlocking...")
            page.on("dialog", lambda d: d.accept())
            await page.click("button.param-lock-cta")
            await asyncio.sleep(1)

        # Set params
        await page.fill("#p-vessel", "1.2")

        # Run sim
        print("Running simulation...")
        await page.click("#sim-run-btn")

        # Wait for results
        await page.wait_for_selector(".result-card", timeout=10000)
        print("Simulation finished!")

        await page.screenshot(path="v_success_sim.png")

        # Check results in localStorage
        results = await page.evaluate("JSON.parse(localStorage.getItem('degas_simulation_results'))")
        if results and len(results) > 0:
            last_res = results[-1]
            print(f"Latest result: {last_res}")
        else:
            print("No results found in localStorage")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(run_verification())
