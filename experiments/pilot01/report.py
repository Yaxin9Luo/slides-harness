"""Build an offline review page from pilot events and reward outputs. No model text is exported."""
from pathlib import Path
from html import escape
from hashlib import sha256
import json
import sys
import shutil

from PIL import Image

root = Path(sys.argv[1]).expanduser().resolve()
dest = Path(sys.argv[2]).expanduser().resolve()
dest.mkdir(exist_ok=True, parents=True)
names = {"s": "Sonnet 5", "h": "Haiku 4.5", "": "Opus 5.5"}
titles = {"a": "The Night Shift", "b": "Room for Rain"}
keys = [prefix + task for task in titles for prefix in names if (root / f'events-{prefix}{task}.jsonl').exists()]


def read(file):
    return json.loads(file.read_text()) if file.is_file() else {}


def fmt(x, places=3):
    return '—' if x is None else f'{x:.{places}f}'


def hashes(base):
    return {f.relative_to(base).as_posix(): sha256(f.read_bytes()).hexdigest()
            for f in sorted(base.rglob('*')) if f.is_file()}


def collect(x):
    work = root / ('eval-' + x)
    r = read(work / 'reward.json')
    l3 = read(work / 'l3.json')
    out = dest / x
    out.mkdir(exist_ok=True)
    steps, failed, models, result = [], set(), set(), {}
    for line in (root / f'events-{x}.jsonl').open():
        if not line.rstrip().endswith('}'):
            continue
        event = json.loads(line)
        msg = event.get('message', {})
        if not isinstance(msg, dict):
            continue
        if event['type'] == 'result':
            result = event
        if event['type'] == 'assistant' and msg.get('model'):
            models.add(msg['model'])
        for block in msg.get('content', []):
            if not isinstance(block, dict):
                continue
            if block.get('type') == 'tool_result' and block.get('is_error'):
                failed.add(block['tool_use_id'])
            if block.get('type') == 'tool_use':
                name = block['name']
                if name == 'Read' and block['input'].get('file_path', '').lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                    name = 'Read image'
                steps.append((block['id'], name))
    deck = root / f'run-{x}' / 'output'
    ready = (deck / 'index.html').is_file() and (root / ('end-' + x)).exists()
    if ready:
        if any(f.is_symlink() for f in deck.rglob('*')):
            raise ValueError("Do not export symlinks from generated decks")
        if (out/'deck').exists():
            if hashes(out/'deck') != hashes(deck):
                raise ValueError("Use a fresh report directory after changing the deck")
        else:
            shutil.copytree(deck, out / 'deck')
    for folder in ('1920x1080', 'motion'):
        for f in sorted((work / 'check/shots/output' / folder).glob('*.png')):
            im = Image.open(f).convert('RGB')
            im.thumbnail((1600, 1350), Image.Resampling.LANCZOS)
            im.save(out / (folder + '-' + f.stem + '.jpg'), quality=92)
    for f in (work / 'check/runtime/output').glob('interact-*.png'):
        Image.open(f).convert('RGB').save(out / (f.stem + '.jpg'), quality=89)
    used = list(result.get('modelUsage', {}).values())
    parts = l3.get('parts', {})
    scores = {k:parts.get(k) for k in ('S_static','S_motion')}
    feedback = {}
    for kind in ('static', 'motion'):
        section = parts.get(kind, {})
        scores.update(section.get('strata', {}))
        reasons = {g['item']:g['reason'] for g in section.get('gated_off', [])}
        for k, item in section.get('items', {}).items():
            feedback[k] = dict(answer=item.get('answer'), raw=item.get('raw_answer'),
                               rule=reasons.get(k), evidence=item.get('evidence',''))
    scores.update({'s_L2':r.get('s_L2'), 'a_L3':l3.get('a_L3'), 'R':r.get('R')})
    check = read(work/'check/check.json')
    l2 = read(work/'check/l2.json')
    t0, end = root / ('start-'+x), root / ('end-'+x)
    if r and (r.get('scorer') != '2026-11-10.37' or r.get('l3_mode') != 'v33' or r.get('scoring') != 'tiered'):
        raise ValueError('Incompatible scorer')
    roles = read(work/'l3/roles.json').get('results', {})
    route = {k:{field:v.get(field) for field in ('backend','effort')} for k,v in roles.items()}
    if any(c != dict(backend='official', effort='low') for c in route.values()):
        raise ValueError('Unexpected L3 judge settings')
    diag = read(root / ('diag-' + x) / 'reward.json')
    diagnostic = None
    if diag:
        if diag.get('scoring') != 'l3_only' or diag.get('scorer') != r.get('scorer'):
            raise ValueError('Confirm diagnostic settings')
        l3_extra = read(root / ('diag-' + x) / 'l3.json')
        diagnostic = dict(seconds=diag['seconds'], masked=diag['masked'], a_L3=l3_extra.get('a_L3'),
                          S_static=l3_extra.get('parts',{}).get('S_static'),
                          S_motion=l3_extra.get('parts',{}).get('S_motion'))
    return dict(id=x, diagnostic=diagnostic, model=sorted(models), title=titles[x[-1]], ready=ready,
                effort='default' if x.startswith('h') else 'high',
                files=hashes(deck) if ready else {}, judges=route,
                seconds=int(end.read_text())-int(t0.read_text()) if end.exists() else None,
                cli_ms=result.get('duration_ms'), output_tokens=sum(u['outputTokens'] for u in used) if used else None,
                thinking_tokens=sum(u.get('thinkingTokens',0) for u in used) if used else None,
                tools=[name+(' ×' if i in failed else '') for i,name in steps],
                errors=len(failed), tier=r.get('tier'), masked=r.get('masked'), scores=scores,
                timing=r.get('timing'), judge_seconds=r.get('seconds'), status=result.get('subtype'),
                stage=r.get('failed_stage'), requests=l3.get('requests'), feedback=feedback,
                issues=[{k:d.get(k) for k in ['id','severity','slides','evidence']} for d in check.get('failed',[])],
                misses=[d['id'] for d in l2.get('ledger',[]) if d.get('pass') is False])


items = {x:collect(x) for x in keys}
(dest/'metrics.json').write_text(json.dumps(items,indent=2,ensure_ascii=False))
page = ['''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Slides · 首轮原生基线</title><style>
*{box-sizing:border-box}body{background:#f3f3ef;color:#192629;margin:0 auto;padding:4vw;max-width:1580px;font:15px/1.5 system-ui,sans-serif;font-variant-numeric:tabular-nums}
header{display:flex;justify-content:space-between;border-bottom:2px solid;padding-bottom:12px;align-items:center}a{color:#156354;text-underline-offset:4px}h1{font-size:clamp(2rem,4vw,4rem);letter-spacing:-.04em;margin:24px 0 5px}
h2{font-size:30px;letter-spacing:-.04em;margin:40px 0 12px}h3,p{margin:0 0 14px}
.meta,small{font:13px/1.6 ui-monospace,monospace;color:#52655e}.table{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap}th,td{padding:10px 12px;text-align:right;border-bottom:1px solid #d3d8d4}th:first-child,td:first-child{text-align:left}th{font-size:13px;color:#52655e}tr.focus{background:#d9e9de}td strong{font-size:17px}
.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}article{padding:16px;background:#fff;border-radius:10px;min-width:0}article>a{float:right}img{display:block;width:100%;border:1px solid #eee;margin:6px 0}summary{color:#146451;cursor:pointer;font-weight:600;padding:10px 0}details{border-top:1px solid #e2e6e4;margin-top:12px;overflow-wrap:anywhere}article p{font-size:14px}.trace{line-height:2;color:#516761}.trace b{color:#ae4224}
figure{margin:0}footer{margin-top:48px;padding:20px 0;border-top:1px solid #becac4}article:target{outline:2px solid #156354}
@media(max-width:900px){.cards{grid-template-columns:1fr}article{padding:12px}}
</style><header><b>SLIDES &nbsp; / &nbsp; H0</b><span class="meta">PILOT 01 &nbsp; · &nbsp; 2026.12.16</span></header>
<h1>原生 Claude Code 轨迹对照</h1>
<p>Claude Code 订阅 · 两个自拟英文题目 · 每题每模型一次 · 未加载候选 Harness。点击表内模型定位成片，点击图片查看大图。</p>
<div class="table"><table><thead><tr>''']
page += ['<th>'+s+'</th>' for s in ('题目 / 模型','生成 s','工具 / 读图','输出 token','评分 s','Tier','L2','静态','动态','L3','R')]
page.append('</tr></thead><tbody>')
for x,d in items.items():
    s=d['scores']
    page.append('<tr class="'+('focus' if x.startswith('s') else '')+'">')
    page.append(f'<td><a href="#{x}">{x[-1].upper()} &nbsp; {names[x[:-1]]}</a></td>')
    for v in [d["seconds"], f'{len(d["tools"])} / {d["tools"].count("Read image")}',d['output_tokens'],fmt(d['judge_seconds'],1), d['tier'], *(fmt(s[k]) for k in ('s_L2','S_static','S_motion','a_L3')), '<strong>'+fmt(s['R'],4)+'</strong>']:
        page.append('<td>'+str(v if v is not None else '—')+'</td>')
    page.append('</tr>')
page.append('''</tbody></table></div><p class="meta">绿色标记待校准的 Sonnet 5。生成按进程墙钟计时，读图只计成功的 Read 图片调用。评分含渲染、测量与按层触发的并行评审。缺测显示 —。展开评审分项可查证据，✓ → × 表示原始判断经规则改判。</p>''')


def pic(file, alt):
    path = file.relative_to(dest).as_posix()
    return f'<a href="{path}" target="_blank"><img loading="lazy" alt="{alt}" src="{path}"></a>'


for task,title in titles.items():
    page.append(f'<h2>{task.upper()} &nbsp; {title}</h2><div class="cards">')
    for x,d in items.items():
        if x[-1] != task:
            continue
        out = dest/x
        page.append(f'<article id="{x}">')
        if d['ready']:
            page.append(f'<a href="{x}/deck/index.html" target="_blank">播放 ↗</a>')
        page.append(f'<h3>{names[x[:-1]]} · {d["effort"]}</h3>')
        if d['masked']:
            page.append('<p>评分被屏蔽，检查 '+escape(str(d['stage']))+'</p>')
        if d['tier'] is not None and d['tier'] < 3:
            page.append('<p>未进入正式 L3 评审。请展开下方问题页查看原因。</p>')
        for f in sorted(out.glob('1920x1080-*.jpg')):
            page.append(pic(f,title+' / '+f.stem[-2:]))
        if d['diagnostic']:
            e = d['diagnostic']
            page.append('<p><b>单独诊断，未计入 R</b><br>L3 '+fmt(e['a_L3'])+' · 静态 '+fmt(e['S_static'])+' · 动态 '+fmt(e['S_motion'])+' · '+fmt(e['seconds'],1)+' s</p>')
        page.append('<details><summary>翻页采样与交互证据</summary><small>评分器采样 · 80 / 300 / 700 / 1600 ms · 下方另列交互截图</small>')
        if not list(out.glob('motion-*.jpg')):
            page.append('<p>本次评分没有采集翻页帧。</p>')
        for f in sorted(out.glob('motion-*.jpg'))+sorted(out.glob('interact-*.jpg')):
            page.append(f'<figure><small>{f.stem}</small>'+pic(f,f.stem)+'</figure>')
        page.append('</details><details><summary>工具顺序与用量</summary>')
        page.append('<p class="meta">'+escape(' / '.join(d['model']))+'</p><p class="trace">')
        page.append(' → '.join(('<b>'+escape(t)+'</b>') if t.endswith('×') else escape(t) for t in d['tools']))
        page.append(f'</p><p>× 表示工具报错或权限拦截。共 {d["errors"]} 次。<br>输出 {d["output_tokens"]} tokens，含推理 {d["thinking_tokens"]} tokens。</p></details>')
        page.append('<details><summary>评审分项与问题页</summary>')
        page.append('<p>'+ ' · '.join(k+' '+fmt(d['scores'].get(k),2) for k in ('A','B','C','MA','MB','MC'))+'</p>')
        for issue in d['issues']:
            page.append('<p>'+escape(f'{issue["severity"]} · {issue["id"]} · p{issue["slides"]}')+'</p>')
            if issue.get('evidence'):
                page.append('<p class="meta">'+escape(str(issue['evidence'][0]))+'</p>')
        if d["misses"]:
            page.append('<p>L2 未通过项 &nbsp; '+escape(', '.join(d['misses']))+'</p>')
        for key,val in d['feedback'].items():
            tag = '✓' if val['answer'] else '×'
            if val['raw'] is not None and val['raw'] != val['answer']:
                tag = ('✓' if val['raw'] else '×')+' → '+tag
            page.append('<details><summary>'+tag+' '+escape(key)+'</summary><p>'+escape(str(val['evidence']))+'</p>')
            if val['rule']:
                page.append('<p class="meta">计分规则 · '+escape(str(val['rule']))+'</p>')
            page.append('</details>')
        page.append('<small>'+' · '.join(k+' '+str(v)+'s' for k,v in (d['timing'] or {}).items() if k in ('L0-L1','L2','L3'))+'</small></details></article>')
    page.append('</div>')
page.append('''<footer>rl-rewards @ 5aeebf5 &nbsp; / &nbsp; tiered · V3.3 · DeepSeek official · low &nbsp; / &nbsp; <a href="metrics.json">查看指标 JSON</a><p>本次仅校验生成与评测链路。两题分别为科学叙事和模拟数据交互，不能估计模型总体能力或向 Qwen 的迁移效果。</p></footer></html>''')
(dest/'index.html').write_text(''.join(page))
