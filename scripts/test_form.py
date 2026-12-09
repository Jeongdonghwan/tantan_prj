"""견적 폼 동작 확인.  미리보기 서버(cd out && python -I -m http.server 8000)를 켠 뒤:  python -I scripts/test_form.py
접수 API 는 가짜로 응답시킨다(실제 어드민 호출 없음)."""
import json, re
from playwright.sync_api import sync_playwright

URL, API = 'http://localhost:8000/', 'https://admin.test/api/v1/inquiries'

def run(page, configured, reply=None):
    sent = []
    def api(route):
        sent.append(json.loads(route.request.post_data)); route.fulfill(status=reply[0], json=reply[1], headers={'Access-Control-Allow-Origin': '*'})
    def js(route):
        body = route.fetch().text()
        if configured: body = body.replace("api: ''", f"api: '{API}'").replace("siteKey: ''", "siteKey: 'pk_test'")
        route.fulfill(body=body, content_type='text/javascript')
    page.route('**/js/main.js', js); page.route(API, api)
    page.goto(URL)
    return sent

with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    # 1) 빈 폼은 보내지 않는다
    pg = b.new_page(); sent = run(pg, True, (201, {'ok': True, 'id': 1}))
    pg.click('#estimate-form button'); pg.wait_for_timeout(300)
    assert sent == [], '빈 폼이 전송됨'
    # 2) 채워서 보내면 어드민 항목 이름으로 전송되고 완료 문구가 뜬다
    pg.fill('[name=name]', '홍길동'); pg.fill('[name=phone]', '010-1234-5678'); pg.fill('[name=region]', '서울 강서구')
    pg.fill('[name=apt]', '가나아파트 32평'); pg.check('[name=space][value=거실]'); pg.check('[name=space][value=주방]')
    pg.check('[name=size][value="탄탄 800"]'); pg.check('[name=color][value=프렌치바닐라]'); pg.fill('[name=memo]', '주말 희망')
    pg.check('[name=privacy_agreed]'); pg.click('#estimate-form button')
    pg.wait_for_function("document.querySelector('.form-msg').textContent.includes('접수되었습니다')")
    d = sent[0]
    assert d['name'] == '홍길동' and d['phone'] == '010-1234-5678' and d['region'] == '서울 강서구', d
    assert d['privacy_agreed'] is True and d['site_key'] == 'pk_test' and d['inquiry_type'] == '시공 견적' and d['website'] == '', d
    for part in ('가나아파트 32평', '거실, 주방', '탄탄 800', '프렌치바닐라', '주말 희망'): assert part in d['message'], d['message']
    assert pg.input_value('[name=name]') == '', '전송 뒤 폼이 비워지지 않음'
    # 3) 어드민이 거절하면 사유를 보여준다
    pg = b.new_page(); run(pg, True, (400, {'ok': False, 'error': 'phone_invalid'}))
    pg.fill('[name=name]', '홍길동'); pg.fill('[name=phone]', '010-1234-5678'); pg.check('[name=privacy_agreed]'); pg.click('#estimate-form button')
    pg.wait_for_function("document.querySelector('.form-msg.err')?.textContent.includes('연락처')")
    # 4) 연결 전에는 보내지 않고 안내한다
    pg = b.new_page(); sent = run(pg, False)
    pg.fill('[name=name]', '홍길동'); pg.fill('[name=phone]', '01012345678'); pg.check('[name=privacy_agreed]'); pg.click('#estimate-form button')
    pg.wait_for_function("document.querySelector('.form-msg.err')?.textContent.includes('연결 전')")
    assert sent == []
    # 5) FAQ 는 하나만 열리고, 평형 탭이 표를 바꾼다
    pg.click('.faq details:nth-of-type(3) summary'); pg.wait_for_timeout(200)
    assert pg.locator('.faq details[open]').count() == 1
    pg.click('label[for=py40]'); assert pg.locator('.panes table:visible').inner_text().startswith('40평대')
    errs = []; pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.reload(); pg.wait_for_timeout(500)
    assert not errs, errs
    b.close()
print('폼·FAQ·탭 확인 통과')
