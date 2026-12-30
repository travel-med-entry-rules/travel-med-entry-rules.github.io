import json, html, os, sys
base=os.path.dirname(os.path.abspath(__file__))
cfg=json.load(open(os.path.join(base,'config.json'),encoding='utf-8'))
ph=cfg['pharmacy']; e=html.escape
SITE='https://travel-med-entry-rules.github.io'
ST={'official':('일반 반입 기준 공식 확인','#0A7D46'),'secondary':('일부만 확인','#c77d00'),'unverified':('공식 확인 불가 · 약사 상담','#c0392b')}
CSS=f"""*{{box-sizing:border-box}}body{{margin:0;font-family:-apple-system,'Apple SD Gothic Neo','Malgun Gothic',sans-serif;color:#222;background:#f6f8f7;line-height:1.55}}
main{{max-width:640px;margin:0 auto;padding:20px 16px 40px}}header{{border-bottom:3px solid {ph['color']};padding-bottom:10px;margin-bottom:16px}}
h1{{font-size:22px;margin:4px 0}}h2{{font-size:15px;margin:22px 0 8px;color:#0A7D46}}.card{{background:#fff;border-radius:10px;padding:14px 16px;box-shadow:0 1px 3px #0001}}
.badge{{display:inline-block;color:#fff;border-radius:99px;padding:2px 10px;font-size:12px}}ul{{margin:0;padding-left:18px}}li{{margin:4px 0}}
a{{color:#0a7d46;word-break:break-all}}.todo{{color:#c0392b}}.small{{font-size:12px;color:#555}}.src{{font-size:12px;color:#666}}
.back{{display:inline-flex;align-items:center;min-height:44px;font-size:14px;font-weight:700;text-decoration:none}}
.badge2{{display:inline-block;border:1.5px solid #c77d00;color:#9a5f00;border-radius:99px;padding:1px 9px;font-size:12px;margin-left:4px}}
.glance{{display:grid;grid-template-columns:1fr 1fr;gap:8px}}.glance div{{background:#fff;border-radius:10px;padding:10px 12px;box-shadow:0 1px 3px #0001;border-top:3px solid {ph['color']}}}
.glance b{{display:block;font-size:12px;color:#0A7D46;margin-bottom:2px}}.glance span{{font-size:14px;font-weight:600;line-height:1.4}}
.rows{{list-style:none;padding:0;margin:0}}.rows li{{margin:0;border-top:1px solid #eef1ef}}.rows li:first-child{{border-top:0}}
.rows a{{display:flex;align-items:center;gap:8px;min-height:48px;padding:6px 4px;text-decoration:none;color:#1b1f23;font-weight:600;font-size:16px}}
.rows a .small{{font-weight:400;text-align:right;margin-left:auto}}.rows a:after{{content:'›';color:#9aa;font-size:20px;margin-left:4px}}
.search{{width:100%;min-height:46px;font-size:16px;padding:10px 14px;border:1.5px solid #cfd8d3;border-radius:10px;margin-bottom:14px}}
h3{{font-size:13px;color:#555;margin:16px 4px 6px}}.chk{{color:#c0392b}}footer{{margin-top:24px;font-size:12px;color:#666}}"""
def link(u,t): return f'<a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a>' if u else f'<span class="todo">{e(t)} (링크 미입력)</span>'
EN={'japan':'Japan 일본','singapore':'Singapore 싱가포르','china':'China 중국','thailand':'Thailand 태국','malaysia':'Malaysia 말레이시아','vietnam':'Vietnam 베트남','philippines':'Philippines 필리핀','indonesia':'Indonesia 인도네시아','usa':'USA 미국','australia':'Australia 호주','new-zealand':'New Zealand NZ 뉴질랜드','uk':'United Kingdom UK 영국','uk-europe':'Europe EU Schengen 유럽','france':'France 프랑스','germany':'Germany 독일','italy':'Italy 이탈리아','netherlands':'Netherlands 네덜란드','spain':'Spain 스페인','czechia':'Czechia 체코','austria':'Austria 오스트리아'}
REGION=[('일본·중국',['japan','china']),('동남아',['singapore','thailand','malaysia','vietnam','philippines','indonesia']),('미주·유럽',['usa','uk','uk-europe','france','germany','italy','netherlands','spain','czechia','austria']),('호주·뉴질랜드',['australia','new-zealand'])]
INGEN=[('우르소데옥시콜산(UDCA)','우르소데옥시콜산(ursodeoxycholic acid, UDCA)'),('클로르페니라민','클로르페니라민(chlorphenamine)'),('히드로코르티손','히드로코르티손(hydrocortisone)'),('세티리진','세티리진(cetirizine)'),('슈도에페드린','슈도에페드린(pseudoephedrine)'),('메틸에페드린','메틸에페드린(methylephedrine)'),('디히드로코데인','디히드로코데인(dihydrocodeine)'),('덱스트로메토르판','덱스트로메토르판(dextromethorphan)')]
def ingname(n):
    for k,v in INGEN: n=n.replace(k,v,1)
    if '코데인' in n and 'codeine)' not in n.replace('dihydrocodeine)',''): n=n.replace('코데인','코데인(codeine)',1) if not n.startswith('디히드로') else n
    return n
def badges(c):
    s,col=ST[c['status']]
    b=f'<span class="badge" style="background:{col}">{s}</span>'
    if any(x['check'] for x in c['ingredients']): b+='<span class="badge2">성분별 일부 확인 필요</span>'
    return b
def meta(title,desc,path):
    u=SITE+path
    return f'<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{u}"><meta property="og:type" content="website"><meta property="og:site_name" content="{e(ph["name"])} 여행 의약품 반입 안내"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{u}"><meta property="og:locale" content="ko_KR">'
def rowlist(cs,pre):
    return '<ul class="rows">'+''.join(f"<li data-k='{e((c['name']+' '+EN.get(c['slug'],'')).lower())}'><a href='{pre}country/{c['slug']}.html'><span>{e(c['name'])}</span><span class='small'>{ST[c['status']][0]}</span></a></li>" for c in cs)+'</ul>'
def page(c, path=None):
    s,col=ST[c['status']]
    ko=''.join(f"<li>{link(x['url'],x['label'])}</li>" for x in c['sources'] if x.get('kind')=='ko')
    if not ko: ko=f"<li>{link('https://www.0404.go.kr','외교부 해외안전여행 – 국가별 안내')} <span class='src'>(이 나라 전용 국문 공지는 찾지 못했습니다)</span></li>"
    lo=''.join(f"<li>{link(x['url'],x['label'])}</li>" for x in c['sources'] if x.get('kind')!='ko')
    d=e(c['verified_on']) if c['verified_on'] else '<span class="todo">미입력</span>'
    summ=''.join(f'<li{" class=chk" if x["check"] else ""}>{"확인 필요: " if x["check"] else ""}{e(x["text"])} <span class="src">— {e(x["source"])}</span></li>' for x in c['summary'])
    ing=''.join(f'<li{" class=chk" if x["check"] else ""}><b>{e(ingname(x["name"]))}</b>: {"확인 필요: " if x["check"] else ""}{e(x["rule"])} <span class="src">— {e(x["source"])}</span></li>' for x in c['ingredients'])
    note=''.join(f'<li>{e(r)}</li>' for r in c['kit'] if '뎅기' in r)
    g=c.get('glance',{})
    glance=f'<div class="glance"><div><b>일반약 수량</b><span>{e(g.get("qty",""))}</span></div><div><b>주의 성분</b><span>{e(g.get("caution",""))}</span></div><div><b>필요 서류</b><span>{e(g.get("docs",""))}</span></div><div><b>신고·허가</b><span>{e(g.get("declare",""))}</span></div></div>' if g else ''
    title=f"{c['name'].split('(')[0]} 여행 상비약·의약품 반입 규정 | {ph['name']}"
    desc=(f"{c['name'].split('(')[0]} 입국 시 의약품 반입 기준 요약: 일반약 {g.get('qty','')}, 주의 성분 {g.get('caution','')}. 공식 출처 링크와 정리 기준일({c['verified_on']}) 포함.") if g else title
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{meta(title,desc,path or '/country/'+c['slug']+'.html')}<style>{CSS}</style></head><body><main>
<a class="back" href="../index.html">← 전체 국가 보기</a>
<header><div class="small">{e(ph['name'])} · 여행 상비약 세트</div><h1>{e(c['name'])} 의약품 반입 안내</h1>{badges(c)} <span class="small">정리 기준일: {d}</span></header>
<h2>한눈에 보기</h2>{glance}
<h2>핵심 내용 <span class="small">({d} 기준 정리)</span></h2><div class="card"><ul>{summ}</ul></div>
<h2>상비약 주요 성분 기준 <span class="small">(슈도에페드린·코데인·덱스트로메토르판)</span></h2><div class="card"><ul>{ing}</ul></div>
{('<h2>나라별 페이지</h2><div class="card" style="padding:4px 12px">'+rowlist([byslug0[k] for k in REGION[2][1] if k not in ('usa','australia','uk-europe')],'../')+'</div>') if c['slug']=='uk-europe' else ''}
{('<h2>여행 중 참고</h2><div class="card"><ul>'+note+'</ul></div>') if note else ''}
<h2>국문 안내 (외교부·재외공관)</h2><div class="card"><ul>{ko}</ul></div>
<h2>현지 공식 원문</h2><div class="card"><ul>{lo}</ul></div>
<h2>문의</h2><div class="card"><a href="https://www.0404.go.kr" target="_blank" rel="noopener">외교부 해외안전여행 0404.go.kr</a> · 영사콜센터 ☎ +82-2-3210-0404<br>{e(ph['name'])} ☎ {e(ph['phone'])}</div>
<footer>{e(cfg['common_disclaimer'])}</footer></main></body></html>"""
byslug0={c['slug']:c for c in cfg['countries']}
out=os.path.dirname(base); os.makedirs(os.path.join(out,'country'),exist_ok=True)
for c in cfg['countries']:
    open(os.path.join(out,'country',c['slug']+'.html'),'w',encoding='utf-8').write(page(c))
groups=''.join(f"<h3>{e(n)}</h3><div class='card' style='padding:4px 12px'>{rowlist([byslug0[k] for k in ks],'')}</div>" for n,ks in REGION)
SJS="<script>const q=document.getElementById('q');q&&q.addEventListener('input',()=>{const v=q.value.trim().toLowerCase();document.querySelectorAll('[data-k]').forEach(li=>{li.style.display=!v||li.dataset.k.includes(v)?'':'none'});document.querySelectorAll('h3').forEach(h=>{const c=h.nextElementSibling;const any=[...c.querySelectorAll('[data-k]')].some(li=>li.style.display!=='none');h.style.display=c.style.display=any?'':'none'});document.getElementById('none').style.display=[...document.querySelectorAll('[data-k]')].some(li=>li.style.display!=='none')?'none':''});</script>"
ititle='해외여행 상비약·의약품 반입 규정 국가별 안내 | '+ph['name']
idesc='일본·중국·동남아·미주·유럽·호주 등 '+str(len(cfg['countries']))+'개 국가·지역의 여행자 의약품 반입 기준을 공식 출처와 함께 정리했습니다. 슈도에페드린·코데인 등 주의 성분 기준 포함.'
open(os.path.join(out,'index.html'),'w',encoding='utf-8').write(f"<!doctype html><html lang='ko'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>{meta(ititle,idesc,'/')}<style>{CSS}</style></head><body><main><header><div class='small'>{e(ph['name'])}</div><h1>국가별 의약품 반입 안내</h1></header><input id='q' class='search' type='search' placeholder='나라 이름 검색 (예: 태국, Japan)' aria-label='나라 이름 검색'>{groups}<p id='none' class='card' style='display:none'>일치하는 국가가 없습니다. 나라 이름을 다시 확인하거나 약국에 문의해 주세요.</p><h2>이용 안내</h2><div class='card'><ul><li>각 나라의 공식 안내를 약국에서 정리해 <b>보관해 둔 자료</b>입니다.</li><li>규정은 바뀔 수 있으니, 출국 전에 나라별 페이지의 <b>공식 홈페이지 링크</b>에서 최신 내용을 확인하세요.</li><li>나라별로 <b>국문 안내(외교부·공관)</b>와 <b>현지 원문</b> 링크를 여러 개 달아 두었습니다. 한 곳이 열리지 않으면 다른 링크를 이용하세요.</li></ul></div><footer>{e(cfg['common_disclaimer'])}</footer></main>{SJS}</body></html>")
# QR별 세트 페이지: /<slug>/ — 해당 세트 나라만 보임
byslug={c['slug']:c for c in cfg['countries']}
for st in cfg.get('sets',[]):
    d=os.path.join(out,st['slug']); os.makedirs(d,exist_ok=True)
    cs=[byslug[x] for x in st['countries']]
    if len(cs)==1:
        h=page(cs[0]).replace('href="country/','href="../country/')
    else:
        r=rowlist(cs,'../')
        stt=f"{st['name']} 나라별 의약품 반입 규정 | {ph['name']}"
        sd=f"{st['name']}에 해당하는 "+'·'.join(c['name'].split('(')[0] for c in cs[:6])+" 등의 의약품 반입 기준을 공식 출처와 함께 정리했습니다."
        h=f"<!doctype html><html lang='ko'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>{meta(stt,sd,'/'+st['slug']+'/')}<style>{CSS}</style></head><body><main><a class='back' href='../index.html'>← 전체 국가 보기</a><header><div class='small'>{e(ph['name'])} · {e(st['name'])}</div><h1>나라별 의약품 반입 안내</h1></header><div class='card' style='padding:4px 12px'>{r}</div><h2>이용 안내</h2><div class='card'><ul><li>여행하실 나라를 눌러 주세요.</li><li>규정은 바뀔 수 있으니, 출국 전에 나라별 페이지의 <b>공식 홈페이지 링크</b>에서 최신 내용을 확인하세요.</li></ul></div><footer>{e(cfg['common_disclaimer'])}</footer></main></body></html>"
    open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(h)
urls=['/']+['/'+st['slug']+'/' for st in cfg.get('sets',[]) if len(st['countries'])>1]+['/country/'+c['slug']+'.html' for c in cfg['countries']]
open(os.path.join(out,'sitemap.xml'),'w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{max(c["verified_on"] for c in cfg["countries"])}</lastmod></url>' for u in urls)+'</urlset>\n')
open(os.path.join(out,'robots.txt'),'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
print(len(cfg['countries']),'pages',len(cfg.get('sets',[])),'sets')
