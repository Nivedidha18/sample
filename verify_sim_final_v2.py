import asyncio
from playwright.async_api import async_playwright
import time
import os

async def run_verification():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        # Add a delay between actions to be safe
        context = await browser.new_context()
        page = await context.new_page()

        print("Navigating to sim page...")
        await page.goto("http://localhost:8000/sim/", wait_until="networkidle")

        # Take screenshot of login page
        await page.screenshot(path="v_login_page.png")

        print("Filling credentials...")
        await page.fill("#login-user", "admin")
        await page.fill("#login-pass", "admin")

        # Wait a bit
        await asyncio.sleep(1)
        await page.screenshot(path="v_before_click.png")

        print("Clicking sign in...")
        await page.click("#login-submit")

        # Wait for login transition
        print("Waiting for login transition...")
        try:
            # Wait for login page to be removed or app page to be active
            await page.wait_for_selector("#app-page.active", timeout=10000)
            print("Successfully logged in!")
        except Exception as e:
            print(f"Login transition failed or timed out: {e}")
            await page.screenshot(path="v_login_failed.png")
            # Check for error message
            error_visible = await page.is_visible("#login-error.show")
            if error_visible:
                error_text = await page.inner_text("#login-error")
                print(f"Login error displayed: {error_text}")

            # Try helen walker just in case
            print("Trying helen:walker...")
            await page.fill("#login-user", "helen")
            await page.fill("#login-pass", "walker")
            await page.click("#login-submit")
            try:
                await page.wait_for_selector("#app-page.active", timeout=5000)
                print("Successfully logged in as helen!")
            except:
                print("Failed as helen too.")
                await page.screenshot(path="v_helen_failed.png")
                await browser.close()
                return

        # Navigate to simulation tab
        print("Navigating to Simulation tab...")
        await page.click("button[data-view='sim']")
        await asyncio.sleep(1)
        await page.screenshot(path="v_sim_tab.png")

        # Check if locked
        is_locked = await page.is_visible("button.param-lock-cta")
        print(f"Is simulation locked: {is_locked}")

        if is_locked:
            print("Unlocking simulation...")
            # Handle confirmation dialog
            page.on("dialog", lambda dialog: dialog.accept())
            await page.click("button.param-lock-cta")
            await asyncio.sleep(1)
            await page.screenshot(path="v_after_unlock.png")

        # Set some parameters
        print("Setting parameters...")
        await page.fill("#p-vessel", "1.5")
        await page.fill("#p-vol", "120")

        # Run simulation
        print("Running simulation...")
        start_time = time.time()
        await page.click("#sim-run-btn")

        # Wait for results
        print("Waiting for results...")
        await page.wait_for_selector(".result-card", timeout=10000)
        end_time = time.time()

        print(f"Simulation completed in {end_time - start_time:.2f}s")
        await page.screenshot(path="v_results.png")

        # Extract calculation time from UI if possible
        try:
            calc_time_text = await page.inner_text(".result-val") # Might need more specific selector
            print(f"UI Result value: {calc_time_text}")
        except:
            pass

        await browser.close()

if __name__ == "__main__":
    asyncio.run(run_verification())
