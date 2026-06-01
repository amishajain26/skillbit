import os
import re
from playwright.sync_api import Page, expect

def test_has_title(page: Page):
    page.goto('https://dev.skillbit.com')
    expect(page).to_have_title(re.compile(r"skillbit", re.IGNORECASE))

def test_login_and_navigate(page: Page):
    page.goto('https://dev.skillbit.com')

    # Credentials from .env
    email = os.getenv("GROUP_ADMIN")
    password = os.getenv("TEST_PASSWORD")

    page.locator('[placeholder="name@example.com"]').fill(email)
    page.locator('#password').fill(password)
    page.get_by_role("button", name="Sign In").click()

    page.wait_for_timeout(3000)

    expect(page).to_have_url(re.compile(r".*/dashboard"))
    expect(page.get_by_text("WELCOME BACK", exact=False)).to_be_visible()
