"""Require this one browser acceptance test and the official matching Chromium."""
import os
from pathlib import Path
import unittest

from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as playwright:
        browser = Path(playwright.chromium.executable_path)
    if not browser.is_file():
        raise SystemExit('Pinned Chromium executable is missing')
    os.environ['CHROME_BIN'] = str(browser)
    name = 'test_benchmark_feed_controls.FeedBrowserTests.test_private_controls_change_only_chosen_feed'
    suite = unittest.defaultTestLoader.loadTestsFromName(name)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.testsRun != 1 or result.skipped or not result.wasSuccessful():
        raise SystemExit('The required browser fixture must run once and pass')


if __name__ == '__main__':
    main()
