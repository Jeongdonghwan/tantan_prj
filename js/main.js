// 발주처 정보가 오면 여기만 채운다. 비어 있으면 해당 버튼은 견적 신청 폼으로 이동한다.
const CONFIG = {
  tel: '',      // 예) '010-1234-5678'
  kakao: '',    // 예) 'https://pf.kakao.com/_xxxx/chat'
  insta: '',    // 예) 'https://www.instagram.com/...'
  blog: '',     // 예) 'https://blog.naver.com/...'
  api: '',      // 통합 상담 어드민 접수 주소 예) 'https://<어드민 도메인>/api/v1/inquiries'
  siteKey: '',  // 어드민 > 설정 > 사이트에서 발급한 공개키
};

document.documentElement.classList.add('js');

for (const a of document.querySelectorAll('[data-link]')) {
  const v = CONFIG[a.dataset.link];
  if (!v) continue;
  a.href = a.dataset.link === 'tel' ? 'tel:' + v.replace(/[^\d+]/g, '') : v;
  if (a.dataset.link !== 'tel') { a.target = '_blank'; a.rel = 'noopener'; }
  if ('text' in a.dataset) { a.textContent = v; a.closest('[data-contact]').hidden = false; }
}

// 히어로 글자 타이핑
const t = document.querySelector('[data-type]');
if (t) {
  const word = t.dataset.type;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) t.textContent = word;
  else [...word].forEach((_, i) => setTimeout(() => { t.textContent = word.slice(0, i + 1); }, 500 + i * 220));
}

// 스크롤 등장
const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: 0.12 });
document.querySelectorAll('[data-reveal]').forEach((el) => io.observe(el));

// FAQ 는 하나만 열림
document.querySelectorAll('.faq details').forEach((d) => d.addEventListener('toggle', () => {
  if (d.open) document.querySelectorAll('.faq details[open]').forEach((o) => { if (o !== d) o.open = false; });
}));

// 견적 신청 → 통합 상담 어드민 (name·phone·region·inquiry_type·message·privacy_agreed)
const form = document.getElementById('estimate-form');
const msg = form.querySelector('.form-msg');
const say = (text, err) => { msg.textContent = text; msg.classList.toggle('err', !!err); };
const ERRORS = { name_invalid: '성함을 확인해 주세요.', phone_invalid: '연락처를 확인해 주세요.', privacy_required: '개인정보 수집 및 이용에 동의해 주세요.' };

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  if (!form.reportValidity()) return;
  const f = new FormData(form);
  const line = (label, v) => (v ? `${label}: ${v}\n` : '');
  const body = {
    site_key: CONFIG.siteKey,
    name: f.get('name').trim(),
    phone: f.get('phone').trim(),
    region: f.get('region').trim(),
    inquiry_type: '시공 견적',
    privacy_agreed: true,
    website: f.get('website'),
    landing_url: location.href,
    referrer: document.referrer,
    message: (line('아파트명·평형', f.get('apt')) + line('희망 시공 공간', f.getAll('space').join(', ')) + line('희망 사이즈', f.get('size'))
      + line('희망 컬러', f.get('color')) + line('희망 시공 일정', f.get('date')) + line('기타 문의', f.get('memo'))).trim(),
  };
  if (!CONFIG.api) return say('접수 시스템 연결 전입니다. (CONFIG.api 설정 필요)', true);
  const btn = form.querySelector('button');
  btn.disabled = true;
  try {
    const r = await fetch(CONFIG.api, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || !j.ok) throw new Error(ERRORS[j.error] || '접수하지 못했습니다. 잠시 후 다시 시도해 주세요.');
    form.reset();
    say('신청이 접수되었습니다. 담당자가 확인 후 연락드리겠습니다.');
  } catch (err) {
    say(err.message.startsWith('Failed') ? '접수하지 못했습니다. 잠시 후 다시 시도해 주세요.' : err.message, true);
  } finally {
    btn.disabled = false;
  }
});
