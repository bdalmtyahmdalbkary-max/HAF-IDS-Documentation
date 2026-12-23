# -*- coding: utf-8 -*-
"""Render all HAF-IDS diagrams to PNG via Playwright Chromium."""
import os
from playwright.sync_api import sync_playwright
from figures_b import FIGURES
from figures_a import page

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "figs")
os.makedirs(OUT, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch()
    for name, title, body, width in FIGURES:
        pg = browser.new_page(viewport={"width": width, "height": 900}, device_scale_factor=2)
        pg.set_content(page(body, width), wait_until="load")
        pg.wait_for_timeout(350)
        el = pg.query_selector(".wrap")
        path = os.path.join(OUT, name + ".png")
        el.screenshot(path=path)
        box = el.bounding_box()
        print(name, "%.0fx%.0f css px" % (box["width"], box["height"]))
        pg.close()
    browser.close()
