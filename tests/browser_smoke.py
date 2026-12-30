"""Check the built app at its actual Pages subpath using deterministic data."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, os, re, shutil, tempfile, threading
from datetime import datetime, timedelta, timezone
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
SLUG='strangeskies'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def test_rule(page,base):
    page.goto(base)
    page.get_by_role('link',name='Can an airport report a bird strike nobody saw?',exact=False).click()
    expect(page.locator('#outcome')).to_contain_text('Presume')
    page.click('[data-ft="200"]')
    expect(page.locator('#read')).to_contain_text('60.96')
    expect(page.locator('#outcome')).to_contain_text('Presume')
    page.check('#other')
    expect(page.locator('#outcome')).to_contain_text('No strike')
    page.uncheck('#other')
    page.click('[data-ft="201"]')
    expect(page.locator('#outcome')).to_contain_text('No strike')
    page.check('#witness')
    expect(page.locator('#outcome')).to_contain_text('Report')
    page.goto(page.locator('#share').get_attribute('href'))
    page.reload()
    expect(page.locator('#witness')).to_be_checked()
    expect(page.locator('#feet')).to_have_value('201')
    page.uncheck('#witness')
    page.check('#damage')
    expect(page.locator('#outcome')).to_contain_text('Report')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    year=page.locator('.series a').first
    target=year.inner_text().split()[0]
    year.click()
    expect(page.locator('#event')).to_have_value('Bird strike',timeout=90000)
    expect(page.locator('#year')).to_have_value(target)

def test_pending_search(page):
    # Hold the completed all-years response while retaining genuine progress
    # events. No timing assumptions about the worker or fixture size.
    page.evaluate("window.holdResult = true")
    page.click('[data-discover="Iqaluit"]')
    page.wait_for_function("typeof window.releaseResult === 'function'")
    expect(page.locator('#status')).to_contain_text('year groups')
    expect(page.locator('#results')).to_have_attribute('aria-busy', 'true')
    expect(page.locator('#results')).to_contain_text('Iqaluit')
    expect(page.locator('#results article, #results button, #year-view button')).to_have_count(0)
    expect(page.locator('#search-link')).to_be_hidden()
    expect(page.locator('#pagination')).to_be_hidden()
    expect(page.locator('#page-number')).to_be_empty()
    # Change the selection before releasing the obsolete no-match response.
    page.click('#reset')
    expect(page.locator('#results article')).to_have_count(1)
    page.evaluate("window.releaseResult()")
    expect(page.locator('#status')).to_contain_text('1 report · 2026')
    expect(page.locator('#results article')).to_have_count(1)
    expect(page.locator('#results')).not_to_have_attribute('aria-busy', 'true')


def main():
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT/'dist',Path(temporary)/SLUG)
        assets=Path(temporary)/'assets';assets.mkdir()
        # The catalogue serves these shared scripts outside the project build.
        for name in ('tool-metrics.js','tool-finder.js'):
            (assets/name).write_text('')
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=temporary))
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
                page=browser.new_page(viewport={'width':1280,'height':900})
                errors=[];failed=[]
                page.on('pageerror',lambda error:errors.append(str(error)))
                page.on('console',lambda message:errors.append(message.text) if message.type=='error' else None)
                page.on('response',lambda response:failed.append(response.url) if response.status>=400 and response.url.startswith('http://127.0.0.1:') else None)
                initial=browser.new_page(java_script_enabled=False)
                initial.goto(f'http://127.0.0.1:{server.server_port}/{SLUG}/')
                expect(initial.locator('[data-discover="Iqaluit"]')).to_be_disabled()
                initial.close()
                page.add_init_script("""window.Worker = class extends Worker {
                    constructor(...args) {
                        super(...args);
                        this.addEventListener("message", event => {
                            if (!window.holdResult || event.data.type !== "found") return;
                            window.holdResult = false;
                            event.stopImmediatePropagation();
                            window.releaseResult = () => this.dispatchEvent(
                                new MessageEvent("message", {data: event.data})
                            );
                        });
                    }
                };""")
                response=page.goto(f'http://127.0.0.1:{server.server_port}/{SLUG}/')
                assert response.ok
                expect(page.locator('h1')).to_be_visible()
                expect(page.locator('#results article')).to_have_count(1)
                test_pending_search(page)
                page.click('[data-discover="Iqaluit"]')
                expect(page.locator('#results')).to_contain_text('No occurrences found')
                expect(page.locator('#query')).to_have_value('Iqaluit')
                expect(page.locator('#year')).to_have_value('')
                page.click('#reset')
                expect(page.locator('#year')).to_have_value('2026')
                page.locator('#year-view button').click()
                page.locator('#year-view summary').click()
                year=page.locator('.year-bar').filter(has_text='2023')
                expect(year).to_contain_text('25')
                page.click('#next')
                expect(page.locator('#page-number')).to_have_text('Page 2 of 2')
                expect(page.locator('#results article')).to_have_count(3)
                page.locator('#year-view summary').click()
                year.click()
                expect(page.locator('#year')).to_have_value('2023')
                expect(page.locator('#next')).to_be_visible()
                page.click('#next')
                expect(page.locator('#page-number')).to_have_text('Page 2 of 2')
                link=page.locator('#search-link').evaluate('a => a.href')
                assert 'page=2' in link
                page.click('a[href="#sources"]')
                page.click('a.primary[href="#explore"]')
                assert page.url==link
                page.reload()
                expect(page.locator('#page-number')).to_have_text('Page 2 of 2')
                expect(page.locator('#results article')).to_have_count(1)
                page.goto(link.replace('page=2','page=999'))
                expect(page.locator('#search-link')).to_have_attribute('href',link)
                page.locator('#query').fill('No matching fixture')
                expect(page.locator('#results article')).to_have_count(0)
                page.locator('#query').fill('2025 t-0002')
                expect(page.locator('#year')).to_have_value('2024')
                expect(page.locator('#results')).to_contain_text('2025T0002')
                page.goto(page.locator('#search-link').evaluate('a => a.href'))
                page.reload()
                expect(page.locator('#results')).to_contain_text('2025T0002')
                page.locator('#query').fill('2026T0001')
                expect(page.locator('#results')).to_contain_text('2026T0001')
                expect(page.locator('#results article')).to_have_count(1)
                page.route('**/terminalpulse/airport-years.json', lambda route: route.fulfill(json={
                    'schema_version': 1, 'measure': 'Annual passenger movements',
                    'airports': {'YHZ': {'years': {'2026': 12345}}}}))
                page.get_by_role('button', name='Test airport').click()
                expect(page.locator('.full-report')).not_to_have_attribute('open','')
                expect(page.get_by_role('button', name='Copy report link')).to_be_in_viewport()
                page.locator('.full-report summary').click()
                expect(page.locator('.full-report')).to_contain_text('Aerodrome')
                page.get_by_text('Passenger traffic at YHZ in 2026').click()
                expect(page.get_by_text('Statistics Canada recorded 12,345', exact=False)).to_be_visible()
                page.keyboard.press('Escape')
                for width,height in [(1280,900),(390,844),(320,700)]:
                    page.set_viewport_size({'width':width,'height':height})
                    page.evaluate('scrollTo(0,0)')
                    expect(page.locator('#query')).to_be_in_viewport()
                    expect(page.locator('#results .report-title').first).to_be_in_viewport()
                    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), f'horizontal overflow at {width}px'
                page.get_by_role('link',name='Find TSB air, marine, rail and pipeline occurrence records').click()
                expect(page.locator('h1')).to_have_text('Find Canadian transport occurrence records')
                page.get_by_role('link',name='Rail',exact=True).click()
                assert page.url.endswith('occurrences.html#rail')
                assert page.locator('script[src="/assets/tool-finder.js"]').count()==1
                expect(page.locator('#rail')).to_be_in_viewport()
                assert page.locator('a[href$=".csv"]').count()==8
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                test_rule(page,f'http://127.0.0.1:{server.server_port}/{SLUG}/')
                assert 'wildlife-strikes/' in (ROOT/'dist/sitemap.xml').read_text()
                assert not errors,errors
                assert not failed,failed
                browser.close()
            print(SLUG+': subpath, interaction, JavaScript errors and mobile overflow checks passed')
        finally:server.shutdown();server.server_close()
if __name__=='__main__':main()
