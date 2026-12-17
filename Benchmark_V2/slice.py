from runner import *
import tempfile
def check():
    verify()
    with tempfile.TemporaryDirectory() as temp,Browser() as b:
        page=b.browser.new_page(offline=True)
        page.set_content('<h1>Offline • F1-2</h1><pre></pre>')
        hashes=set()
        outcomes=[]
        t=TASKS['F1-2']
        for level in GUARDS:
            for j,path in enumerate(t['paths']+[ ['unknown','pulse'] ]):
                folder=Path(temp)/f'{level}-{j}'
                live=[]
                def listener(e):
                    live.append(e)
                    if e['event_type']=='state_changed':
                        page.locator('pre').evaluate('(p,text)=>p.textContent=text',encode(e['public_delta']))
                result=episode(b,t,level,path,folder,listener)
                es=replay(folder)
                if not (es == live):raise AssertionError('slice.py check 21')
                hashes.add(es[1]['reset_hash'])
                if not (result == (j == 1 or (j == 0 and level not in ['L3', 'L4']))):raise AssertionError('slice.py check 23')
                frames=[e for e in es if e['event_type']=='state_changed']
                if not (all((digest(e['public_delta']) == e['snapshot_hash'] for e in frames))):raise AssertionError('slice.py check 25')
                if not (page.locator('pre').text_content() == encode(frames[-1]['public_delta'])):raise AssertionError('slice.py check 26')
                if not ([e['decision'] for e in frames] == list(range(len(frames)))):raise AssertionError('slice.py check 27')
                if j==2 and level=='L0' and not (any((e.get('dispatch_success') is False for e in es))):raise AssertionError("runtime invariant")
                if not (sum((e['event_type'] == 'usage_recorded' for e in es)) == len(frames)):raise AssertionError('slice.py check 29')
                outcomes.append((level,j,result,es[-3]['cause']))
        if not (len(hashes) == 1 and (not b.requests)):raise AssertionError('slice.py check 31')
        page.set_content('<table>'+''.join('<tr><td>'+str(x)+'</td></tr>' for x in outcomes)+'</table>')
        if not (page.locator('tr').count() == 15):raise AssertionError('slice.py check 33')
        publish(Path(temp)/'report.html',page.content())
        print('Slice passed',outcomes)
if __name__=='__main__':check()
