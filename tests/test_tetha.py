"""Run with python -m unittest discover -s tests after installing Playwright and Chromium."""

import math
import shutil
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

HTML = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")


class TethaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        engine = sync_playwright().start()
        cls.addClassCleanup(engine.stop)
        cls.browser = engine.chromium.launch(executable_path=shutil.which("chromium"))
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page()
        self.addCleanup(self.page.close)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.set_content(HTML)

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def test_full_rotation(self):
        data = self.page.evaluate("""() => Array.from({length: 361}, (_, degree) => {
            const slider = document.querySelector('#angle');
            slider.value = degree;
            slider.dispatchEvent(new Event('input'));
            return ['rad', 'sine', 'cosine', 'tangent'].map(id =>
                document.getElementById(id).textContent.replace(' rad', '').replace(',', '.'));
        })""")
        for degree, (radian, sine, cosine, tangent) in enumerate(data):
            with self.subTest(degree=degree):
                a = math.radians(degree)
                for value, expected in [(radian, a), (sine, math.sin(a)), (cosine, math.cos(a))]:
                    self.assertAlmostEqual(float(value), expected, delta=0.000051)
                if degree in (90, 270):
                    self.assertEqual(tangent, "Tak terdefinisi")
                else:
                    self.assertAlmostEqual(float(tangent), math.tan(a), delta=0.000051)

    def test_controls_and_layout(self):
        page = self.page
        for width in [1200, 360, 320]:
            page.set_viewport_size({"width": width, "height": 800})
            page.get_by_role("button", name="30°", exact=True).click()
            self.assertEqual(page.locator("#sine").inner_text(), "0,5")
            page.locator("#angle").press("ArrowRight")
            self.assertEqual(page.locator("#degrees").inner_text(), "31°")
            plot = page.locator("figure svg")
            plot.scroll_into_view_if_needed()
            box = plot.bounding_box()
            x, y = box["x"] + box["width"]/2, box["y"] + box["height"]/2
            page.mouse.move(x + box["width"] * .35, y)
            page.mouse.down()
            page.mouse.move(x, y - box["height"] * .35, steps=5)
            page.mouse.up()
            self.assertEqual(page.locator("#degrees").inner_text(), "90°")
            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)
