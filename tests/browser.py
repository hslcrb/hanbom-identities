"""Exercise the deployed interactions, or serve public/ on an ephemeral local port."""
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from functools import partial
from urllib.parse import urlsplit
import shutil
import sys

public = Path(__file__).resolve().parents[1] / 'public'


class Assets(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def end_headers(self):
        for line in (public/'_headers').read_text().splitlines():
            if line.startswith('  Content-Security-Policy:'):
                self.send_header('Content-Security-Policy',line.split(': ',1)[1])
        super().end_headers()


def line_width(sample):
    """Read a rendered, unwrapped copy of the editor without resizing the live field."""
    return sample.evaluate("""field => {
        const line = field.cloneNode();
        line.removeAttribute('id');
        line.value = field.value;
        line.wrap = 'off';
        Object.assign(line.style, {position:'absolute', width:'1px', textAlign:'left'});
        field.after(line);
        const width = line.scrollWidth;
        line.remove();
        return width;
    }""")


@contextmanager
def server():
    if len(sys.argv)>1:
        yield sys.argv[1]
        return
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Assets,directory=str(public))) as http:
        Thread(target=http.serve_forever,daemon=True).start()
        try:
            yield 'http://127.0.0.1:%d/' % http.server_port
        finally:
            http.shutdown()


with server() as url, sync_playwright() as p:
    browser = p.chromium.launch(executable_path=shutil.which('chromium'))
    context = browser.new_context(permissions=['clipboard-write','clipboard-read'],reduced_motion='reduce')
    page = context.new_page()
    page.set_default_timeout(6000)
    errors = []
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
    page.on('response',lambda r: errors.append(str(r.status)+' '+r.url) if r.status>=400 else None)
    assert page.goto(url,wait_until='networkidle').ok
    page.evaluate('document.fonts.ready')
    assert page.evaluate('document.fonts.check("56px Hanbom","한봄고등학교")')
    assert page.evaluate('[...document.images].filter(i=>i.hasAttribute("src")).every(i=>i.complete && i.naturalWidth)')
    assert page.locator('.proof-link[href="proof.html#값/전체"]').is_visible()
    assert page.locator('[data-example="값넋앉읽삶핥"]').inner_text()=='겹받침'
    for width in (1440,1024,820,768,681,680,560,480,390,360,320):
        page.set_viewport_size(dict(width=width,height=850))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        if width<=680:
            assert page.locator('.lead').bounding_box()['y']+page.locator('.lead').bounding_box()['height'] < page.locator('.slide-controls').bounding_box()['y'], width
    for width in (390,1440):
        page.set_viewport_size(dict(width=width,height=840))
        for expected in ('02','03','01'):
            page.locator('.next').click()
            assert page.locator('#number').inner_text()==expected
        if width==390:
            page.locator('#menu').click()
        page.locator('nav a[href="#logos"]').click()
        for mode in ('inverse','grid','original'):
            page.locator('button[data-mode='+mode+']').click()
            assert page.locator('.marks').get_attribute('data-mode')==mode
            for index in range(3):
                page.locator('article button').nth(index).click()
                assert page.locator('#viewer').is_visible()
                page.locator('#zoom').press('End')
                assert page.locator('#zoom').input_value()=='300'
                assert page.locator('#preview').evaluate('f=>f.scrollWidth>f.clientWidth || f.scrollHeight>f.clientHeight')
                page.keyboard.press('Escape')
        page.locator('[data-copy="#A62052"]').click()
        assert page.evaluate('navigator.clipboard.readText()')=='#A62052'
        for choice in page.locator('[data-example]').all():
            choice.click()
            assert page.locator('#sample').input_value()==choice.get_attribute('data-example')
            assert choice.get_attribute('aria-pressed')=='true'
            assert '다른 글꼴' not in page.locator('#support').inner_text()
        assert '0.700' in page.locator('#support').inner_text()
        page.locator('[data-example="시씨상쌍장짱"]').click()
        assert page.locator('#sample').input_value()=='시씨상쌍장짱'
        page.locator('[data-example="시장 쌍수 글씨"]').click()
        sample, kern = page.locator('#sample'), page.locator('#kerning')
        assert kern.is_checked()
        assert sample.evaluate('t=>getComputedStyle(t).fontKerning')=='normal'
        assert sample.evaluate('t=>getComputedStyle(t).letterSpacing')=='normal'
        original_size = page.locator('#size').input_value()
        adjusted = line_width(sample)
        kern.uncheck()
        assert sample.evaluate('t=>getComputedStyle(t).fontKerning')=='none'
        assert page.locator('#size').input_value()==original_size
        assert sample.input_value()=='시장 쌍수 글씨'
        assert adjusted != line_width(sample), 'No GPOS kerning in rendered sample'
        kern.check()
        assert adjusted == line_width(sample)
        kern.uncheck()
        page.locator('[data-example="싸쎄씨짜째찌"]').click()
        page.locator('#compare').check()
        assert page.locator('#reference strong').inner_text()=='한봄고등학교'
        assert page.locator('#reference').is_visible()
        assert page.locator('#reference strong').evaluate('t=>getComputedStyle(t).fontKerning')=='none'
        assert page.evaluate('getComputedStyle(document.querySelector("#reference strong")).fontSize === getComputedStyle(document.querySelector("#sample")).fontSize')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        for phrase in ('시장 쌍수 씨빌워', '제목 상업 시장 조선'):
            sample.fill(phrase)
            assert sample.evaluate('t=>t.scrollHeight < 2*parseFloat(getComputedStyle(t).lineHeight)'), (width, phrase)
            assert sample.evaluate('t=>getComputedStyle(t).fontSize') == page.locator('#reference strong').evaluate('t=>getComputedStyle(t).fontSize')
        page.locator('#sample').fill('한봄고등학교 ABC')
        assert page.locator('[data-example][aria-pressed=true]').count()==0
        assert 'A B C' in page.locator('#support').inner_text()
        page.locator('#size').press('End')
        assert page.locator('#sample').evaluate('t=>getComputedStyle(t).fontSize')=='136px'
        assert page.locator('#reference strong').evaluate('t=>getComputedStyle(t).fontSize')=='136px'
        sample.fill('제목 상업 시장 조선')
        assert sample.evaluate('t=>getComputedStyle(t).fontSize')=='136px'
        page.locator('#reset').click()
        assert kern.is_checked() and sample.evaluate('t=>getComputedStyle(t).fontKerning')=='normal'
        assert page.locator('#sample').input_value()=='한봄고등학교'
        assert page.locator('#reference').is_hidden()
        page.locator('summary').click()
        assert page.locator('.char-reference strong').inner_text()=='한봄고등학교'
        assert len(page.locator('#characters').text_content())==2350
        page.locator('#find').fill('한봄')
        assert set(page.locator('#characters').text_content())==set('한봄')
        page.locator('#find').fill('')
        page.locator('summary').click()
        page.locator('[data-open]').click()
        assert page.locator('#downloads [download]').count()==10
        assert page.locator('#downloads [download][href="Hanbom-Changes.pdf?v=0.700"]').is_visible()
        for link in page.locator('#downloads [download]').all():
            with page.expect_download() as event:
                link.click()
            assert event.value.path().read_bytes()==(public/urlsplit(link.get_attribute('href')).path).read_bytes()
        page.locator('#downloads .close').click()
        page.locator('a.brand').click()
        print('Passed layout and interactions at',width)
    browser.close()
    assert not errors,errors
