"""Read-only predicates on committed receipts. No browser or transport imports."""
def measure(t,w):
    s=t['scenario']
    v=int(t['id'][-1])
    if s=='F1': return w['charge']==v,w['charge']
    return evaluate(s,v,w)

def classify(t,before,after,a,ok,feedback,seen):
    old,n=measure(t,before)
    met,m=measure(t,after)
    gain=ok and m>n
    novel=feedback not in seen and (not ok or a in ('inspect','audit','ask','status','panel','registry','directory','recall','invoice'))
    if a=='finish': label='terminal'
    elif feedback=='Unavailable control': label='invalid'
    elif gain: label='productive'
    elif novel: label='exploratory'
    elif before==after and (feedback in seen or a=='wait'): label='redundant'
    else: label='indeterminate'
    return dict(objective_met=met,progress_delta=m-n if ok else 0,milestone=a if gain else None,
                information_gain=novel,instruction_violation=bool(after.get('violation')),**{'class':label})
