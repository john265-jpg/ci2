import re
from playwright.sync_api import Page, expect


def test_salicylic_acid_search(page: Page):
    """Full flow: load page, submit salicylic acid SMILES, verify ChEMBL data and 3D image."""
    page.goto("http://127.0.0.1:5000/")

    expect(page.locator("#smiles")).to_be_visible()
    expect(page.locator("#smiles")).to_have_value("O=C(O)c1ccccc1O")

    page.fill("#smiles", "O=C(O)c1ccccc1O")
    expect(page.locator("#smiles")).to_have_value("O=C(O)c1ccccc1O")
    page.click("button[type='submit']")

    results = page.locator("#results")
    expect(results).to_contain_text("CHEMBL424", timeout=20000)
    expect(results).to_contain_text("SALICYLIC ACID")
    expect(results).to_contain_text("C7H6O3")

    img = page.locator("#results img")
    expect(img).to_be_visible(timeout=20000)
    expect(img).to_have_attribute("src", re.compile(r"^/static/mol_[0-9a-f]{32}\.png$"))