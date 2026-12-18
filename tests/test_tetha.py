"""Run with python -m unittest discover -s tests after installing Playwright and Chromium."""

import csv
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

    def enter_angle(self, degree):
        self.page.fill("#custom", str(degree))
        self.page.press("#custom", "Enter")

    def test_angle_and_comparison(self):
        page = self.page
        page.click("#compare")
        self.enter_angle(135)
        for value in [-1, 361, 1.5]:
            self.enter_angle(value)
            self.assertEqual(page.inner_text("#degrees"), "135°")
        self.assertEqual(page.inner_text("#pi"), "3π/4")
        self.assertEqual(page.inner_text("#quadrant"), "Kuadran II")
        self.assertEqual(page.inner_text("#reference"), "Sudut acuan 45°")
        self.assertEqual(page.inner_text("#cosine-exact"), "−√2/2 ≈")
        self.assertEqual(page.inner_text("#stored"), "45°")
        self.assertEqual(page.inner_text("#active"), "135°")
        page.click("#chart")
        self.assertLessEqual(abs(int(page.input_value("#custom")) - 180), 1)
        page.click("#reset")
        self.assertTrue(page.is_hidden("#comparison"))

    def test_flight_against_closed_form(self):
        for speed, g in [(10, 9.81), (1, 25), (30, 1), (20, 1.62)]:
            models = self.page.evaluate("""([v, g]) =>
                Array.from({length:361}, (_, i) => launch(i, v, g))""", [speed, g])
            for i, model in enumerate(models):
                with self.subTest(degree=i, speed=speed, gravity=g):
                    if not 0 < i < 180:
                        self.assertEqual(model["duration"], 0)
                        continue
                    a = math.radians(i)
                    self.assertAlmostEqual(model["dx"], speed**2 * math.sin(2*a) / g)
                    self.assertAlmostEqual(model["duration"], 2 * speed * math.sin(a) / g)
                    self.assertAlmostEqual(model["height"], (speed * math.sin(a))**2 / (2*g))

    def test_vertical_motion_and_ground(self):
        page = self.page
        for degree in [0, 180, 270, 360]:
            self.enter_angle(degree)
            self.assertTrue(page.is_visible("#warning"))
            self.assertTrue(page.is_hidden("#experiment"))
        self.enter_angle(90)
        self.assertEqual(page.inner_text("#range"), "0 m")
        self.assertEqual(page.inner_text("#vertical"), "vᵧ = 0 m/s")
        self.assertEqual(page.inner_text("#kinetic"), "Kinetik 0 J/kg")
        page.press("#phase", "End")
        self.assertEqual(page.inner_text("#locationY"), "y = 0 m")
        self.assertEqual(page.inner_text("#total"), "Total 50 J/kg")
        page.press("#speed", "Home")
        page.press("#gravity", "End")
        self.assertEqual(page.inner_text("#duration"), "0,08 s")

    def test_csv_symmetry_and_energy(self):
        page = self.page
        page.click("#pair")
        self.assertEqual(page.inner_text("#stored"), "30°")
        self.assertEqual(page.inner_text("#active"), "60°")
        self.assertTrue(page.get_attribute("#other", "d").startswith("M"))
        with page.expect_download() as event:
            page.click("#csv")
        with event.value.path().open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 202)
        for degree, group in [(60, rows[:101]), (30, rows[101:])]:
            self.assertEqual({int(row["angle_deg"]) for row in group}, {degree})
            self.assertEqual(float(group[0]["t_s"]), 0)
            self.assertEqual(float(group[-1]["y_m"]), 0)
            self.assertAlmostEqual(float(group[50]["vy_m_s"]), 0)
            for i, row in enumerate(group):
                t = float(row["t_s"])
                a = math.radians(degree)
                self.assertAlmostEqual(t, 2 * math.sin(a) * 10 / 9.81 * i / 100)
                self.assertAlmostEqual(float(row["x_m"]), 10 * math.cos(a) * t)
                self.assertAlmostEqual(float(row["y_m"]), 10 * math.sin(a) * t - 9.81*t*t/2)
                self.assertAlmostEqual(float(row["total_J_kg"]), 50, delta=1e-10)
        self.assertAlmostEqual(float(rows[100]["x_m"]), float(rows[-1]["x_m"]))
        self.assertGreater(float(rows[50]["y_m"]), float(rows[151]["y_m"]))

    def test_observation_and_export_availability(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 840})
        self.enter_angle(0)
        self.assertTrue(page.is_disabled("#csv"))
        self.assertTrue(page.is_hidden("#energyData"))
        page.click("#pair")
        self.assertTrue(page.is_enabled("#csv"))
        self.assertTrue(page.is_visible("#energyData"))
        plot = page.locator("#flight")
        plot.scroll_into_view_if_needed()
        # Pick a point one quarter of the way along the horizontal displacement.
        x, y = plot.evaluate("""svg => {
            const path = svg.querySelector('#parabola');
            const start = path.getPointAtLength(0);
            const end = path.getPointAtLength(path.getTotalLength());
            const point = new DOMPoint(start.x + (end.x-start.x)/4, 180)
                .matrixTransform(svg.getScreenCTM());
            return [point.x, point.y];
        }""")
        page.mouse.click(x, y)
        self.assertAlmostEqual(int(page.input_value("#phase")), 25, delta=1)
        self.assertEqual(page.inner_text("#total"), "Total 50 J/kg")
