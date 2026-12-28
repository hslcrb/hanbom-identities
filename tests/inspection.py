"""Check the individual-letter proof in Chromium, including Pages' CSP."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import shutil

from playwright.sync_api import sync_playwright

public = Path(__file__).resolve().parents[1] / "public"
csp = next(s.split(": ", 1)[1] for s in (public / "_headers").read_text().splitlines()
           if s.strip().startswith("Content-Security-Policy:"))


class Assets(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Content-Security-Policy", csp)
        super().end_headers()


with ThreadingHTTPServer(("127.0.0.1", 0), partial(Assets, directory=public)) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(reduced_motion="reduce")
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("response", lambda res: errors.append(res.url) if res.status >= 400 else None)
    url = f"http://127.0.0.1:{server.server_port}/proof.html"
    assert page.goto(url, wait_until="networkidle").ok
    page.locator("#inspection").wait_for()
    assert page.locator("#previous").is_disabled()
    assert page.inner_text("#position") == "1"
    for width in (1440, 1024, 851, 850, 680, 601, 600, 390, 360, 320):
        page.set_viewport_size({"width": width, "height": 860})
        page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
        page.press("#size", "Home")
        small = page.locator(".character").first.bounding_box()["width"]
        page.press("#size", "End")
        left, right = [item.bounding_box() for item in page.locator(".character").all()]
        assert small < left["width"] == left["height"] == right["width"] == right["height"]
        assert left["y"] == right["y"] and left["x"] + left["width"] < right["x"]
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        assert page.evaluate("""[...document.querySelectorAll('.character text')].every(
          e => getComputedStyle(e).fontFamily === 'Hanbom' && Math.abs(e.getComputedTextLength() - 1000) < 1
        )""")
    assert page.locator(".character").first.evaluate("s => getComputedStyle(s).backgroundImage !== 'none'")
    page.uncheck("#guides")
    assert page.locator(".character").first.evaluate("s => getComputedStyle(s).backgroundImage === 'none'")
    for button in page.locator(".originals button").all():
        button.click()
        assert page.inner_text("#original") == button.inner_text()
        assert page.locator(".originals [aria-pressed=true]").count() == 1
    page.click("#next")
    assert page.inner_text("#letter") == "각"
    page.keyboard.press("ArrowLeft")
    assert page.inner_text("#letter") == "가"
    page.keyboard.press("ArrowRight")
    assert page.inner_text("#letter") == "각"
    for text, expected in [("2350", "힝"), ("봄", "봄"), ("가", "가"), ("123", "123")]:
        page.fill("#query", text)
        page.press("#query", "Enter")
        assert page.inner_text("#position" if text == "123" else "#letter") == expected
        assert page.is_disabled("#next") == (text == "2350")
    for invalid in ("", "0", "2351", "한봄", "A"):
        page.fill("#query", invalid)
        page.press("#query", "Enter")
        assert page.inner_text("#feedback") and page.inner_text("#position") == "123"
    page.goto(url + "#강/등")
    page.wait_for_function("document.querySelector('#letter').textContent === '강'")
    page.reload(wait_until="networkidle")
    assert page.inner_text("#letter") == "강" and page.inner_text("#original") == "등"
    assert page.inner_text("#code") == "U+AC15"
    assert not errors, errors
    print("Inspection passed: 10 viewport widths, paired scales, guides, navigation, input and shared URL.")
    browser.close()
    server.shutdown()
