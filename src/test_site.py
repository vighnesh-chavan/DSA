from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent/'site'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844})
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto((root/'index.html').as_uri())
    assert page.locator('#questions li').count()==400
    assert page.locator('#questions .done').count()==400
    assert page.locator('#sheets [aria-pressed=true],#groups [aria-pressed=true]').count()==0
    assert page.locator('#clearFilters').is_disabled()
    page.get_by_role('button',name='Group B',exact=True).click()
    assert page.locator('#questions li').count()==80
    page.get_by_role('button',name='D. Advanced',exact=True).click()
    assert page.locator('#questions li').count()==20
    page.get_by_role('button',name='D. Advanced',exact=True).click()
    assert page.locator('#questions li').count()==80
    page.locator('#filter').fill('nonexistent xyz')
    assert page.locator('#questions li').count()==0
    page.locator('#clearFilters').click()
    assert page.locator('#filter').input_value()==''
    assert page.locator('#questions li').count()==400
    assert page.locator('#sheets [aria-pressed=true],#groups [aria-pressed=true]').count()==0
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    for file in sorted((root/'lessons').glob('*.html')):
        page.goto(file.as_uri())
        assert page.locator('#step').inner_text().startswith('Step 1 of ')
        assert page.locator('#prev').is_disabled()
        for mode in ['brute','fast']:
            page.locator('#'+mode).click()
            assert page.locator('#step').inner_text().startswith('Step 1 of ')
            page.locator('#next').click()
            assert page.locator('#step').inner_text().startswith('Step 2 of ')
            page.locator('#prev').click()
            assert page.locator('#step').inner_text().startswith('Step 1 of ')
            # Run every actual render through button controls.
            page.evaluate("() => {while(!document.getElementById('next').disabled)document.getElementById('next').click()}")
            assert page.locator('#operation').inner_text().startswith('Result:')
            page.locator('#reset').click()
            assert page.locator('#step').inner_text().startswith('Step 1 of ')
        page.locator('#theme').click()
        assert page.locator('html').get_attribute('data-theme')=='light'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),file.name
        print('OK',file.name)
    assert not errors,errors
    browser.close()
