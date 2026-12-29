"""Run with python test_dashboard.py after installing playwright and Chromium."""
import os, subprocess, sys, tempfile, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
    env=dict(os.environ,HOME=folder,USERPROFILE=folder,BB_TEST='1')
    server=subprocess.Popen([sys.executable,'blackbox.py'],env=env,stdout=subprocess.PIPE,text=True)
    try:
        url=server.stdout.readline().split()[-1]
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
        page=browser.new_page()
        errors=[]
        page.on('pageerror',lambda error: errors.append(str(error)))
        page.goto(url)
        assert page.request.post(url+'api').status==403
        expect(page.locator('#status')).to_contain_text('PAUSED')
        page.click('#record')
        expect(page.locator('#status')).to_contain_text('RECORDING')
        expect(page.locator('#changes .entry')).to_have_count(3,timeout=20000)
        page.click('#record')
        expect(page.locator('#status')).to_contain_text('PAUSED')
        page.click('#pin')
        expect(page.locator('#changes .entry')).to_have_count(0)
        page.click('#reset')
        page.reload()
        expect(page.locator('#changes .entry')).to_have_count(3)
        page.on('dialog',lambda dialog: dialog.accept())
        page.click('summary')
        page.click('#clear')
        expect(page.locator('#when')).to_have_text('No history')
        assert not errors,errors
        browser.close()
        print('PASS')
    finally:
        server.terminate()
        server.wait()
