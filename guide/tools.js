'use strict';
const $ = selector => document.querySelector(selector);
const all = selector => Array.from(document.querySelectorAll(selector));
const make = tag => document.createElement(tag);
const key = 'dawn.study.v2';
const days = all('[data-day]');
let errors = [0,0,0,0];
function unavailable(){
  $('#privacy').textContent = '현재 브라우저에서는 기록을 저장할 수 없습니다. 창을 닫기 전에 따로 기록해 주세요.';
}
try {
  const saved = JSON.parse(localStorage.getItem(key));
  if (saved) {
    days.forEach((day,i) => day.checked = saved.days?.[i] === true);
    errors = errors.map((_,i) => Number.isSafeInteger(saved.errors?.[i]) && saved.errors[i]>=0 ? saved.errors[i] : 0);
  }
} catch { unavailable(); }
function save(){
  try { localStorage.setItem(key, JSON.stringify({days:days.map(d=>d.checked),errors})); }
  catch { unavailable(); }
}
function progress(){
  const total = days.filter(d=>d.checked).length;
  const next = days.find(d=>!d.checked);
  $('#total').value = total;
  $('#count').textContent = total+' / 60일　'+Math.round(total*100/60)+'%';
  $('#next').replaceChildren();
  $('#done').disabled = !next;
  if (!next) {
    $('#next').innerHTML = '60일을 마쳤어요. <a href="#p100">첫날과 비교하기</a>';
    return;
  }
  const link = make('a');
  link.href = '#day'+next.dataset.day;
  link.textContent = next.nextElementSibling.textContent;
  $('#next').append(link);
  $('#done').onclick = () => { next.checked=true; save(); progress(); };
}
days.forEach(day => day.onchange = () => { save(); progress(); });
progress();
$('#jump').onsubmit = e => {
  e.preventDefault();
  location.hash = 'p'+Number($('#jump input').value);
};

const questions = [
  ['의자를 놓은 날은?', '화요일','수요일',0,'수요일은 자리가 다 찬 것을 관찰한 날이다.'],
  ['독서량도 늘었을까?', '늘었다','알 수 없다',1,'읽은 양을 잰 기록은 없다.'],
  ['−3과 −1 중 더 큰 수는?', '−3','−1',1,'수직선에서 오른쪽에 있는 −1이다.'],
  ['2에서 왼쪽으로 다섯 칸 가면?', '−3','7',0,'왼쪽으로 가면 2에서 5를 뺀다.'],
  ['친구들의 이동 방법은?', '걷기','자전거',1,'ride bikes는 자전거를 탄다는 뜻이다.'],
  ['Mina and Jun ___ together.', 'walk','walks',0,'두 명이므로 walk를 쓴다.']
];
questions.forEach(([q,a,b]) => {
  const label = make('label'), select = make('select');
  select.add(new Option('선택',''));
  select.add(new Option(a,'0'));
  select.add(new Option(b,'1'));
  select.required = true;
  label.append(q,select);
  $('#quiz button').before(label);
});
$('#quiz').onchange = () => $('#feedback').replaceChildren();
$('#quiz').onsubmit = e => {
  e.preventDefault();
  const result = $('#feedback');
  result.replaceChildren();
  const fields = all('#quiz select');
  ['국어','수학','영어'].forEach((subject,i) => {
    const misses = [2*i,2*i+1].filter(j=>Number(fields[j].value)!==questions[j][3]);
    const p = make('p'), link = make('a');
    link.href = '#p'+(i+6);
    link.textContent = subject+' '+(2-misses.length)+'/2　'+(i+6)+'쪽';
    p.append(link,'　',misses.length ? misses.map(j=>questions[j][4]).join(' ') : '이유도 설명해 보자.');
    result.append(p);
  });
};
const fields = [[95,100,30],[95,100,30],[32,40,40]].map((values,i) => {
  const title = make('span');
  title.textContent = ['지필 1','지필 2','수행'][i];
  $('#scores').append(title);
  return values.map((v,j) => {
    const el = make('input');
    el.type='number'; el.step='any'; el.min=0; el.value=v;
    el.setAttribute('aria-label',title.textContent+' '+['점수','만점','비율'][j]);
    $('#scores').append(el);
    return el;
  });
});
function grade(){
  const data = fields.map(row=>row.map(el=>el.valueAsNumber));
  if(data.some(([score,max,w])=>![score,max,w].every(Number.isFinite)||score<0||score>max||max<=0||w<0||w>100))
    return '점수는 0부터 만점까지, 만점은 0보다 크게, 비율은 0~100으로 입력하자.';
  if(Math.abs(data.reduce((s,row)=>s+row[2],0)-100)>1e-7) return '반영 비율의 합을 100%로 맞춰 보자.';
  const sums=data.map(([score,max,w])=>score/max*w);
  const round = n=>Number(n.toFixed(2));
  return '환산 점수 '+round(sums.reduce((s,v)=>s+v,0))+' / 100점　(영역별 '+sums.map(round).join(', ')+', 소수 둘째 자리까지 표시)';
}
$('#scores').oninput = () => $('#grade').textContent = grade();
$('#scores').oninput();

const names = ['개념','조건','계산','표현'];
const hints = ['개념을 내 말과 예시 하나로 설명하자.','문제에서 주어진 조건에 먼저 표시하자.','부호를 소리 내어 읽고 역산하자.','단위와 결론을 모두 썼는지 확인하자.'];
function chart(){
  const total = errors.reduce((a,b)=>a+b,0);
  all('#errorlist .row').forEach((row,i)=>{
    row.querySelector('span').textContent = names[i]+' '+errors[i]+'건';
    row.querySelector('progress').max = total || 1;
    row.querySelector('progress').value = errors[i];
    row.querySelector('button').disabled = !errors[i];
  });
  $('#tip').textContent=total ? '총 '+total+'건　'+hints.filter((h,i)=>errors[i]===Math.max(...errors)).join(' ') : '기록을 더하면 가장 자주 틀린 원인에 맞는 연습법이 보인다.';
}
names.forEach((name,i)=>{
  const row = make('div');
  row.className = 'row';
  row.innerHTML='<span></span><progress aria-label="'+name+' 비중"></progress>';
  [-1,1].forEach(step=>{
    const b=make('button');
    b.textContent=step>0?'+':'−';
    b.setAttribute('aria-label',name+(step>0?' 추가':' 빼기'));
    b.onclick=()=>{ errors[i]=Math.max(0,errors[i]+step); save(); chart(); };
    row.append(b);
  });
  $('#errorlist').append(row);
});
chart();
$('#reset').onclick=()=>{
  if(!confirm('이 브라우저에 저장한 60일 미션과 오답 기록을 모두 지울까요?')) return;
  days.forEach(d=>d.checked=false);
  errors.fill(0);
  try { localStorage.removeItem(key); } catch { unavailable(); }
  progress(); chart();
};
all('.cards').forEach(card=>{
  const link = make('a');
  link.textContent=card.querySelector('h2').textContent;
  link.href='#'+card.id;
  $('#topics').append(link,make('br'));
});
let timer;
all('.prompt button, .practice button').forEach(b=>b.onclick=async()=>{
  const prompt=b.previousElementSibling;
  try {
    await navigator.clipboard.writeText(prompt.textContent);
    $('#notice').textContent='질문을 복사했어요.';
  } catch {
    const range=document.createRange();
    range.selectNodeContents(prompt);
    getSelection().removeAllRanges();
    getSelection().addRange(range);
    $('#notice').textContent='선택된 문장을 직접 복사해 주세요.';
  }
  clearTimeout(timer);
  timer=setTimeout(()=>$('#notice').textContent='',3000);
});

const reason = $('.reason');
reason.open = false;
let wasOpen = false;
window.addEventListener('beforeprint', () => { wasOpen = reason.open; reason.open = true; });
window.addEventListener('afterprint', () => { reason.open = wasOpen; });
const feedback = [
  '두 반의 전체 인원도 같을까? 참여한 수를 각 반 인원으로 나눠 보자.',
  '맞아! 인원과 비율을 구별했어. 두 비율을 직접 구한 뒤 풀이와 비교해 봐.',
  '먼저 12명과 8명의 차이를 구해 봐. 첫 문장은 무엇을 비교했을까?'
];
const choices = all('#judge button');
choices.forEach((button,i) => button.onclick = () => {
  choices.forEach(b => b.setAttribute('aria-pressed', String(b === button)));
  $('#judge output').textContent = feedback[i];
});
