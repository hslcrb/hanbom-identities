'use strict';
const $ = selector => document.querySelector(selector);
const all = selector => Array.from(document.querySelectorAll(selector));

// Navigation follows the section currently crossing the header.
const menu = $('#menu');
function setOpen(open) {
  $('#nav').classList.toggle('open', open);
  menu.setAttribute('aria-expanded', String(open));
}
menu.addEventListener('click', () => setOpen(menu.getAttribute('aria-expanded') !== 'true'));
document.addEventListener('click', e => { if (!menu.contains(e.target)) setOpen(false); });
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    setOpen(false);
    menu.focus();
  }
});
const links = all('nav a');
const sections = links.map(a => $(a.hash));
function updateNav() {
  const index = sections.findLastIndex(section => section.getBoundingClientRect().top <= innerHeight * .28);
  links.forEach((a,i) => {
    if (i === index) a.setAttribute('aria-current', 'location');
    else a.removeAttribute('aria-current');
  });
}
addEventListener('scroll', updateNav, {passive:true});
updateNav();

// Keep the chosen scene in place until the visitor moves on.
const photos = all('.scenes img');
let slide = 0;
function move(step) {
  slide = (slide + step + photos.length) % photos.length;
  photos.forEach((img,i) => {
    img.classList.toggle('current', i === slide);
    img.setAttribute('aria-hidden', String(i !== slide));
  });
  $('#number').textContent = String(slide+1).padStart(2,'0');
  $('.track i').style.transform = 'translateX('+slide*100+'%)';
  $('#sceneStatus').textContent = (slide+1)+' / '+photos.length+' '+photos[slide].alt;
}
$('.prev').onclick = () => move(-1);
$('.next').onclick = () => move(1);
$('.hero').onkeydown = event => {
  if (event.key === 'ArrowRight') move(1);
  if (event.key === 'ArrowLeft') move(-1);
};
let touch;
$('.hero').addEventListener('touchstart',e => {
  touch = e.touches.length === 1 ? e.touches[0] : null;
}, {passive:true});
$('.hero').addEventListener('touchend',e => {
  if (!touch) return;
  const dx = e.changedTouches[0].clientX - touch.clientX;
  const dy = e.changedTouches[0].clientY - touch.clientY;
  if (Math.abs(dx)>50 && Math.abs(dx)>2*Math.abs(dy)) move(dx<0 ? 1 : -1);
  touch = null;
});

function select(button) {
  for (const sibling of button.parentNode.children) {
    sibling.setAttribute('aria-pressed', String(button === sibling));
  }
}
for (const option of all('.toggle button')) option.onclick = () => {
  select(option);
  $('.marks').dataset.mode = option.dataset.mode;
  $('#modeNote').hidden = option.dataset.mode === 'original';
};
for (const opener of all('[data-open]')) opener.onclick = () => $('#'+opener.dataset.open).showModal();
for (const dialog of all('dialog')) {
  dialog.querySelector('.close').onclick = () => dialog.close();
  dialog.addEventListener('click', e => {
    const box = dialog.getBoundingClientRect();
    if (e.target === dialog && (e.clientX < box.left || e.clientX > box.right ||
        e.clientY < box.top || e.clientY > box.bottom)) dialog.close();
  });
}
const viewer = $('#viewer'), frame = $('#preview'), target = $('#preview img');
function zoom() {
  const ratio = target.classList.contains('wide') ? 1979/539 : target.classList.contains('round') ? 1 : 442.64/539.14;
  target.style.width = Math.min(frame.clientWidth*.82,frame.clientHeight*ratio*.8) * $('#zoom').value/100+'px';
  frame.scrollLeft = (frame.scrollWidth-frame.clientWidth)/2;
  frame.scrollTop = (frame.scrollHeight-frame.clientHeight)/2;
}
for (const button of all('.marks .display')) button.onclick = () => {
  const logo = button.querySelector('img');
  viewer.dataset.mode = $('.marks').dataset.mode;
  $('#viewTitle').textContent = button.parentNode.querySelector('h3').textContent;
  $('#single').href = target.src = logo.src;
  target.className = logo.className;
  target.alt = logo.alt;
  $('#zoom').value = '100';
  viewer.showModal();
  zoom();
};
$('#zoom').oninput = zoom;
target.onload = zoom;
let toastTimer;
for (const swatch of all('[data-copy]')) swatch.onclick = async () => {
  const value = swatch.dataset.copy;
  try {
    await navigator.clipboard.writeText(value);
    $('#toast').textContent = value+' 복사 완료';
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => $('#toast').textContent = '', 2100);
  } catch {
    window.prompt('색상값을 복사하세요.',value);
  }
};

const text = $('#sample'), size = $('#size'), find = $('#find');
const reference = $('#reference'), compare = $('#compare'), kerning = $('#kerning');
const examples = all('[data-example]');
let repertoire = '';
const defaultSize = () => {
  // Keep the scale fixed while toggling kerning. A syllable takes 1 em, a space 0.33 em.
  const widths = text.value.normalize('NFC').split('\n').map(line =>
    [...line].reduce((n, ch) => n + (ch === ' ' ? 0.33 : 1), 0));
  // Keep short comparisons on one line. Longer sentences wrap at word boundaries.
  const line = Math.min(innerWidth < 860 ? 9 : 12, Math.max(6, ...widths) + 0.2);
  return Math.min(90,Math.floor((text.clientWidth-4)/line));
};
function updateSample() {
  for (const button of examples) {
    button.setAttribute('aria-pressed', String(text.value === button.dataset.example));
  }
  text.style.fontSize = size.value + 'px';
  $('#reference strong').style.fontSize = text.style.fontSize;
  $('output').textContent = size.value + 'px';
  text.style.height = 'auto';
  text.style.height = (text.scrollHeight+2)+'px';
  $('#length').textContent = text.value.length+' / 120';
  const other = [...new Set([...text.value.normalize('NFC')].filter(ch => ch.trim() && !repertoire.includes(ch)))];
  $('#support').textContent = !repertoire ? '한글 2,350자 지원' : other.length
    ? '다른 글꼴로 표시되는 문자 · '+other.slice(0,12).join(' ')+(other.length>12?' …':'')
    : '한봄체 0.700 · 한글 2,350자 지원';
}
function renderTable() {
  const query = find.value.normalize('NFC').trim();
  const matches = query ? [...repertoire].filter(char => query.includes(char)).join('') : repertoire;
  $('#characters').textContent = matches;
  $('#characters').scrollTop = 0;
  $('#resultCount').textContent = matches ? matches.length.toLocaleString('ko-KR')+'자' : '지원하는 글자가 없습니다';
}
for (const color of all('[data-color]')) color.onclick = () => {
  select(color);
  text.style.color = color.dataset.color;
};
let autoSize = true;
function fit() {
  if (autoSize) size.value = defaultSize();
  updateSample();
  if (viewer.open) zoom();
}
$('#reset').onclick = () => {
  autoSize = true;
  compare.checked = false;
  kerning.checked = true;
  reference.hidden = true;
  text.value = text.defaultValue;
  $('.swatches button').click();
  fit();
};
compare.onchange = () => {
  reference.hidden = !compare.checked;
  fit();
};
kerning.onchange = updateSample;
size.oninput = () => { autoSize = false; updateSample(); };
for (const button of examples) button.onclick = () => {
  text.value = button.dataset.example;
  text.scrollTop = 0;
  fit();
};
text.oninput = fit;
find.oninput = renderTable;
$('#repertoire').ontoggle = renderTable;
addEventListener('resize',() => { updateNav(); fit(); });
fit();
document.fonts.ready.then(fit);
fetch('characters.txt').then(res => {
  if (!res.ok) throw Error();
  return res.text();
}).then(chars => {
  repertoire = chars.trim();
  updateSample();
  renderTable();
}).catch(() => { $('#resultCount').textContent = '글자표를 불러오지 못했습니다'; });
