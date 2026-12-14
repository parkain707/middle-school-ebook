"""Vector plates for screen and print. All drawing coordinates are local."""
from html import escape

ink, jade, gold, red, pale = '#142e46', '#007970', '#f6b54f', '#d54d2b', '#c6ded7'


def rect(x, y, w, h, color, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'


def dot(x, y, r=7, c=jade):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'


def lab(x, y, s, color=ink, size=17):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="middle" font-weight="700">{s}</text>'


def path(d, c=ink, w=2, dash='none', fill='none'):
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}" fill="{fill}"/>'


def plate(desc, body):
    return f'<svg role="img" aria-label="{desc}" viewBox="0 0 520 160">{body}</svg>'


def figure(spec):
    kind, *items = spec.split('/')
    if items:
        parts = [escape(v).partition('·') for v in items]
        if kind == 'bar':
            top = max(int(n) for _, _, n in parts)
            return ''.join(f'<div class="bar"><b>{k}</b><i style="width:{100*int(v)/top:.2f}%"></i><strong>{v}</strong></div>' for k, _, v in parts)
        if kind != 'line':
            assert kind in ('flow', 'time', 'grid', 'pair', 'steps')
            return f'<div class="diagram {kind}">' + ''.join(
                f'<div><b>{k}</b>{f"<span>{v}</span>" if v else ""}</div>' for k, _, v in parts) + '</div>'
        a, b = map(int, items)
        x, t = 260+46*a, 260+46*b
        s = path('M16 91H504')
        for i in range(-5, 6):
            u = 260+46*i
            s += path(f'M{u} 84v14') + lab(u, 123, i, red if i in (a,b) else ink)
        s += dot(x,91) + dot(t,91,7,red) + path(f'M{x} 81V53H{t}v25m-7 -8l7 8 7 -8',red,3)
        return plate(f'{a}에서 {b}까지 오른쪽으로 {b-a}칸', s+lab((x+t)/2,39,f'+{b-a}',red,22))
    if kind == 'score':
        s = ''
        for i, (a,b,total) in enumerate([(57,32,89),(51.6,40,91.6)]):
            y = 12+i*76
            s += rect(16,y,420,36,pale,4)+rect(16,y,a*4.2,36,jade)+rect(16+a*4.2,y,b*4.2,36,gold)
            s += lab(16+a*2.1,y+24,f'지필 {a}','white')+lab(16+a*4.2+b*2.1,y+24,f'수행 {b}')+lab(474,y+25,total,ink,21)
        return plate('지필 57과 수행 32의 합은 89, 지필 51.6과 수행 40의 합은 91.6',s+lab(260,151,'100점 기준  /  가상 사례',ink,15))
    if kind == 'fraction':
        return plate('6등분한 빵에서 3칸과 2칸을 합하면 5칸',
            ''.join(rect(35+76*i,33,70,65,jade if i<3 else gold if i<5 else pale,6) for i in range(6))
            +lab(146,134,'1/2 = 3/6')+lab(336,134,'1/3 = 2/6')+lab(450,134,'1/6'))
    if kind == 'coord':
        s = ''.join(path(f'M{x} 10V150',pale,1) for x in range(80,441,30))
        s += ''.join(path(f'M80 {y}H440',pale,1) for y in range(20,141,30))
        s += path('M80 80H440M260 8V152')+lab(457,86,'x')+lab(273,17,'y')+lab(249,100,'0')
        for x,k,n in [(200,'B',-2),(320,'A',2)]:
            s += path(f'M{x} 80V50H260',jade,2,'4 3') + dot(x,50,6,red)+lab(x,37,k)+lab(x,102,n)
        return plate('좌표평면의 B(−2, 1)과 A(2, 1)',s+lab(246,45,1))
    if kind == 'curve':
        s = path('M66 12V125H483') + lab(38,25,'℃') + lab(486,150,'분')
        points = [(100+116*i,115-(v-10)*12,v) for i,v in enumerate([10,14,16,17])]
        s += path('M'+' L'.join(f'{x} {y}' for x,y,_ in points),jade,4)
        for i,(x,y,v) in enumerate(points):
            s += path(f'M{x} {y}V125',ink,1,'3 4') + dot(x,y,6,red)+lab(x,y-13,v)+lab(x,150,2*i)
        return plate('경과 시간 0, 2, 4, 6분에 수온은 각각 10, 14, 16, 17도',s)
    if kind == 'axes':
        s = ''
        for x,base,unit in [(55,46,24),(310,0,2)]:
            s += path(f'M{x} 12V124h165') + lab(x-18,129,base)+lab(x+75,150,f'{base}명부터')
            for i,v in enumerate([48,50]):
                h=(v-base)*unit
                s+=rect(x+18+i*70,124-h,53,h,[jade,red][i])+lab(x+45+i*70,117-h,v)
        return plate('48명과 50명, 두 그래프의 세로축은 각각 46명과 0명에서 시작',s)
    if kind == 'net':
        s = path('M165 56h47V9h47v47h94v47h-94v47h-47v-47h-47Z',ink,2,'none','#fbe3b8')
        s += path('M212 56h47v47h-47ZM306 56v47',red,2,'4 4')
        return plate('가로로 네 칸, 둘째 칸 위아래에 한 칸씩 있는 전개도',s+''.join(lab(188+i*47,86,i+1) for i in range(4)))
    if kind == 'balance':
        s = path('M54 90H466M260 90l-24 47h48Z',ink,4)+rect(75,39,47,47,jade,5)+rect(127,39,47,47,jade,5)
        s += lab(98,69,'x','white',22)+lab(150,69,'x','white',22)
        s += ''.join(dot(188+20*i,77,9,gold) for i in range(3))
        s += ''.join(dot(316+i%6*24,75-i//6*24,10,gold) for i in range(11))
        return plate('같은 상자 두 개와 추 세 개가 추 열한 개와 균형을 이룬 저울',s+lab(142,124,'2x + 3')+lab(376,124,'11'))
    if kind == 'beat':
        return plate('네 박자씩 두 묶음, 첫 박에 강조', ''.join(dot(50+i*60,69,24 if i%4==0 else 14,red if i%4==0 else jade)+lab(50+i*60,122,i%4+1) for i in range(8)))
    if kind == 'traffic':
        return plate('스스로 연습, 교사에게 질문, 금지된 사용 멈춤', ''.join(dot(100+i*160,53,30,c)+lab(100+i*160,123,k) for i,(k,c) in enumerate([('혼자 연습',jade),('허용 여부 묻기',gold),('금지 시 멈춤',red)])))
    if kind == 'cycle':
        return plate('계획, 점검, 평가 후 다시 계획으로',path('M121 66H400M170 60l8 6-8 6M333 60l8 6-8 6M430 96Q430 140 260 140T90 102m-7 9 7-9 7 9',ink,3)+''.join(dot(90+i*170,66,42,c)+lab(90+i*170,73,k,'white',20) for i,(k,c) in enumerate([('계획',ink),('점검',jade),('평가',red)])))
    s = ''
    for i,x in enumerate((142,378)):
        if kind == 'cups':
            s += path(f'M{x-63} 18l16 94h94l16-94',ink,3,'none',[gold,pale][i])
            s += rect(x-23,61,46,48,'#fcfffe',8)+lab(x,91,'얼음')+lab(x,145,['종이컵','금속 컵'][i])
        elif kind == 'particles':
            s += rect(x-88,9,176,108,ink,9)+rect(x-85,12,170,102,'white',7)+lab(x,144,['액체','기체'][i])
            for j in range(12):
                s += dot(x-62+j%4*41, 26+j//4*33+(j*11)%15) if i else dot(x-55+j%6*22,103-j//6*18-j%2*3)
        elif kind == 'ratio':
            n = [20,30][i]
            s += lab(x,142,f'6 / {n}명')
            s += ''.join(dot(x-90+j%10*20,34+j//10*29,8,red if j<6 else '#afc6c9') for j in range(n))
        else:
            raise ValueError(kind)
    return plate({'cups':'같은 크기 얼음을 담은 종이컵과 금속 컵','particles':'물 입자 12개가 액체일 때 아래에 모이고 기체일 때 퍼진 모형','ratio':'20명 중 6명과 30명 중 6명'}[kind],s)
