'use strict';
const $ = selector => document.querySelector(selector);
const originals = [...document.querySelectorAll('.originals button')];
const examples = [...document.querySelectorAll('.end-examples button')];
const [source, sample] = document.querySelectorAll('.character text');
const query = $('#query'), size = $('#size'), ends = $('#ends');
let letters, index, reference, pendingLink, measurements, showEnds = ends.checked;

// Measurements use the same viewBox as the font. The guides sit behind the ink
// so even a stem between the two feet (as in 소) stays unobscured.
function markEnds(ch) {
  const pairs = measurements[ch] || [];
  ends.disabled = !pairs.length;
  ends.checked = showEnds && !ends.disabled;
  for (const button of examples) button.setAttribute('aria-pressed', String(ch === button.textContent));
  $('#end-lines').replaceChildren(...pairs.map(([left, right, bottom, width, bar]) => {
    const top = bar === undefined ? bottom - 2.5 * width : bar - 25;
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', `M${left} ${top}V${bottom+40} M${right} ${top}V${bottom+40} M${left-20} ${bottom}H${right+20}`);
    return path;
  }));
}

// Keep both glyphs on the same 1,000-unit square, with the font baseline at 880.
function resize() {
  const available = Math.max(innerHeight * .4, innerHeight - 475);
  const limit = Math.floor(Math.min($('figure').clientWidth - 16, available, 500));
  const pixels = Math.round(limit * size.value / 100) + 'px';
  $('.specimens').style.setProperty('--extent', limit + 'px');
  $('.specimens').style.setProperty('--size', pixels);
  $('output').textContent = pixels;
  size.setAttribute('aria-valuetext', pixels);
}

function show(i, ref, repeating = false) {
  if (i < 0 || i >= letters.length) return;
  index = i;
  reference = ref;
  const ch = letters[i];
  for (const button of originals) button.setAttribute('aria-pressed', String(button.textContent === ref));
  source.textContent = $('#original').textContent = ref;
  sample.textContent = $('#letter').textContent = ch;
  markEnds(ch);
  $('#code').textContent = 'U+' + ch.codePointAt(0).toString(16).toUpperCase();
  $('#position').textContent = (i + 1).toLocaleString('ko-KR');
  $('#announcement').textContent = '원본 ' + ref + ', 한봄체 ' + ch + ', ';
  $('#previous').disabled = !i;
  $('#next').disabled = i === letters.length - 1;
  $('#previous span').textContent = letters[i-1] || '';
  $('#next span').textContent = letters[i+1] || '';
  $('#feedback').textContent = '';
  // A held arrow key can exceed the browser's history update limit.
  clearTimeout(pendingLink);
  const updateLink = () => history.replaceState(null, '', '#' + ch + '/' + ref);
  if (repeating) pendingLink = setTimeout(updateLink, 160);
  else updateLink();
}

function openLink() {
  let hash = '';
  try { hash = decodeURIComponent(location.hash.slice(1)).normalize('NFC'); } catch {}
  const [ch, ref] = hash.split('/');
  const position = ch.length === 1 ? letters.indexOf(ch) : -1;
  show(Math.max(0, position), originals.some(b => b.textContent === ref) ? ref : '한');
  if (position < 0 && hash) $('#feedback').textContent = '주소에 있는 글자를 찾지 못해 첫 글자를 표시했습니다.';
}

function start(chars, guides) {
  letters = chars;
  measurements = guides || {};
  if (!guides) $('#end-hint').textContent = '획 끝선을 불러오지 못했습니다.';
  $('#notice').hidden = true;
  $('#inspection').hidden = false;
  openLink();
  resize();
  size.oninput = resize;
  ends.onchange = () => { showEnds = ends.checked; };
  addEventListener('resize', resize);
  addEventListener('hashchange', openLink);
  for (const button of originals) button.onclick = () => show(index, button.textContent);
  for (const button of examples) button.onclick = () => show(letters.indexOf(button.textContent), reference);
  $('#previous').onclick = () => show(index - 1, reference);
  $('#next').onclick = () => show(index + 1, reference);
  addEventListener('keydown', event => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey || event.isComposing ||
        event.target === query || event.target === size) return;
    if (event.key !== 'ArrowRight' && event.key !== 'ArrowLeft') return;
    event.preventDefault();
    show(index + (event.key === 'ArrowRight' ? 1 : -1), reference, event.repeat);
  });
  $('#jump').onsubmit = event => {
    event.preventDefault();
    const value = query.value.trim().normalize('NFC');
    const i = /^\d+$/.test(value) ? Number(value) - 1 : value.length === 1 ? letters.indexOf(value) : -1;
    if (i < 0 || i >= letters.length) {
      $('#feedback').textContent = '한봄체에 있는 글자 하나 또는 1부터 2350까지의 번호를 입력해 주세요.';
      query.select();
      return;
    }
    query.value = '';
    query.blur();
    show(i, reference);
  };
}

Promise.all([
  fetch('characters.txt').then(r => r.ok ? r.text() : ''),
  document.fonts.load('32px Hanbom', '한봄고등학교'),
  fetch('guides.json?v=0.600').then(r => r.ok ? r.json() : null).catch(() => null),
]).then(([text, fonts, guides]) => {
  if (text.trim().length !== 2350 || !fonts.length) throw Error();
  start(text.trim(), guides);
}).catch(() => { $('#notice').textContent = '글자표를 불러오지 못했습니다. 새로고침해 주세요.'; });
