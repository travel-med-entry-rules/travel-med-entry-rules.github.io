import json, html, os, sys
base=os.path.dirname(os.path.abspath(__file__))
cfg=json.load(open(os.path.join(base,'config.json'),encoding='utf-8'))
ph=cfg['pharmacy']; e=html.escape
ST={'official':('공식 자료 확인','#0CAB60'),'secondary':('일부만 확인','#c77d00'),'unverified':('공식 확인 불가 · 약사 상담','#c0392b')}
CSS=f"""*{{box-sizing:border-box}}body{{margin:0;font-family:-apple-system,'Apple SD Gothic Neo','Malgun Gothic',sans-serif;color:#222;background:#f6f8f7;line-height:1.55}}
main{{max-width:640px;margin:0 auto;padding:20px 16px 40px}}header{{border-bottom:3px solid {ph['color']};padding-bottom:10px;margin-bottom:16px}}
h1{{font-size:22px;margin:4px 0}}h2{{font-size:15px;margin:22px 0 8px;color:{ph['color']}}}.card{{background:#fff;border-radius:10px;padding:14px 16px;box-shadow:0 1px 3px #0001}}
.badge{{display:inline-block;color:#fff;border-radius:99px;padding:2px 10px;font-size:12px}}ul{{margin:0;padding-left:18px}}li{{margin:4px 0}}
a{{color:#0a7d46;word-break:break-all}}.todo{{color:#c0392b}}.small{{font-size:12px;color:#666}}.tag{{display:inline-block;font-size:11px;border-radius:4px;padding:0 5px;margin-right:4px;border:1px solid}}.t-원문{{color:#0a7d46}}.t-국문,.t-국문추가{{color:#1f5fa8}}.t-확인필요{{color:#c0392b}}footer{{margin-top:24px;font-size:12px;color:#666}}"""
def link(u,t): return f'<a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a>' if u else f'<span class="todo">{e(t)} (링크 미입력)</span>'
def page(c):
    s,col=ST[c['status']]
    ko=''.join(f"<li>{link(x['url'],x['label'])}</li>" for x in c['sources'] if x.get('kind')=='ko')
    lo=''.join(f"<li>{link(x['url'],x['label'])}</li>" for x in c['sources'] if x.get('kind')!='ko')
    d=e(c['verified_on']) if c['verified_on'] else '<span class="todo">미입력</span>'
    summ=''.join(f'<li><span class="tag t-{x["tag"].replace(" ","")}">{e(x["tag"])}</span>{e(x["text"])}</li>' for x in c['summary'])
    kit=''.join(f'<li>{e(r)}</li>' for r in c['kit'])
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(c['name'])} 의약품 반입 안내 · {e(ph['name'])}</title><style>{CSS}</style></head><body><main>
<header><div class="small">{e(ph['name'])} · 해외여행 상비약 키트</div><h1>{e(c['name'])} 의약품 반입 안내</h1><span class="badge" style="background:{col}">{s}</span> <span class="small">정리 기준일: {d}</span></header>
<h2>핵심 내용 <span class="small">({d} 기준 정리)</span></h2><div class="card"><ul>{summ}</ul><div class="small" style="margin-top:8px">원문: 현지 정부 자료 번역·요약 / 국문: 외교부·재외공관 공지 / 국문 추가: 원문에 없고 국문 공지에만 있는 내용 / 확인 필요: 자료 간 차이·한계</div></div>
<h2>약국 키트 구성</h2><div class="card"><ul>{kit}</ul></div>
<h2>국문 안내 (외교부·재외공관)</h2><div class="card"><ul>{ko}</ul></div>
<h2>현지 공식 원문</h2><div class="card"><ul>{lo}</ul></div>
<h2>문의</h2><div class="card"><a href="https://www.0404.go.kr" target="_blank" rel="noopener">외교부 해외안전여행 0404.go.kr</a> · 영사콜센터 ☎ +82-2-3210-0404<br>{e(ph['name'])} ☎ {e(ph['phone'])}</div>
<footer>{e(cfg['common_disclaimer'])}</footer></main></body></html>"""
out=os.path.dirname(base); os.makedirs(os.path.join(out,'country'),exist_ok=True)
for c in cfg['countries']:
    open(os.path.join(out,'country',c['slug']+'.html'),'w',encoding='utf-8').write(page(c))
rows=''.join(f"<li><a href='country/{c['slug']}.html'>{e(c['name'])}</a> <span class='small'>{ST[c['status']][0]}</span></li>" for c in cfg['countries'])
open(os.path.join(out,'index.html'),'w',encoding='utf-8').write(f"<!doctype html><html lang='ko'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{e(ph['name'])} 국가별 반입 안내</title><style>{CSS}</style></head><body><main><header><h1>{e(ph['name'])} 국가별 의약품 반입 안내</h1></header><div class='card' style='margin-bottom:14px'><b>이용 안내</b><ul><li>이 페이지는 각 나라의 공식 안내를 약국에서 정리해 <b>보관해 둔 자료</b>입니다.</li><li>규정은 바뀔 수 있으니, 출국 전에 나라별 페이지의 <b>공식 홈페이지 링크</b>에서 최신 내용을 확인하세요.</li><li>나라별로 <b>국문 안내(외교부·공관)</b>와 <b>현지 원문</b> 링크를 여러 개 달아 두었습니다. 한 곳이 열리지 않으면 다른 링크를 이용하세요.</li></ul></div><div class='card'><ul>{rows}</ul></div><footer>{e(cfg['common_disclaimer'])}</footer></main></body></html>")
print(len(cfg['countries']),'pages')
