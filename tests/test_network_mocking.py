import allure
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui


@allure.feature("Network Mocking")
@allure.title("Mock API response using Playwright page.route")
@pytest.mark.regression
def test_mock_api_response(page):

    def mock_user_response(route):
        route.fulfill(
            status=200,
            content_type="application/json",
            body='{"name": "Mocked User"}'
        )

    page.route("**/api/user", mock_user_response)

    page.goto("https://example.com")

    # kod JavaScript bezpośrednio w przeglądarce, w kontekście otwartej strony
    page.evaluate("""
        async () => {
            const response = await fetch('/api/user');
            const data = await response.json();

            const element = document.createElement('div');
            element.id = 'user-name';
            element.textContent = data.name;

            document.body.appendChild(element);
        }
    """)

    expect(page.locator("#user-name")).to_have_text("Mocked User")


@pytest.mark.regression
def test_continue_request(page):
    intercepted_urls = []

    def continue_request(route):
        intercepted_urls.append(route.request.url)
        route.continue_()

    page.route("https://example.com/", continue_request)

    response = page.goto("https://example.com/")

    assert response is not None
    assert response.ok
    assert intercepted_urls == ["https://example.com/"]


@pytest.mark.regression
def test_abort_request(page):
    page.route("**/api/user", lambda route: route.abort())

    page.goto("https://example.com")

    page.evaluate("""
        async () => {
            const element = document.createElement('div');
            element.id = 'network-status';

            try {
                await fetch('/api/user');
                element.textContent = 'Request succeeded';
            } catch (error) {
                element.textContent = 'Network error';
            }

            document.body.appendChild(element);
        }
    """)

    expect(page.locator("#network-status")).to_have_text("Network error")