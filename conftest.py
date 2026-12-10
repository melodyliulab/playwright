import pytest
from playwright.sync_api import Browser, Page, sync_playwright
from pathlib import Path

# 将page()声明为fixture, 用于装饰page()函数
@pytest.fixture
def page(request: pytest.FixtureRequest) -> Page:
    with sync_playwright() as playwright:
        browser: Browser = playwright.chromium.launch(headless=True)
        context = browser.new_context()
        page: Page = context.new_page()
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
        page.goto(Path(__file__).with_name("stock1.html").as_uri())
        # yield前准备资源
        yield page
        # yield后清理资源
        try:
            if request.node.rep_call.failed:
                artifacts_dir = Path(__file__).with_name("test-results")
                artifacts_dir.mkdir(exist_ok=True)
                artifact_name = request.node.name
                context.tracing.stop(
                    path=str(artifacts_dir / f"{artifact_name}.zip")
                )
                page.screenshot(path=str(artifacts_dir / f"{artifact_name}.png"))
            else:
                context.tracing.stop()
        finally:
            browser.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)
