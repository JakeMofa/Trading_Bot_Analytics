"""Require dashboard browser acceptance tests and the official matching Chromium."""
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
    names = (
        'test_benchmark_feed_controls.FeedBrowserTests.test_private_controls_change_only_chosen_feed',
        'test_dashboard_visibility_browser.DashboardVisibilityBrowserTests.test_hidden_tab_releases_stream_and_resumes_with_current_market',
        'test_model_readout_browser.ModelReadoutBrowserTests.test_saved_abstention_survives_live_expiry_and_clears_on_rollover',
    )
    suite = unittest.defaultTestLoader.loadTestsFromNames(names)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.testsRun != len(names) or result.skipped or not result.wasSuccessful():
        raise SystemExit('Every required browser fixture must run once and pass')


if __name__ == '__main__':
    main()
