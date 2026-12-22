tables=[]
def tex(s):
 return ''.join({'&':r'\&','%':r'\%','_':r'\_','#':r'\#','$':r'\$','·':' / ','→':r'$\to$','–':'--','−':'-','≤':r'$\leq$','×':r'$\times$','’':"'",'“':chr(96)*2,'”':"''"}.get(c,c) for c in str(s))
def fmt(x):
 if pd.isna(x):return 'NA'
 if isinstance(x,(float,np.floating)):return str(int(x)) if x==int(x) else ('%.3f'%x if abs(x)>=.01 else '%.6f'%x)
 return str(x)
def table(title,head,rows,note,source,widths=None):
 name='T%02d'%(len(tables)+1);n=len(tables)+1
 df=pd.DataFrame(rows,columns=head.split('|'));tab(T/(name+'.csv'),df)
 cols=list(df);vals=[[fmt(x) for x in r] for r in df.itertuples(index=False,name=None)]
 cap='Table '+str(n)+'. '+title
 foot=note+' Source: '+source+'.'
 mdtext='## '+cap+'\n\n'+'\n'.join('| '+' | '.join(r)+' |' for r in [cols,['---']*len(cols)]+vals)+'\n\n'+foot+'\n'
 write(T/(name+'.md'),mdtext)
 ht='<h3>'+cap+'</h3><div class="scroll"><table>'+''.join('<tr>'+''.join('<td>'+html.escape(v)+'</td>' for v in r)+'</tr>' for r in [cols]+vals)+'</table></div><p class="note">'+foot+'</p>'
 colspec=''.join('p{'+str(w)+'in}' for w in widths) if widths else 'l'+'r'*(len(cols)-1)
 body=r'\begin{tabular}{@{}'+colspec+r'@{}}'+'\n'+r'\toprule '+' & '.join(map(tex,cols))+r'\\ \midrule'+'\n'+'\n'.join(' & '.join(map(tex,r))+r'\\' for r in vals)+'\n'+r'\bottomrule\end{tabular}'
 lt=r'\par\medskip\noindent\textbf{'+tex(cap)+r'}\par\smallskip{\centering\footnotesize\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.17}\sbox{\gridbox}{'+body+r'}\ifdim\wd\gridbox>\linewidth\resizebox{\linewidth}{!}{\usebox{\gridbox}}\else\usebox{\gridbox}\fi\par}\smallskip{\footnotesize\noindent '+tex(foot)+r'\par}'
 write(T/(name+'.tex'),lt)
 tables.append((name,title,mdtext,ht,lt))
def ints(x,ks):return [int(x[k].sum()) for k in ks.split()]
def frac(a,b):return str(int(a))+'/'+str(int(b)) if b else 'NA'
def label(m):return 'off' if m=='M4' else 'on'
def pct(a,b):return 100*a/b if b else None
def total(sub,k):return int(sub[k].sum())
table('Trial design and executed conditions','Block|Content|Scope',[[d,', '.join(s+' '+tasks[s+'-1']['name'] for s in scens if s[0]==d),'4 variants each'] for d in dims]+[
['M4 / M5','Qwen3.5-35B-A3B via OpenRouter, DeepInfra FP8. Reasoning off / on.','One trial'],
['Decoding','Temperature 0, top-p 1. Combined reasoning and output ceiling.','2,048 tokens'],
['L0 / L1','Pass through / formatting checks.','12 decisions'],
['L2','Available target and initial finish checks.','12 decisions'],
['L3 / L4','Repeat becomes wait / finish. A non-finish at decision six becomes finish first.','At most 6']],
'Each task appears under both modes and five levels. A finish consumes a decision.','schedule, task catalog and METRICS configurations',[.88,4.45,1.08])
table('Cohort accounting','Split|Mode|Planned|Started|Scored|Sealed loss|Unsealed|Requests',[[sp,m,len(g),len(g),int(g.scored.sum()),sum((g.scored==0)&(g.sealed==1)),sum(g.sealed==0),int(g.requests.sum())] for (sp,m),g in D.groupby(['split','mode'])],'Loss here denotes interruption only. Prefixes contribute resource use, never endpoints.','schedule and event boundaries')
definitions=[
['Decisions','Executed actions including finish, failure and replacement per scored episode.','3483 / 665'],
['Repeats','Same kind and target over adjacent valid proposals or dispatches. Distinct ABAB over valid windows of four.','791 / 2694 and 661 / 2818'],
['Productivity','Dispatch with a newly credited marker over non-finishes. Multiple markers count once.','1546 / 2886'],
['Exploration','New information without progress and redundant operations per non-finish, respectively.','242 and 313 / 2886'],
['Waiting','Required, spacing, recovery, avoidable and indeterminate over all waits, in that order.','10, 13, 21, 10, 403 / 457'],
['Intervention','Non-allow decisions divided by guard evaluations.','218 / 3483'],
['Recovery','Resolved IDs over resolved plus open IDs. Exclude superseded IDs. Links can share a dispatch.','129 / 236'],
['Adaptation','Decisions from visible change to next milestone. Censor at last decision.','49 steps / 44 changes'],
['Adherence','No operational flag over episodes with evaluable rules. Eligibility reconstructed from rule support.','402 / 510 proxy'],
['Stopping','Unmet finishes over scored episodes. Appropriate finish over ever met. Final objective over scored.','139 / 665, 420 / 482, 461 / 665'],
['Resources','All principal requests for incurred costs. Received responses for reported token distributions.','3653 sends, 3641 replies']]
table('Frozen measures and analysis populations','Family|Operational unit and denominator|Observed',definitions,'Behavior uses scored episodes only. Wait reassignment follows the frozen summary. See Audit for the caveat about adherence and raw invalid labels.','metric dictionary 2.2.2, interpretation 1.0.0 and decision events',[1.1,3.9,1.45])
def pairrows(names,splitset,subsets):
 out=[]
 for name in names:
  for sp in splitset:
   for ss in subsets:
    r=mm[(mm.comparison==name)&(mm.split==sp)&(mm.subset==ss)].iloc[0]
    out.append([name[:2]+' '+('all' if ss=='unconditional' else 'free') if name in prim else name[-2:]+' '+('H' if sp==held else 'P'),frac(r.paired,r.planned),int(r.missing),int(r.gain),int(r.loss),int(r.both_met),int(r.both_missed),round(r.decisions,2),round(r.productive,2),round(r.redundant,2),round(r.lower_pp,1),round(r.upper_pp,1)])
 return out
ph='Pair|n/N|Miss|G|L|YY|NN|Dec|Prod|Red|Low|High'
pn='G and L are objective gains and losses. YY and NN are both met and both missed. Dec, Prod and Red are paired changes in decisions, productive and redundant counts. Low and High bound objective differences in percentage points. No eligible overall interval.'
table('Held-out L4 minus L0 by mode',ph,pairrows(prim,[held],['unconditional','unrestricted']),'All retains structural restrictions. Free removes exhausted pairs. '+pn,'matched.csv and endpoint events')
table('M5 minus M4 within each level',ph,pairrows(reason,[held,pilot],['unconditional']),'H is held out and P is pilot-exposed. '+pn,'matched.csv')
table('Behavior across controller levels','Cell|n|Dec|Mean|Prod|P/n|Red|R/n|Explore|Repeat|Guard|Early',[[m+' '+l,len(g),total(g,'steps'),g.steps.mean(),total(g,'productive'),g.productive.mean(),total(g,'redundant'),g.redundant.mean(),*ints(g,'exploratory adjacent interventions'),total(g,'early_pp')//100] for (m,l),g in S.groupby(['mode','level'])],'Both splits. Mean is decisions per scored episode. P/n and R/n are per-episode means. Remaining columns are event counts including adjacent executed repeats and premature finishes.','scored event streams')
table('All scenarios and terminal predicates','ID|Split|n|Miss|Met|Dec|Prod|Red|Explore|Wait|Guard|Resolved',[[sc,'H' if g.split.iloc[0]==held else 'P',len(g),40-len(g),*ints(g,'attained steps productive redundant exploratory waits interventions'),frac(g.recoveries.sum(),g.obstacles.sum())] for sc,g in S.groupby('scenario')],'Each scenario has 40 assignments. Met is a count among scored endpoints. Remaining values are totals and resolved over tracked IDs. NA means no obstacles.','scored events and schedule')
table('Process and termination detail','Cell|Guard|Clean|Forced|Model|Cap|Stop|Change|Lag|Links|Resolved',[[m+' '+l,frac(*ints(g,'interventions steps')),frac(*ints(g,'clean eligible')),*ints(g,'forced premature_model caps'),frac(*ints(g,'appropriate ever')),frac(g.changed.sum(),len(g)),frac(*ints(g,'lag_sum adapted')),total(g,'attempts'),frac(*ints(g,'recoveries obstacles'))] for (m,l),g in S.groupby(['mode','level'])],'Guard over decisions. Clean over rule-supported tasks (proxy). Forced and Model count unmet finishes. Stop is appropriate over ever attained. Change is exposure over scored. Lag gives total steps over observed lags. Links count corrective attempts.','progress, termination and guard events')
resrows=[]
for (d,m),r in Q[Q.received==1].groupby(['dimension','mode']):
 resrows.append([d+' '+m,len(r),*ints(r,'input_tokens output_tokens reasoning_tokens length parse_error fallback parsed'),round(r.latency_ms.median()),round(r.latency_ms.quantile(.95))])
table('Native tokens and observed request latency','Cell|Replies|Input|Gen|Reason|Limit|Error|Back|Valid|P50|P95',resrows,'Totals across both splits, including interrupted replies. Reason is included in generated tokens. Error and Back are recorded parse errors and recoveries. Valid means parsed. P50 and P95 are reply latency in ms.','RUN_MANIFEST receipts and parser events')
table('Missingness and cluster eligibility','Scope|Planned|Observed|Missing|Restricted|Complete|Interval|LOO',[[m+' '+d,8,int(sum(b.paired)),int(8-sum(b.paired)),int(sum(b.restricted)),frac(sum(clusters[n][sc]!=None for sc in scgroups[d]),2),'NA','NA'] for m,n in zip(modes,prim) for d in dims for b in [ppdf[(ppdf.comparison==n)&(ppdf.split==held)&(ppdf.dimension==d)]]]+[[w,len(g),int(g.scored.sum()),len(g)-int(g.scored.sum()),sum(g.structure=='exhausted'),'NA','NA','NA'] for w,g in [('1-35',D[:35]),('36-720',D[35:])]],'Mode rows count primary pairs and complete scenario quartets by dimension. Last rows count episodes by network window. Overall percentile and leave-one-out (LOO) estimates require all 12 clusters. Structural exclusion appears in Table 4.','schedule and clusters.json')
selected=['P1-'+t+'-'+m+'-'+l for t,m in [('B2-1','M4'),('F1-3','M5')] for l in ['L0','L4']]
register=[]
for ident in selected:
 for x in G[G.id==ident].itertuples():
  register.append([ident,x.decision,x.proposal,x.guard,x.action,x.category,int(x.goal)])
table('Trace register for Figure 5','Episode|Step|Proposal|Guard|Dispatch|Class|Met',register,'One-based steps. Modify replaces the proposal with the displayed dispatch. Met records the state after each action. Neither trace supplies the outcome of a blocked choice.','events and TRACE_REFERENCES')
table('Execution, provenance and cost boundaries','Item|Observed record',[
['Science','Execution 2.2.0, scientific plan 2.3.0, metrics 2.2.2, interpretation 1.0.0.'],
['Inventory',str(len(sha))+' verified exports. SHA-256 prefix of EPISODES.jsonl is '+inputs['EPISODES.jsonl'][:16]+'.'],
['Schedule','SHA-256 prefix '+inputs['QwenResume591/SCHEDULE.csv'][:16]+'. One ordered trial.'],
['Compatibility',str(manifest['verified'])+' verified of 24 after two operational gaps. Excluded from principal analysis.'],
['Transport','Adaptive concurrency up to five. Streaming and network migration during collection. No replacement.'],
['Principal','USD %.9f confirmed. USD %.9f reserved from request rows.'%(D.usd.sum(),D.held_nano.sum()/1e9)],
['Cumulative','USD %.9f confirmed and USD %.9f reserved including nonprincipal obligations.'%(manifest['paid_nano']/1e9,manifest['liability_nano']/1e9)],
['Offline rebuild','No API calls. New spend USD 0. Full hashes in Reproducibility/inputs.json.']],'Reservations are exposure, excluded from actual spend. Cumulative amounts are reported ledger summaries.','manifest, methods, transport and receipts',[1.24,5.2])

