import re
import time
import pytest
from playwright.sync_api import Page, expect

def scroll_to_bottom(page, retries=3):
    """Reliable scroll to bottom with retry"""
    for _ in range(retries):
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(500)

def scroll_nav(page):
    """Scroll the sidebar nav"""
    page.evaluate("""
        const nav = document.querySelector("nav.flex-1.overflow-y-auto.py-3");
        if (nav) nav.scrollTop = nav.scrollHeight;
    """)
    page.wait_for_timeout(500)

def test_gm_first_manager(page: Page):
    group_name = f"Test Group {int(time.time() * 1000)}"

    # --- Login as professor2 (Group Admin) ---
    page.goto("https://dev.skillbit.com")
    page.locator('[placeholder="name@example.com"]').fill("professor2@stleo.com")
    page.locator('#password').fill("professor2")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    # --- Create Group ---
    page.goto("https://dev.skillbit.com/admin/groups")
    page.get_by_role("button", name="Create Group").first.click()
    page.locator('#name').fill(group_name)
    page.get_by_role("button", name="Create Group", exact=True).click()
    page.get_by_text("Success").first.wait_for(state="visible")

    # --- Open the group ---
    scroll_nav(page)
    actions_button = page.get_by_role("row", name=group_name).locator("button[aria-haspopup='menu']")
    actions_button.wait_for(state="visible")
    actions_button.click()
    page.get_by_role("menuitem", name="View Dashboard").click()
    page.wait_for_url(re.compile(r".*/groups/.*"))

    page.wait_for_timeout(50000)  # Wait for dashboard to load
    page.reload()

    page.get_by_role("heading", name=group_name).wait_for(state="visible")
    page.get_by_text("Group Dashboard - St. Leo").wait_for(state="visible")
    page.get_by_text("Total Members").wait_for(state="visible")
    page.get_by_text("1", exact=True).first.wait_for(state="visible")
    page.get_by_text("Managers").wait_for(state="visible")
    page.get_by_text("1", exact=True).nth(1).wait_for(state="visible")
    page.get_by_text("Challenges Solved").wait_for(state="visible")
    page.get_by_text("0", exact=True).first.wait_for(state="visible")
    page.get_by_text("Active Members").wait_for(state="visible")
    page.get_by_text("1", exact=True).nth(2).wait_for(state="visible")
    page.get_by_text("Status").wait_for(state="visible")
    #page.get_by_text("Open").wait_for(state="visible")
    page.get_by_text("Top Score").wait_for(state="visible")
    page.get_by_text("Average Score").wait_for(state="visible")
    page.get_by_text("Total Points", exact=True).wait_for(state="visible")
    scroll_to_bottom(page)
    page.get_by_role("heading", name="Scoreboard").wait_for(state="visible")
    scroll_to_bottom(page)
    page.get_by_role("heading", name="Recent Activity").wait_for(state="visible")
    scroll_to_bottom(page)
    page.get_by_role("heading", name="User Activity").wait_for(state="visible")
    page.get_by_role("heading", name="Rankings by Category").wait_for(state="visible")
    scroll_to_bottom(page)
    page.get_by_role("heading", name="Member Ranks").wait_for(state="visible")
    page.get_by_role("heading", name="Submission Rate Over Time").wait_for(state="visible")
    scroll_to_bottom(page)
    page.get_by_role("heading", name="Solves by Category").wait_for(state="visible")
    scroll_to_bottom(page)
    page.get_by_role("heading", name="Category Breakdown").wait_for(state="visible")
    scroll_to_bottom(page)
    page.get_by_role("heading", name="Members").wait_for(state="visible")
    page.get_by_text("1 member", exact=True).wait_for(state="visible")
    page.get_by_role("cell", name="professor2@stleo.com").wait_for(state="visible")
    page.get_by_role("cell", name="Org Admin").wait_for(state="visible")
    scroll_to_bottom(page)
    page.get_by_role("heading", name="Join Code").wait_for(state="visible")
    page.get_by_role("button", name="Regenerate code").click()
    page.get_by_text("Join code regenerated", exact=True).wait_for(state="visible")