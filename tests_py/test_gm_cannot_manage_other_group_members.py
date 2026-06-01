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

def test_gm_cannot_manage_other_group_members(page: Page):
    group_name = f"Test Group {int(time.time() * 1000)}"
    challenge_name = f"challenge_{int(time.time() * 1000)}"
    group_name_2 = f"Test Group 2 {int(time.time() * 1000)}"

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

    page.get_by_role("button", name="Create Group").first.click()
    page.locator('#name').fill(group_name_2)
    page.get_by_role("button", name="Create Group", exact=True).click()
    page.get_by_text("Success").first.wait_for(state="visible")

    # --- Open the group ---
    page.get_by_role("textbox", name="Search groups...").click()
    page.get_by_role("textbox", name="Search groups...").fill(group_name)
    page.get_by_role("textbox", name="Search groups...").press("Enter")
    actions_button = page.get_by_role("row", name=group_name).locator("button[aria-haspopup='menu']")
    actions_button.wait_for(state="visible")
    actions_button.click()
    page.get_by_role("menuitem", name="View Dashboard").click()
    page.wait_for_url(re.compile(r".*/groups/.*"))

    # --- Invite professor1 ---
    scroll_to_bottom(page)
    invite_input = page.get_by_role("textbox", name=re.compile(r"Add member", re.IGNORECASE))
    invite_input.wait_for(state="visible")
    invite_input.scroll_into_view_if_needed()
    invite_input.fill("professor1@stleo.com")
    page.get_by_role("button", name="Add").click()
    page.get_by_text("Invite Sent").first.wait_for(state="visible")
    invite_input.fill("jainamisha2004@gmail.com")
    page.get_by_role("button", name="Add").click()
    page.get_by_text("Invite Sent").first.wait_for(state="visible")

    page.goto("https://dev.skillbit.com/admin/groups")
    page.wait_for_timeout(60000)
    page.reload()
    page.get_by_role("textbox", name="Search groups...").click()
    page.get_by_role("textbox", name="Search groups...").fill(group_name_2)
    page.get_by_role("textbox", name="Search groups...").press("Enter")
    actions_button = page.get_by_role("row", name=group_name_2).locator("button[aria-haspopup='menu']")
    actions_button.wait_for(state="visible")
    actions_button.click()
    page.get_by_role("menuitem", name="View Dashboard").click()
    page.wait_for_url(re.compile(r".*/groups/.*"))

    scroll_to_bottom(page)
    invite_input = page.get_by_role("textbox", name=re.compile(r"Add member", re.IGNORECASE))
    invite_input.wait_for(state="visible")
    invite_input.scroll_into_view_if_needed()
    invite_input.fill("professor1@stleo.com")
    page.get_by_role("button", name="Add").click()
    page.get_by_text("Invite Sent").first.wait_for(state="visible")
    invite_input.fill("jainamisha2004@gmail.com")
    page.get_by_role("button", name="Add").click()
    page.get_by_text("Invite Sent").first.wait_for(state="visible")

    # --- Log out professor2 ---
    page.get_by_role("button", name=re.compile(r"professor2", re.IGNORECASE)).click()
    page.get_by_role("menuitem", name="Log out").click()
    expect(page).to_have_url(re.compile(r".*/login"))

    # --- Login as professor1 ---
    page.locator('[placeholder="name@example.com"]').fill("professor1@stleo.com")
    page.locator('#password').fill("professor1")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    # --- Accept invitation ---
    page.get_by_text("Pending Group Invitations").wait_for(state="visible")
    page.get_by_role("button", name="Accept").first.click()
    page.wait_for_timeout(3000)
    
    page.get_by_text("Pending Group Invitations").wait_for(state="visible")
    page.get_by_role("button", name="Accept").first.click()
    page.wait_for_timeout(3000)

    page.get_by_role("button", name=re.compile(r"professor1", re.IGNORECASE)).click()
    page.get_by_role("menuitem", name="Log out").click()
    expect(page).to_have_url(re.compile(r".*/login"))

    # --- Login professor2 ---
    page.locator('[placeholder="name@example.com"]').fill("professor2@stleo.com")
    page.locator('#password').fill("professor2")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    # --- Promote professor1 ---
    page.goto("https://dev.skillbit.com/admin/groups")
    page.get_by_role("textbox", name="Search groups...").click()
    page.get_by_role("textbox", name="Search groups...").fill(group_name)
    page.get_by_role("textbox", name="Search groups...").press("Enter")
    actions_button = page.get_by_role("row", name=group_name).locator("button[aria-haspopup='menu']")
    actions_button.wait_for(state="visible")
    actions_button.click()
    page.get_by_role("menuitem", name="View Dashboard").click()
    page.wait_for_url(re.compile(r".*/groups/.*"))
    page.wait_for_timeout(50000)
    page.reload()

    scroll_to_bottom(page)
    invite_input = page.get_by_role("textbox", name=re.compile(r"Add member", re.IGNORECASE))
    invite_input.wait_for(state="visible")
    invite_input.scroll_into_view_if_needed()

    # --- Fix: scope button to professor1 row only and avoid wait_for() return value error ---
    prof1_row = page.get_by_role("row", name=re.compile(r"professor1@stleo\.com", re.IGNORECASE))
    prof1_row.wait_for(state="visible")
    
    # Try clicking the action menu "..." if it exists, otherwise click the direct button
    try:
        prof1_row.locator("button[aria-haspopup='menu']").click(timeout=3000)
        page.get_by_role("menuitem", name=re.compile(r"Promote", re.IGNORECASE)).click(timeout=3000)
    except:
        # Fallback if it's a direct button
        prof1_row.get_by_role("button", name=re.compile(r"Promote|Manager", re.IGNORECASE)).click()
        
    page.get_by_text(re.compile(r"Promoted|Success", re.IGNORECASE)).first.wait_for(state="visible")

    page.get_by_role("button", name=re.compile(r"professor2", re.IGNORECASE)).click()
    page.get_by_role("menuitem", name="Log out").click()
    expect(page).to_have_url(re.compile(r".*/login"))

    # --- Login as hellobye ---
    page.locator('[placeholder="name@example.com"]').fill("jainamisha2004@gmail.com")
    page.locator('#password').fill("Amisha@04")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    # --- Accept invitation ---
    page.get_by_text("Pending Group Invitations").wait_for(state="visible")
    page.get_by_role("button", name="Accept").first.click()
    page.wait_for_timeout(3000)
    
    page.get_by_text("Pending Group Invitations").wait_for(state="visible")
    page.get_by_role("button", name="Accept").first.click()
    page.wait_for_timeout(3000)

    page.get_by_role("button", name=re.compile(r"hellobye", re.IGNORECASE)).click()
    page.get_by_role("menuitem", name="Log out").click()
    expect(page).to_have_url(re.compile(r".*/login"))

    page.locator('[placeholder="name@example.com"]').fill("professor1@stleo.com")
    page.locator('#password').fill("professor1")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))
    page.goto("https://dev.skillbit.com/my-groups")
    page.wait_for_timeout(1000)
    page.get_by_role("textbox", name="Search groups...").click()
    page.get_by_role("textbox", name="Search groups...").fill(group_name)
    page.get_by_role("textbox", name="Search groups...").press("Enter")
    page.get_by_role("link", name="View").first.click()
    page.wait_for_timeout(50000)
    page.reload()

    page.get_by_role("heading", name=group_name).wait_for(state="visible")
    page.get_by_text("Group Dashboard - St. Leo").wait_for(state="visible")
    page.get_by_text("Total Members").wait_for(state="visible")
    page.get_by_text("2", exact=True).first.wait_for(state="visible")
    page.get_by_text("Managers").wait_for(state="visible")
    page.get_by_text("2", exact=True).nth(1).wait_for(state="visible")
    page.get_by_text("Challenges Solved").wait_for(state="visible")
    page.get_by_text("0", exact=True).first.wait_for(state="visible")
    page.get_by_text("Active Members").wait_for(state="visible")
    page.get_by_text("2", exact=True).nth(2).wait_for(state="visible")
    page.get_by_text("Status").wait_for(state="visible")
    page.get_by_text("Open").wait_for(state="visible")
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
    page.get_by_text("3 members", exact=True).wait_for(state="visible")
    page.get_by_role("cell", name="professor2@stleo.com").wait_for(state="visible")
    page.get_by_role("cell", name="jainamisha2004@gmail.com").wait_for(state="visible")
    page.get_by_role("cell", name="professor1@stleo.com").wait_for(state="visible")
    prof2_row = page.get_by_role("row", name=re.compile(r"professor2@stleo\.com", re.IGNORECASE))
    prof2_row.wait_for(state="visible")
    prof2_row.get_by_text("Org Admin").wait_for(state="visible")
    prof2_row.get_by_role("button", name=re.compile(r"Remove member", re.IGNORECASE)).wait_for(state="hidden")

    hellobye_row = page.get_by_role("row", name=re.compile(r"jainamisha2004@gmail\.com", re.IGNORECASE))
    hellobye_row.wait_for(state="visible")

    # --- Remove hellobye ---
    hellobye_row.get_by_text("Member").wait_for(state="visible")
    hellobye_row.get_by_role("button", name=re.compile(r"Remove member", re.IGNORECASE)).click()
    page.get_by_text("2 members", exact=True).wait_for(state="visible")

    hellobye_row.wait_for(state="hidden")
    scroll_to_bottom(page)
    page.get_by_role("heading", name="Join Code").wait_for(state="visible")
    page.get_by_role("button", name="Regenerate code").click()
    page.get_by_text("Join code regenerated", exact=True).wait_for(state="visible")

    page.goto("https://dev.skillbit.com/my-groups")
    page.wait_for_timeout(1000)
    page.get_by_role("textbox", name="Search groups...").click()
    page.get_by_role("textbox", name="Search groups...").fill(group_name)
    page.get_by_role("textbox", name="Search groups...").press("Enter")
    page.get_by_role("link", name="View").first.click()
    page.wait_for_timeout(50000)
    page.reload()

    page.get_by_role("heading", name=group_name).wait_for(state="visible")
    page.get_by_text("Group Dashboard - St. Leo").wait_for(state="visible")
    page.get_by_text("Total Members").wait_for(state="visible")
    page.get_by_text("2", exact=True).first.wait_for(state="visible")
    page.get_by_text("Managers").wait_for(state="visible")
    page.get_by_text("2", exact=True).nth(1).wait_for(state="visible")
    page.get_by_text("Challenges Solved").wait_for(state="visible")
    page.get_by_text("0", exact=True).first.wait_for(state="visible")
    page.get_by_text("Active Members").wait_for(state="visible")
    page.get_by_text("2", exact=True).nth(2).wait_for(state="visible")
    page.get_by_text("Status").wait_for(state="visible")
    page.get_by_text("Open").wait_for(state="visible")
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
    page.get_by_text("3 members", exact=True).wait_for(state="visible")
    page.get_by_role("cell", name="professor2@stleo.com").wait_for(state="visible")
    page.get_by_role("cell", name="jainamisha2004@gmail.com").wait_for(state="visible")
    page.get_by_role("cell", name="professor1@stleo.com").wait_for(state="visible")
    prof2_row = page.get_by_role("row", name=re.compile(r"professor2@stleo\.com", re.IGNORECASE))
    prof2_row.wait_for(state="visible")
    prof2_row.get_by_text("Org Admin").wait_for(state="visible")
    prof2_row.get_by_role("button", name=re.compile(r"Remove member", re.IGNORECASE)).wait_for(state="hidden")

    hellobye_row = page.get_by_role("row", name=re.compile(r"jainamisha2004@gmail\.com", re.IGNORECASE))
    hellobye_row.wait_for(state="visible")

    # --- Remove hellobye ---
    hellobye_row.get_by_text("Member").wait_for(state="visible")
    hellobye_row.get_by_role("button", name=re.compile(r"Remove member", re.IGNORECASE)).wait_for(state="hidden")

    page.get_by_role("heading", name="Join Code").wait_for(state="hidden")
