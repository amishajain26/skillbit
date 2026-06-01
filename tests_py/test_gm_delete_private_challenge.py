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

def test_gm_invite_users(page: Page):
    group_name = f"Test Group {int(time.time() * 1000)}"
    challenge_name = f"challenge_{int(time.time() * 1000)}"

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

    # --- Invite professor1 ---
    scroll_to_bottom(page)
    invite_input = page.get_by_role("textbox", name=re.compile(r"Add member", re.IGNORECASE))
    invite_input.wait_for(state="visible")
    invite_input.scroll_into_view_if_needed()
    invite_input.fill("professor1@stleo.com")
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
    scroll_to_bottom(page)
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

    page.locator('[placeholder="name@example.com"]').fill("professor1@stleo.com")
    page.locator('#password').fill("professor1")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    page.evaluate("document.querySelector('nav.flex-1.overflow-y-auto.py-3').scrollTop = document.querySelector('nav.flex-1.overflow-y-auto.py-3').scrollHeight")
    page.get_by_role("link", name="Content Manager").click()
    # Find the menu button that is NOT the profile menu
    page.locator("button[aria-haspopup='menu']").filter(has_not_text=re.compile(r"professor1", re.IGNORECASE)).first.click()
    dropdown = page.locator("[role='menu']")
    dropdown.evaluate("node => node.scrollTop = node.scrollHeight")
    page.get_by_role("menuitem", name=group_name).click()

    page.get_by_role("link", name="Create Challenge").click()
    page.get_by_role("heading", name="Create New Challenge").click()
    page.get_by_text("Add a new challenge to the").click()
    page.get_by_role("textbox", name="Challenge Title").click()
    page.get_by_role("textbox", name="Challenge Title").fill(challenge_name)
    page.get_by_role("combobox").click()
    page.get_by_text("Reconnaissance").click()
    page.get_by_text("Questions", exact=True).click()
    page.get_by_role("button", name="Add Question").click()
    page.get_by_role("textbox", name="Enter the question...").click()
    page.get_by_role("textbox", name="Enter the question...").fill("question 1")
    page.get_by_role("textbox", name="e.g. CTF{flag_here}").click()
    page.get_by_role("textbox", name="e.g. CTF{flag_here}").fill("8")
    page.get_by_role("button", name="Add Hint").click()
    page.get_by_role("textbox", name="Hint text...").click()
    page.get_by_role("textbox", name="Hint text...").fill("hint 1")
    page.get_by_text("Free").click()
    page.get_by_role("button", name="Add Hint").click()
    page.get_by_role("textbox", name="Hint text...").nth(1).click()
    page.get_by_role("textbox", name="Hint text...").nth(1).fill("hint 2")
    page.get_by_placeholder("Penalty").nth(1).click()
    page.get_by_placeholder("Penalty").nth(1).fill("010")
    page.get_by_text("URL Resources")
    page.locator("div:nth-child(2) > div:nth-child(3) > .space-y-1\\.5 > .inline-flex").click()
    page.get_by_role("textbox", name="Title", exact=True).click()
    page.get_by_role("textbox", name="Title", exact=True).fill("sql")
    page.get_by_role("textbox", name="URL").click()
    page.get_by_role("textbox", name="URL").click()
    page.get_by_role("textbox", name="URL").fill("https://youtu.be/hlGoQC332VM?si=PTs23KcdkV1P6XhF")
    page.get_by_role("button", name="Publish Challenge").click()
    page.get_by_label("Challenges").get_by_text("Challenges", exact=True).click()
    page.get_by_role("cell", name="challenge").click()
    page.get_by_role("cell", name="professor1").click()
    page.get_by_role("table").get_by_text("Published").click()
    page.get_by_text("Total Challenges").click()
    page.get_by_text("1", exact=True).first.click()
    page.get_by_text("Published").first.click()
    page.get_by_text("1", exact=True).nth(1).click()

    # --- Invite demo26 ---
    page.goto("https://dev.skillbit.com/my-groups")
    page.wait_for_timeout(1000)
    scroll_to_bottom(page)
    page.get_by_text(group_name, exact=True).first.click()

    scroll_to_bottom(page)
    invite_input = page.get_by_role("textbox", name=re.compile(r"Add member", re.IGNORECASE))
    invite_input.wait_for(state="visible")
    invite_input.scroll_into_view_if_needed()
    invite_input.fill("jainamisha2004@gmail.com")
    page.get_by_role("button", name="Add").click()
    page.get_by_text("Invite Sent").first.wait_for(state="visible")

    # --- Logout professor1 ---
    page.get_by_role("button", name=re.compile(r"professor1", re.IGNORECASE)).click()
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
    #page.get_by_text("Success").first.wait_for(state="visible")

    page.goto("https://dev.skillbit.com/challenges/active")
    page.get_by_role("button", name="Search").click()
    page.get_by_role("textbox", name="Search challenges...").click()
    page.get_by_role("textbox", name="Search challenges...").fill(challenge_name)
    page.get_by_role("button", name=re.compile(f"{challenge_name}.*Reconnaissance", re.IGNORECASE)).first.click()
    page.get_by_text("by professor1").first.click()
    page.get_by_role("textbox", name="Enter flag...").click()
    page.get_by_role("textbox", name="Enter flag...").fill("7")
    page.get_by_role("button", name="Submit").click()
    page.get_by_text("Incorrect", exact=True).click()
    page.get_by_role("textbox", name="Enter flag...").click()
    page.get_by_role("textbox", name="Enter flag...").fill("")
    page.get_by_role("textbox", name="Enter flag...").click()
    page.get_by_role("textbox", name="Enter flag...").fill("8")
    page.get_by_role("button", name="Submit").click()
    page.get_by_text("Challenge Completed!").first.wait_for(state="visible")

    # --- Logout hellobye ---
    page.get_by_role("button", name=re.compile(r"hellobye", re.IGNORECASE)).click()
    page.get_by_role("menuitem", name="Log out").click()
    expect(page).to_have_url(re.compile(r".*/login"))

    page.locator('[placeholder="name@example.com"]').fill("professor1@stleo.com")
    page.locator('#password').fill("professor1")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    page.locator("nav.flex-1.overflow-y-auto.py-3").wait_for(state="attached")
    scroll_nav(page)
    page.get_by_role("link", name="Content Manager").click()
    # Find the menu button that is NOT the profile menu
    menu_btn = page.locator("button[aria-haspopup='menu']").filter(has_not_text=re.compile(r"professor1", re.IGNORECASE)).first
    menu_btn.wait_for(state="visible")
    menu_btn.click()
    dropdown = page.locator("[role='menu']")
    dropdown.wait_for(state="visible")
    page.wait_for_timeout(1000)  # Wait for dropdown to populate
    dropdown.evaluate("node => node.scrollTop = node.scrollHeight")
    page.wait_for_timeout(500)
    page.get_by_role("menuitem", name=group_name).scroll_into_view_if_needed()
    page.get_by_role("menuitem", name=group_name).click()
    page.get_by_label("Challenges").get_by_text("Challenges", exact=True).click()
    page.get_by_role("cell", name="challenge").click()
    page.get_by_role("cell", name="professor1").click()
    page.get_by_role("table").get_by_text("Published").click()
    page.get_by_text("Total Challenges").click()
    page.get_by_text("1", exact=True).first.click()
    page.get_by_text("Published").first.click()
    page.get_by_text("1", exact=True).nth(1).click()
    page.get_by_role("button", name="Remove from group").click()
    page.get_by_role("heading", name="Delete Challenge").click()
    page.once("dialog", lambda dialog: dialog.dismiss())
    page.get_by_role("button", name="Delete permanently").click()
    #page.get_by_text("Challenge removed", exact=True).wait_for(state="visible")

    page.get_by_role("button", name=re.compile(r"professor1", re.IGNORECASE)).click()
    page.get_by_role("menuitem", name="Log out").click()
    expect(page).to_have_url(re.compile(r".*/login"))

    # --- Login as hellobye ---
    page.locator('[placeholder="name@example.com"]').fill("jainamisha2004@gmail.com")
    page.locator('#password').fill("Amisha@04")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    page.goto("https://dev.skillbit.com/challenges/active")
    page.get_by_role("button", name="Search").click()
    page.get_by_role("textbox", name="Search challenges...").click()
    page.get_by_role("textbox", name="Search challenges...").fill(challenge_name)
    page.wait_for_timeout(10000)
    page.get_by_role("button", name=re.compile(f"{challenge_name}.*Reconnaissance", re.IGNORECASE)).wait_for(state="hidden")
    page.keyboard.press("Escape")

    page.get_by_role("button", name=re.compile(r"hellobye", re.IGNORECASE)).click()
    page.get_by_role("menuitem", name="Log out").click()
    expect(page).to_have_url(re.compile(r".*/login"))

    # --- Login back as professor1 ---
    page.locator('[placeholder="name@example.com"]').fill("professor1@stleo.com")
    page.locator('#password').fill("professor1")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    # --- Verify member count and demo26 in members table ---
    page.get_by_text(group_name, exact=True).first.click()
    expect(page).to_have_url(re.compile(r".*/groups/.*"))
    page.wait_for_timeout(50000)
    page.reload()   

    page.get_by_text("Top Score").wait_for(state="visible")
    page.get_by_text("Top Score").locator("..").get_by_text("0", exact=True).wait_for(state="visible")

    page.get_by_text("Average Score").wait_for(state="visible")
    page.get_by_text("Average Score").locator("..").get_by_text("0", exact=True).wait_for(state="visible")
    
    page.get_by_text("Total Points", exact=True).wait_for(state="visible")
    page.get_by_text("Total Points", exact=True).locator("..").get_by_text("0", exact=True).wait_for(state="visible")

    page.get_by_text("Challenges Solved").wait_for(state="visible")
    page.get_by_text("Challenges Solved").locator("..").get_by_text("0", exact=True).first.wait_for(state="visible")
    
    hellobye_row = page.get_by_role("row", name=re.compile(r"hellobye", re.IGNORECASE)).first
    hellobye_row.wait_for(state="visible")
    hellobye_row.get_by_role("cell", name="0").first.wait_for(state="visible")
    scroll_to_bottom(page)
    page.get_by_role("heading", name="Recent Activity").wait_for(state="visible")
    scroll_to_bottom(page)
    page.get_by_role("textbox", name="Add member by email or").wait_for(state="visible")
    page.get_by_role("cell", name="jainamisha2004@gmail.com").wait_for(state="visible")
    page.get_by_text("Member", exact=True).wait_for(state="visible")