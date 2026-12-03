import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "screens"
OUT.mkdir(exist_ok=True)
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501"
TABS = ["Job Matches", "Skill Gaps", "Learning Guide", "ATS Checker", "What-If", "Market Insights", "AI Assistant"]
ACTIONS = {"AI Assistant": ("Generate questions", "[Technical]")}


def shot(page, name, main_only=False, keep_scroll=False):
    page.wait_for_timeout(2500)
    if not keep_scroll:
        page.evaluate("document.querySelectorAll('section, div').forEach(e => { if (e.scrollTop) e.scrollTop = 0 })")
    page.wait_for_timeout(500)
    clip = {"x": 300, "y": 40, "width": 1140, "height": 860} if main_only else None
    page.screenshot(path=str(OUT / f"{name}.png"), clip=clip)
    print("saved", name, flush=True)


def guide_page():
    import pymupdf
    pdf = pymupdf.open(ROOT / "samples" / "sample_guide.pdf")
    for n in (0, 2):
        pdf[n].get_pixmap(dpi=110).save(OUT / f"09_pdf_guide_p{n + 1}.png")


with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
    page.goto(URL)
    page.wait_for_selector("text=Analyze my resume", timeout=60000)
    shot(page, "01_landing")
    page.set_input_files("input[type=file]", str(ROOT / "samples" / "sample_resume.txt"))
    page.wait_for_timeout(2000)
    page.get_by_text("India only").click()
    page.get_by_label("Preferred role (optional)").fill("Data Analyst")
    page.keyboard.press("Tab")
    page.wait_for_timeout(1000)
    page.get_by_role("button", name="Analyze my resume").click()
    page.wait_for_selector("text=Top matches from", timeout=600000)
    shot(page, "02_matches", main_only=True)
    for i, tab in enumerate(TABS[1:], start=3):
        locator = page.get_by_role("tab", name=tab)
        if locator.count() == 0:
            print("missing tab", tab)
            continue
        locator.first.click()
        page.wait_for_timeout(1500)
        if tab in ACTIONS:
            button, done = ACTIONS[tab]
            page.get_by_role("button", name=button).click()
            page.get_by_text(done).first.wait_for(timeout=600000)
            page.get_by_role("button", name=button).scroll_into_view_if_needed()
        shot(page, f"{i:02d}_{tab.lower().replace(' ', '_').replace('-', '')}", main_only=True, keep_scroll=tab in ACTIONS)
    browser.close()
guide_page()
