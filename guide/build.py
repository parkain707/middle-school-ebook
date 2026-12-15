"""Build the self-contained reader from the lesson, task and prompt tables."""
from pathlib import Path
from html import escape as h
import re
from art import figure

DIR = Path(__file__).resolve().parent
ROOT = DIR.parent
TITLE = '꿈을 여는 공부의 새벽'
URL = 'https://parkain707.github.io/middle-school-ebook/'
CHAPTERS = [
    (3, '첫 수업을 준비하는 열쇠', '시간표와 세 과목 출발점', '#00736b'),
    (11, '수행평가의 모든 과정', '기준표 읽기부터 피드백까지', '#ae4a21'),
    (26, '과목별 공부 실험실', '글, 식, 그래프와 실험', '#225a9b'),
    (51, 'AI와 함께, 다시 혼자', '힌트 요청과 사실 확인', '#6a4997'),
    (66, '내 공부를 관찰하는 법', '회상 연습과 오답 분석', '#00736b'),
    (76, '입학 후 첫 100일', '교실, 관계, 첫 평가', '#ae4a21'),
    (86, '60일 실천 노트', '하루 한 가지, 다섯 날씩', '#225a9b'),
    (101, '과목별 AI 프롬프트', '14과목 실전 대화와 판단 연습', '#225a9b'),
    (117, '짧은 AI 질문 45', '주제별로 골라 쓰는 연습 문장', '#6a4997'),
    (126, '참고 자료', '원문과 출처 확인', '#00736b'),
]


def read(name):
    return (DIR / name).read_text(encoding='utf-8')


def rows(name):
    return [line.split('|') for line in read(name+'.txt').splitlines() if line.strip()]


def save(name, content):
    (ROOT / name).write_text(content.strip()+'\n', encoding='utf-8', newline='\n')


sources = {k:(title,url) for k,title,url in rows('sources')}
pages = []


def cite(key):
    label, url = sources[key]
    return f'<a href="{h(url)}" target="_blank" rel="noopener noreferrer">{h(label)} ↗</a>'


def page(n, title, body, cls=''):
    assert n == len(pages)+1, n
    order = max((j for j, item in enumerate(CHAPTERS) if item[0] <= n), default=-1)
    _, chapter, _, color = CHAPTERS[order]
    if n == 2:
        chapter, color = '이 책을 읽는 길', '#00736b'
    pages.append(f"""<article id="p{n}" class="paper {cls}" style="--accent:{color}">
    <header><a href="#p2">{order+1:02}　{chapter}</a><span>예비 중1　 /　 2027</span></header>
    <h2>{h(title)}</h2>{body}
    <footer><a href="#p1">{TITLE}　2.0</a><b>{n:03}</b></footer></article>""")


pages.append(f"""<article class="paper cover" id="p1">
<div class="edition"><span>2027학년도　예비 중1</span><span>학습 가이드 + 실천 노트</span></div>
<h1>꿈을 여는<br>공부의 새벽 <em>2.0</em></h1>
<p>첫 수업부터 첫 평가까지, 혼자 공부하는 힘을 기르는 60일</p>
{read('cover.svg')}<div class="credit">6학년 3반 담임 선생님　 지음</div></article>""")
toc = ''
for j, (n, title, desc, color) in enumerate(CHAPTERS):
    toc += f'<a style="--accent:{color}" href="#p{n}"><strong>{j+1:02}</strong><b>{title}</b><small>{desc}</small><b>{n}</b></a>'
page(2, '어디부터 시작할까?', f"""<p>6~8쪽에서 내 출발점을 찾자. AI와 공부할 때는 내 생각을 먼저 적고, 다른 관점을 들은 뒤 근거를 따져 내 말로 설명하자.</p>
<nav class="toc">{toc}</nav>
<aside>먼저 손으로 풀고 아래의 예시와 비교하자. 점수와 실험값은 연습용이다. 학교의 최신 안내를 우선하고, 126쪽에서 근거 자료를 확인하자.</aside>""")


def lesson(n, title, opening, visual, explanation, task, answer, src=''):
    note = f'<small class="source">참고　{cite(src)}</small>' if src else ''
    page(n, title, f"""<p>{h(opening)}</p><figure>{figure(visual)}</figure>
    <p>{h(explanation)}</p><section class="activity"><b>직접 해 보기</b><p>{h(task)}</p>
    <div class="rule"></div></section>
    <div class="answer"><b>풀이와 생각거리</b><p>{h(answer)}</p></div>{note}""")


for file, first, count in [('01',3,8),('02',11,15),('03',26,25),('04',51,15),('05',66,20)]:
    entries = rows(file)
    assert len(entries) == count
    if file == '01':
        entries.append(entries.pop(2))  # Keep the diagnostic together on pages 6–9.
    for i, fields in enumerate(entries, first):
        lesson(i, *fields)
    if file == '05':
        for group, (focus, *tasks) in enumerate(rows('plan')):
            assert len(tasks) == 5
            start = group*5+1
            body = f'<p>하루 한 칸씩 해 보자. 마치면 체크하고, 빈 줄에는 기억하고 싶은 말이나 다시 시도할 일을 적자.</p>'
            for d, task in enumerate(tasks, start):
                task = re.sub(r'^(\d+)쪽', r'<a href="#p\1">\1쪽</a>',h(task))
                body += f"""<label class="task" id="day{d}"><input type="checkbox" data-day="{d}">
                <span><b>{d:02}일</b>　{task}</span></label>"""
            page(group+86,f'{start:02}–{start+4:02}일　{focus}',body,'planner')
        sheets = [
            ('오늘의 실험 한 장', '37일차의 예를 보며 오늘 할 일을 작게 나눠 보자. 필요하면 이 쪽만 여러 장 인쇄해서 쓴다.',
             ['날짜와 장소 / 저녁 식사 뒤, 책상에서 15분','한 가지 목표 / 등식의 균형 설명하기','교과서를 덮고 풀 문제 / 2x + 3 = 15','확인할 증거 / 구한 수를 원래 식에 넣어 보기','다음 날 첫 행동 / 상자 수를 바꿔 풀기']),
            ('처음 틀린 줄을 찾는 노트','마지막 답이 틀렸다면 위로 거슬러 올라가자. 내 생각이 처음 달라진 줄을 찾고, 그 줄만 고쳐서 다시 시작한다.',
             ['날짜와 문제 / 수학 31쪽, 기온의 변화','처음 어긋난 줄 / 1 − (−3)을 1 − 3으로 썼다','원인 / 괄호 속 음수의 부호를 놓쳤다','바꿀 행동 / 수직선에 시작과 끝을 먼저 찍는다','재도전 / −4도에서 +2도가 되면 몇 도 올랐을까?']),
            ('60일 뒤, 첫날의 나와 만나기','처음 만든 노트와 오늘의 노트를 나란히 놓자. 매일 채웠는지와 별개로, 혼자 할 수 있게 된 일을 찾아보자.',
             ['첫날 혼자 하기 어려웠던 일','오늘 도움 없이 다시 풀어 본 한 문제','달라진 풀이를 보여 주는 문장이나 그림','아직 도움이 필요한 곳과 도움을 구할 사람','다음 7일 동안 한 번 더 할 행동과 확인할 날짜'])]
        for n,(title,intro,lines) in enumerate(sheets,98):
            page(n,title,f'<p>{intro}</p>'+''.join(f'<section class="worksheet"><b>{i:02}　{k}</b><div class="rule"></div></section>' for i,k in enumerate(lines,1)))

subjects = read('subjects.txt').strip().split('\n\n')
assert len(subjects) == 14
links = ''
for n, block in enumerate(subjects, 103):
    name = block.split('|')[0]
    links += f'<a href="#p{n}">{h(name)} <b>{n}</b></a>'

page(101, '오늘은 어떤 과목을 연습할까?', f"""
<p>프롬프트는 AI에 건네는 요청문이다. 한 가지를 골라 [ ] 안의 예시를 그대로 쓰거나 네가 만든 예로 바꿔 보자.</p>
<nav class="subjects" aria-label="과목별 프롬프트">{links}</nav>
<div class="dialogue"><b>예시 대화　/　수학</b>
<p><strong>나</strong>　2x + 3 = 15에서 x는 9 같아. 검산할 질문만 해 줘.</p>
<p><strong>AI</strong>　x 자리에 9를 넣으면 왼쪽도 15가 될까?</p>
<p><strong>나</strong>　21이네! 양쪽에서 3을 빼면 2x가 12라서 x는 6이야. 2 × 6 + 3 = 15로 확인했어.</p></div>
<aside>이용 연령과 학교 규칙을 확인하자. 개인정보와 실제 평가 문제는 넣지 말자. AI를 쓸 수 없다면 짝과 연습하자. <a href="#p52">52쪽</a></aside>
<a href="#p102">다음 연습　/　AI가 자신 있게 틀렸다면? →</a>""")

page(102, 'AI의 설명, 어디까지 믿을까?', f"""
<p>두 반의 가상 독서 모임 자료다. 먼저 어느 반의 참여율이 더 높은지 예상하고, 그 이유를 종이에 적자.</p>
<figure>{figure('pair/가 반·20명 중 8명 참여/나 반·40명 중 12명 참여')}</figure>
<div class="dialogue"><b>AI가 쓴 가상의 답변</b><p>“나 반이 4명 더 참여했어. 그래서 참여율도 나 반이 더 높아.”</p></div>
<section id="judge"><b>어디까지 동의할까?</b>
<div class="choices screen"><button>두 문장 모두</button><button>첫 문장만</button><button>둘 다 틀림</button></div>
<p class="print-only">① 두 문장 모두　　② 첫 문장만　　③ 둘 다 틀림</p>
<output aria-live="polite"></output></section>
<details class="reason" open><summary>직접 계산한 뒤 풀이 확인하기</summary>
<p>② 첫 문장만 맞다. 12 − 8 = 4명이지만 가 반은 8 ÷ 20 = 40%, 나 반은 12 ÷ 40 = 30%다. 전체 인원이 다르면 참여자 수만으로 참여율을 판단할 수 없다.</p></details>
<aside><b>화면을 덮고 다시 도전</b>　나 반이 40명 중 16명이라면? 참여율을 다시 계산하고, 처음과 비교해 판단이 달라진 이유를 말해 보자. <a href="#p101">과목 선택</a></aside>""")

for n, block in enumerate(subjects, 103):
    intro, *cards = block.splitlines()
    name, follow, check = intro.split('|')
    assert len(cards) == 4
    body = '<a class="back" href="#p101">← 과목 선택　/　[ ] 안은 바꿔 써도 좋아요</a>'
    for line in cards + ['이어서 묻기|'+follow]:
        title, prompt = line.split('|')
        body += f"""<section class="practice"><h3>{h(title)}</h3><p>{h(prompt)}</p>
        <button class="screen" aria-label="{h(name)} {h(title)} 복사">복사</button></section>"""
    body += f'<aside><b>혼자 확인</b>　{h(check)}</aside>'
    page(n, name+'　/　AI와 연습하기', body, 'subject')


for group,(theme,*prompts) in enumerate(rows('prompts')):
    assert len(prompts)==5
    body = '<p>연습용으로 한 문장씩 골라 쓰자. 도구의 연령 조건과 학교의 허용 범위를 먼저 확인하고, 개인정보와 실제 평가 문제는 입력하지 않는다.</p>'
    for i, prompt in enumerate(prompts,group*5+1):
        body += f'<div class="prompt"><b>{i:02}</b><span>{h(prompt)}</span><button class="screen" aria-label="{i}번 질문 복사">복사</button></div>'
    page(117+group, theme, body,'cards')

page(126,'원문으로 돌아가는 길','<p>2026년 12월 기준으로 살펴본 자료다. 제목을 누르면 원문이나 안내가 열린다. 교육청 지침은 해당 지역과 학년도를 먼저 확인하자.</p><ol class="refs">'+''.join(f'<li>{cite(k)}</li>' for k in sources)+f'</ol><aside>6학년 3반 교실 연구소　·　무료 배포판　2.0<br><a href="{URL}">{URL}</a></aside>')
assert len(pages)==126
doc = f"""<!doctype html>
<html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE} 2.0 | 예비 중1 무료 전자책</title>
<meta name="description" content="국영수 진단부터 수행평가, AI 활용, 60일 미션까지. 무료로 읽고 PDF로 저장하는 {len(pages)}쪽 중학교 준비 가이드.">
<style>{read('style.css')}</style>
<body>{read('tools.html').format(page_count=len(pages))}<main>{''.join(pages)}</main>
<script>{read('tools.js')}</script></body></html>"""
save('index.html',doc)
for name, section in [('landing_page',''),('ebook_60p_expanded','#p1'),('ebook_final_reader','#p1')]:
    target = './index.html'+section
    save(name+'.html',f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>{TITLE}</title><meta http-equiv="refresh" content="0;url={target}"><a href="{target}">무료 전자책 읽기</a></html>')
save('embed_widget.html',f"""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{TITLE}</title>
<style>body{{margin:0;background:#102e45;color:white;font:16px/1.7 sans-serif;padding:20px}}a{{color:#ffcf78}}strong{{font-size:22px}}</style>
2027 예비 중1 · {len(pages)}쪽<br><strong>{TITLE} 2.0</strong><br><a target="_blank" rel="noopener" href="./index.html">무료로 읽기 ↗</a>　<a href="./ebook_final.pdf" target="_blank" rel="noopener">PDF 열기 ↗</a></html>""")
