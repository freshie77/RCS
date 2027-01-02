"""Render only validated aggregate figures into public HTML. Standard library only."""
import datetime as dt
from pathlib import Path
import re
import subprocess

def date(s):
    return dt.date.fromisoformat(s).strftime('%b %d, %Y').replace(' 0',' ')

def parse(raw):
    _, block = raw.split('<!-- RCS-STATS:BEGIN -->')
    block, _ = block.split('<!-- RCS-STATS:END -->')
    events, calls = map(int,re.search(r'events=(\d+) calls=(\d+)',block).groups())
    start,end,snapshot = re.findall(r'\d{4}-\d\d-\d\d',block)[:3]
    tracked = re.search(r'distinct call IDs\*\* recorded from (\S+) through ([\d-]+)',block)
    legacy = int(re.search(r'(\d+) older log events',block)[1])
    rows = dict((key,int(num)) for key,num in re.findall(r'^\| ([^|*]+?) \| (\d+) \|',block,re.M))
    e = [rows[x] for x in ['Recipient-name checks rejected','Recipient-name checks passed','Trusted-number bypasses','Number or prefix blocked','Recognition errors logged','Empty recognition results (including retries)','Unknown-number lookups','Other log events']]
    c = [rows[x] for x in ['Recipient-name rejection recorded','Successful recipient check recorded','Trusted-number bypass recorded','No definitive decision recorded','Number or prefix block recorded','Recognition error recorded','Multiple decision types recorded']]
    if sum(e)!=events or sum(c)!=calls or not start<=end<=snapshot or legacy>events:
        raise ValueError('Inconsistent RCS totals or dates')
    return dict(events=events,calls=calls,e=e,c=c,start=date(start),end=date(end),snapshot=snapshot,first=date(tracked[1]),last=date(tracked[2]),legacy=legacy)

def chart(labels,values):
    return ''.join(f'<div class="bar"><span>{label}</span><meter aria-hidden="true" min="0" max="{max(1,max(values))}" value="{n}"></meter><strong>{n:,}</strong></div>' for label,n in zip(labels,values))

def render():
    s=parse(Path('README.md').read_text())
    # Pages uses a single-commit checkout. Deepen it without changing the
    # checked-out revision. Preserve verified baseline points if Git is offline.
    history={}
    if subprocess.check_output(['git','rev-parse','--is-shallow-repository'],text=True).strip()=='true':
        try:
            subprocess.run(['git','-c','credential.interactive=false','fetch','--quiet','--no-tags','--depth=120','https://github.com/freshie77/RCS.git','main'],timeout=25,check=True,stdin=subprocess.DEVNULL)
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired):
            print('History fetch unavailable. Using checked-in baseline and current snapshot.')
    for rev in subprocess.check_output(['git','log','-90','--format=%H','--','README.md'],text=True).splitlines():
        raw=subprocess.check_output(['git','show',rev+':README.md'],text=True)
        if '<!-- RCS-STATS:BEGIN -->' in raw:
            old=parse(raw)
            history.setdefault(old['snapshot'],old['calls'])
    for line in Path('docs/tracked-history.csv').read_text().splitlines()[1:]:
        day,num=line.split(',')
        if day < s['snapshot']:
            history.setdefault(day,int(num))
    history={k:history[k] for k in sorted(history)[-90:]}
    history[s['snapshot']]=s['calls']
    trend=chart([date(k) for k in sorted(history)], [history[k] for k in sorted(history)])
    def metrics():
        return '<div class="figures">'+''.join(f'<div><strong>{n:,}</strong>{name}</div>' for n,name in zip(s['e'][:3],['Rejected name checks','Accepted name checks','Trusted-number bypasses']))+'</div>'
    sections={
    'rejections': f"{s['e'][0]:,}",
    'tracked': (
        f"<strong>{s['calls']:,}</strong><div><b>Call IDs counted once</b>"
        f"<br>{s['first']} – {s['last']} UTC</div>"
    ),
    'summary': (
        f"<p><b>Screening events</b> · {s['start']} – {s['end']} UTC</p>"
        + metrics()
        + f"<div class='tracked'><strong>{s['calls']:,}</strong><div><b>Individually tracked calls</b>"
          f"<br>{s['first']} – {s['last']} UTC</div></div>"
        + f"<p class='stats-note'>These figures cover different periods. RCS has logged events since {s['start']}; call IDs were added later, so individually tracked calls begin {s['first']}. A call can also generate several events. The {s['legacy']:,} older events have no call ID and cannot be counted as individual calls.</p>"
          f"<p class='fine'>Daily snapshot · {date(s['snapshot'])} UTC</p>"
    ),
    'events':f"<p>{s['events']:,} log entries · {s['start']} – {s['end']} UTC</p>"+chart(['Rejected name checks','Accepted name checks','Trusted-number bypasses','Blocked numbers or prefixes','Recognition errors','Empty results, including retries','Unknown-number lookups','Other events'],s['e']),
    'calls':f"<p>{s['calls']:,} distinct call IDs · {s['first']} – {s['last']} UTC</p>"+chart(['Name rejected','Name accepted','Trusted number','No definitive decision','Number or prefix blocked','Recognition error','Multiple decision types'],s['c'])+f"<p>The {s['legacy']:,} older entries without call IDs contribute only to event counts.</p>",
    'trend':trend if len(history)>1 else '<p>See the dated snapshots in the repository history.</p>',
    'date':date(s['snapshot'])+' UTC'}
    pages = {
        'index': ('summary',),
        'results': ('date', 'rejections', 'events', 'tracked', 'calls', 'trend'),
        'methodology': ('date',),
    }
    for name, keys in pages.items():
        path = Path('website', name + '.html')
        html = path.read_text()
        for key in keys:
            left, right = f'<!--{key}-->', f'<!--/{key}-->'
            if html.count(left) != 1 or html.count(right) != 1:
                raise ValueError(f'{name} needs one {key} block')
            before, rest = html.split(left)
            _, after = rest.split(right)
            html = before + left + sections[key] + right + after
        path.write_text(html)
if __name__=='__main__':
    render()
