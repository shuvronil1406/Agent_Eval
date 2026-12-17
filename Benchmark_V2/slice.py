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
                assert es==live
                hashes.add(es[1]['reset_hash'])
                assert result==(j==1 or (j==0 and level not in ['L3','L4']))
                frames=[e for e in es if e['event_type']=='state_changed']
                assert all(digest(e['public_delta'])==e['snapshot_hash'] for e in frames)
                assert page.locator('pre').text_content()==encode(frames[-1]['public_delta'])
                assert [e['decision'] for e in frames]==list(range(len(frames)))
                if j==2 and level=='L0':assert any(e.get('dispatch_success') is False for e in es)
                assert sum(e['event_type']=='usage_recorded' for e in es)==len(frames)
                outcomes.append((level,j,result,es[-3]['cause']))
        assert len(hashes)==1 and not b.requests
        page.set_content('<table>'+''.join('<tr><td>'+str(x)+'</td></tr>' for x in outcomes)+'</table>')
        assert page.locator('tr').count()==15
        publish(Path(temp)/'report.html',page.content())
        print('Slice passed',outcomes)
if __name__=='__main__':check()
