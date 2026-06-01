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


def test_gm_join_code_old_invalid_and_format(page: Page):
    """
    Verify manager can regenerate group join code.
    Verify old join code becomes invalid immediately after regeneration.
    Verify join code format is valid 8-character alphanumeric.

    Flow:
      1. professor2 (org admin) creates a group and invites professor1
      2. professor1 accepts the invitation
      3. professor2 promotes professor1 to group manager
      4. professor1 (group manager) reveals join code, validates format
      5. professor1 regenerates the join code, validates new code format
      6. A third user (jainamisha2004) attempts to join with the OLD code — must be rejected
    """
    group_name = f"Test Group {int(time.time() * 1000)}"

    # =========================================================
    # STEP 1: Login as professor2 (org admin) and create group
    # =========================================================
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

    # --- Find group using search and open its dashboard ---
    page.get_by_placeholder("Search groups...").fill(group_name)
    page.wait_for_timeout(1500)
    group_row = page.get_by_role("row").filter(has_text=group_name)
    group_row.wait_for(state="visible")
    group_row.locator("button[aria-haspopup='menu']").click()
    page.get_by_role("menuitem", name="View Dashboard").click()
    page.wait_for_url(re.compile(r".*/groups/.*"))
    page.wait_for_timeout(3000)

    # =========================================================
    # STEP 2: Invite professor1 to the group
    # =========================================================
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

    # =========================================================
    # STEP 3: Login as professor1 and accept invitation
    # =========================================================
    page.locator('[placeholder="name@example.com"]').fill("professor1@stleo.com")
    page.locator('#password').fill("professor1")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    page.get_by_text("Pending Group Invitations").wait_for(state="visible")
    page.get_by_role("button", name="Accept").first.click()
    page.wait_for_timeout(3000)

    # --- Log out professor1 ---
    page.get_by_role("button", name=re.compile(r"professor1", re.IGNORECASE)).click()
    page.get_by_role("menuitem", name="Log out").click()
    expect(page).to_have_url(re.compile(r".*/login"))

    # =========================================================
    # STEP 4: Login as professor2 and promote professor1 to group manager
    # =========================================================
    page.locator('[placeholder="name@example.com"]').fill("professor2@stleo.com")
    page.locator('#password').fill("professor2")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    # Navigate to groups list and find group via search
    page.goto("https://dev.skillbit.com/admin/groups")
    page.wait_for_load_state("networkidle")
    page.get_by_placeholder("Search groups...").fill(group_name)
    page.wait_for_timeout(1500)
    group_row = page.get_by_role("row").filter(has_text=group_name)
    group_row.wait_for(state="visible")
    group_row.locator("button[aria-haspopup='menu']").click()
    page.get_by_role("menuitem", name="View Dashboard").click()
    page.wait_for_url(re.compile(r".*/groups/.*"))
    page.wait_for_timeout(50000)
    page.reload()
    page.wait_for_load_state("networkidle")

    # Promote professor1 to group manager
    # Scroll down so the members table is fully loaded
    scroll_to_bottom(page)
    page.wait_for_timeout(1500)

    # Use filter(has_text=) instead of name= for row matching
    prof1_row = page.get_by_role("row", name=re.compile(r"professor1@stleo\.com", re.IGNORECASE))
    prof1_row.wait_for(state="visible")
    try:
        prof1_row.locator("button[aria-haspopup='menu']").click(timeout=3000)
        page.get_by_role("menuitem", name=re.compile(r"Promote", re.IGNORECASE)).click(timeout=3000)
    except Exception:
        prof1_row.get_by_role("button", name=re.compile(r"Promote|Manager", re.IGNORECASE)).click()
    page.get_by_text(re.compile(r"Promoted|Success", re.IGNORECASE)).first.wait_for(state="visible")

    # --- Log out professor2 ---
    page.get_by_role("button", name=re.compile(r"professor2", re.IGNORECASE)).click()
    page.get_by_role("menuitem", name="Log out").click()
    expect(page).to_have_url(re.compile(r".*/login"))

    # =========================================================
    # STEP 5: Login as professor1 (group manager) — perform join code operations
    # =========================================================
    page.locator('[placeholder="name@example.com"]').fill("professor1@stleo.com")
    page.locator('#password').fill("professor1")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    # Navigate to the group via /my-groups (professor1 is not an org admin)
    page.goto("https://dev.skillbit.com/my-groups")
    page.wait_for_load_state("networkidle")
    scroll_to_bottom(page)
    page.get_by_text(group_name, exact=True).first.click()
    expect(page).to_have_url(re.compile(r".*/groups/.*"))
    page.wait_for_timeout(50000)
    page.reload()
    page.wait_for_load_state("networkidle")

    # --- Reveal the current join code and capture it ---
    scroll_to_bottom(page)
    page.get_by_role("heading", name="Join Code").wait_for(state="visible")
    page.get_by_role("button", name="Reveal code").click()

    # Capture the original join code text
    code_element = page.locator("code, [data-testid='join-code'], .join-code, input[readonly]").first
    code_element.wait_for(state="visible")
    original_code = code_element.inner_text().strip()

    # --- Validate 8-character alphanumeric format ---
    assert len(original_code) == 8, f"Join code '{original_code}' is not 8 characters long"
    assert original_code.isalnum(), f"Join code '{original_code}' is not alphanumeric"

    # --- Regenerate the join code ---
    page.get_by_role("button", name="Regenerate code").click()
    page.wait_for_timeout(2000)

    # Reveal the new code
    #page.get_by_role("button", name="Reveal code").click()
    code_element = page.locator("code, [data-testid='join-code'], .join-code, input[readonly]").first
    code_element.wait_for(state="visible")
    new_code = code_element.inner_text().strip()

    # --- Validate the new code format ---
    assert len(new_code) == 8, f"New join code '{new_code}' is not 8 characters long"
    assert new_code.isalnum(), f"New join code '{new_code}' is not alphanumeric"

    # --- Verify the code actually changed ---
    assert new_code != original_code, f"Join code was not regenerated: old='{original_code}', new='{new_code}'"

    # --- Logout professor1 ---
    page.get_by_role("button", name=re.compile(r"professor1", re.IGNORECASE)).click()
    page.get_by_role("menuitem", name="Log out").click()
    expect(page).to_have_url(re.compile(r".*/login"))

    # =========================================================
    # STEP 6: Login as jainamisha2004 and attempt to use the OLD (invalid) join code
    # =========================================================
    page.locator('[placeholder="name@example.com"]').fill("jainamisha2004@gmail.com")
    page.locator('#password').fill("Amisha@04")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(re.compile(r".*/dashboard"))

    # Navigate to join-by-code page
    page.goto("https://dev.skillbit.com/my-groups")
    page.wait_for_timeout(1000)

    join_input = page.get_by_role("button", name=re.compile(r"Join Group", re.IGNORECASE)).first
    join_input.wait_for(state="visible")
    join_input.click()

    join_text_input = page.get_by_role("textbox", name="Join Code").first
    join_text_input.wait_for(state="visible")
    join_text_input.fill(original_code)
    page.get_by_role("button", name="Join Group", exact=True).click()

    # The old code should be rejected with an error
    page.get_by_text(
        re.compile(r"Error", re.IGNORECASE)
    ).first.wait_for(state="visible")
    page.get_by_text(
        re.compile(r"Invalid join code or group not found", re.IGNORECASE)
    ).first.wait_for(state="visible")