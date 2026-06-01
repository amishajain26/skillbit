import os
import re
from playwright.sync_api import Page, expect

def login_as_admin(page: Page):
    """Automates the login process for the group manager."""
    page.goto('https://dev.skillbit.com')
    email = os.getenv("GROUP_ADMIN")
    password = os.getenv("TEST_PASSWORD")
    
    page.locator('[placeholder="name@example.com"]').fill(email)
    page.locator('#password').fill(password)
    page.get_by_role("button", name="Sign In").click()
    
    expect(page).to_have_url(re.compile(r".*/dashboard"))
    expect(page.get_by_text("WELCOME BACK", exact=False)).to_be_visible()

def navigate_to_group_management(page: Page):
    """Navigates directly to the group management page."""
    page.goto('https://dev.skillbit.com/admin/groups')
