"""Run with python test_dashboard.py after installing playwright and Chromium."""

import os
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
        env = dict(os.environ, HOME=folder, USERPROFILE=folder, BB_TEST="1")
        server = subprocess.Popen(
            [sys.executable, "blackbox.py"], env=env, stdout=subprocess.PIPE, text=True
        )
        try:
            url = server.stdout.readline().split()[-1]
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(url)
            assert page.request.post(url + "api").status == 403
            expect(page.locator("#status")).to_contain_text("PAUSED")
            from urllib.parse import urlsplit

            origin = "http://" + urlsplit(url).netloc
            headers = {"Origin": origin, "X-Action": "read"}
            for bad in ("abc", "-1", str(2**64)):
                assert (
                    page.request.post(
                        url + "api", headers={**headers, "X-Since": bad}
                    ).status
                    == 400
                )
            assert (
                page.request.post(
                    url + "api", headers={**headers, "X-Action": "invalid"}
                ).status
                == 400
            )
            assert page.request.get(origin + "/").status == 404
            assert (
                page.request.post(
                    url + "api",
                    headers={**headers, "Origin": "https://example.invalid"},
                ).status
                == 403
            )
            page.click("#record")
            expect(page.locator("#status")).to_contain_text("RECORDING")
            expect(page.locator("#changes .entry")).to_have_count(3, timeout=20000)
            page.click("#record")
            expect(page.locator("#status")).to_contain_text("PAUSED")
            for question, kind in [
                ("laptop slow kyun hai", "SLOW"),
                ("RAM kitni", "RAM"),
                ("network speed", "NET"),
                ("crash", "CRASH"),
                ("startup", "STARTUP"),
                ("update", "SOFTWARE"),
                ("hello", "UNKNOWN"),
            ]:
                page.fill("#question", question)
                page.press("#question", "Enter")
                expect(page.locator("#answer")).to_contain_text("LOCAL • " + kind)
            page.evaluate("window.print=()=>{}")
            page.click("#pdf")
            assert "INCIDENT REPORT" in page.locator("#report").text_content()
            assert page.pdf().startswith(b"%PDF")
            page.click("#play")
            expect(page.locator("#play")).to_contain_text("Replay")
            page.click("#pin")
            expect(page.locator("#changes .entry")).to_have_count(0)
            page.click("#reset")
            page.reload()
            expect(page.locator("#changes .entry")).to_have_count(3)
            page.set_viewport_size({"width": 375, "height": 810})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.set_viewport_size({"width": 1280, "height": 900})
            page.on("dialog", lambda dialog: dialog.accept())
            page.click("details:has(#clear) summary")
            page.click("#clear")
            expect(page.locator("#when")).to_have_text("No history")
            assert not errors, errors
            browser.close()
            print("PASS")
        finally:
            server.terminate()
            server.wait()
