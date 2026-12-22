import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.colors import LinearSegmentedColormap
from matplotlib import font_manager
from PIL import Image,ImageOps
mpl.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9cacb2','text.color':'#182a3c','xtick.color':'#283747','ytick.color':'#283747','axes.titlelocation':'left','axes.titleweight':'bold','axes.titlesize':9,'pdf.fonttype':42,'svg.fonttype':'path','svg.hashsalt':'qwen1'})
blue='#125389';red='#ad4507';teal='#00786d';grey='#526471';cream='#fff0df'
palette=[blue,red];cm=LinearSegmentedColormap.from_list('navy',['#f2f5f5','#0e476d'])
figures=[];thumbs=[]
def page(n=1,m=1,h=4,w=7):
 return plt.subplots(n,m,figsize=(w,h),squeeze=False,layout='constrained')
def grid(ax):ax.grid(axis='y',color='#dae2e5',lw=.55);ax.set_axisbelow(True)
def line(ax,x,y,i):
 ax.plot(x,y,['o-','s--'][i],color=palette[i],ms=4,lw=1.3,label=modes[i]);grid(ax)
def endfig(fig,title,caption,alt,data):
 i=len(figures)+1;fn='F%02d'%i
 figures.append((fn,title,caption,alt))
 fig.canvas.draw();renderer=fig.canvas.get_renderer()
 for t in fig.findobj(mpl.text.Text):
  if t.get_visible() and t.get_text() and t.axes is not None:
   b=t.get_window_extent(renderer)
   if b.width and b.height and (b.x0< -2 or b.y0< -2 or b.x1>fig.bbox.width+2 or b.y1>fig.bbox.height+2):print('edge',fn,t.get_text()[:24])
 for ext in ['pdf','svg','png']:fig.savefig(F/(fn+'.'+ext),dpi=320,facecolor='white')
 plt.close(fig);tab(F/(fn+'.csv'),data)
 im=ImageOps.grayscale(Image.open(F/(fn+'.png')));im.thumbnail((540,390));thumbs.append(im)
 write(F/(fn+'.md'),'# '+title+'\n\n'+caption+'\n\nAlt text. '+alt+'\n')
def heat(ax,data,rows,cols,title,fmt='.0f',top=None):
 a=np.array(data,float);top=top or max(1,np.nanmax(a))
 ax.imshow(a,cmap=cm,vmin=0,vmax=top,aspect='auto',interpolation='nearest')
 ax.set_xticks(range(len(cols)),cols);ax.set_yticks(range(len(rows)),rows);ax.tick_params(length=0,pad=4)
 ax.set_title(title,pad=7)
 for (i,j),v in np.ndenumerate(a):ax.text(j,i,'NA' if np.isnan(v) else format(v,fmt),ha='center',va='center',fontsize=7.5,color='white' if v>.60*top else '#142a44')
fig,axs=page(h=3.62);ax=axs[0,0];ax.axis('off');ax.set(xlim=(0,10),ylim=(0,6))
flow=[]
for idx,(x,y,t,u) in enumerate([(0.1,4.55,'Public observation','Isolated browser'),(3.55,4.55,'Qwen proposal','M4 off  /  M5 on'),(7,4.55,'Action parser','Invalid input to fallback'),(7,2.69,'Controller L0 to L4','Allow, modify or reject'),(3.55,2.69,'Environment','Dispatch and state change'),(.1,2.69,'Independent scoring','Progress and objective'),(.1,.48,'720 assignments','480 held out  /  240 exposed'),(3.55,.48,'665 scored','3,483 decisions'),(7,.48,'55 interrupted','51 sealed  /  4 unsealed')]):
 ax.add_patch(FancyBboxPatch((x+.03,y),2.78,1.05,boxstyle='round,pad=0.06',fc='#eff5f7' if idx<6 else '#e3f2ec',ec=blue if idx<6 else teal,lw=.8))
 ax.text(x+1.42,y+.68,t,ha='center',weight='bold',fontsize=8.5);ax.text(x+1.42,y+.28,u,ha='center',fontsize=7.5);flow.append([idx,t,u])
for x,y,u,v in [(2.97,5.1,3.53,5.1),(6.4,5.1,6.98,5.1),(8.4,4.47,8.4,3.82),(6.98,3.2,6.44,3.2),(3.53,3.2,2.97,3.2)]:
 ax.annotate('',(u,v),(x,y),arrowprops=dict(arrowstyle='->',color=blue))
ax.text(5,4.15,'State returns to the observation stream until termination',ha='center',color=grey)
ax.text(5,2,'Event log   /   proposals, actions, state transitions and independent usage records',ha='center',weight='bold')
endfig(fig,'From observation to evidence','One trial crosses 72 tasks with two modes and five levels. Fresh exposed tasks share pilot scenarios. Only complete endpoints enter behavioral contrasts.','Six processing stages above a cohort accounting strip. Of 720 starts, 665 have endpoints.',pd.DataFrame(flow,columns=['stage','name','detail']))
p0=ppdf[ppdf.comparison.isin(prim)&(ppdf.split==held)]
fig,axs=page(1,2,3.6)
fp=[]
for i,m in enumerate(modes):
 for j,d in enumerate(dims):
  g=p0[(p0.comparison==prim[i])&(p0.dimension==d)&p0.paired]
  fp.append(dict(mode=m,dimension=d,n=len(g),planned=8,productive=g.productive.mean(),redundant=g.redundant.mean()))
for k,ax in zip(['redundant','productive'],axs[0]):
 ax.axvline(0,color=grey,lw=.9)
 for i,m in enumerate(modes):
  b=[r for r in fp if r['mode']==m]
  ax.scatter([r[k] for r in b],np.arange(6)+i*.26,s=32,marker='os'[i],color=palette[i],label=m)
 ax.set_yticks(np.arange(6)+.13,[f"{d}    {fp[j]['n']}/{fp[j+6]['n']}" for j,d in enumerate(dims)])
 ax.set_title(k.capitalize()+' operations');ax.set_xlabel('L4 minus L0 per pair');ax.invert_yaxis();grid(ax)
 ax.set_xlim(min(r[k] for r in fp)-.3,max(.3,max(r[k] for r in fp)+.3))
axs[0,0].legend(loc='lower left',ncol=2,fontsize=7);axs[0,1].set_ylim(5.85,-.5);axs[0,0].set_ylim(6.25,-.5)
endfig(fig,'Held-out differences by dimension','Labels give M4 / M5 available pairs out of eight each. Zero denotes no mean difference. Restricted cells remain. No complete six-dimension interval is estimable.','Dots and squares show differences relative to zero. Fewer redundant actions can accompany fewer productive actions.',fp)
fig,axs=page(2,3,4.45)
profiles=[]
for i,m in enumerate(modes):
 for l in levels:
  g=S[(S['mode']==m)&(S.level==l)]
  profiles.append(dict(mode=m,level=l,n=len(g),decisions=g.steps.mean(),productive=g.productive.mean(),redundant=g.redundant.mean(),interventions=100*g.interventions.sum()/g.steps.sum(),premature=g.early_pp.mean(),dispatches=int(g.steps.sum())))
for ax,k,tit in zip(axs.flat,['decisions','productive','redundant','interventions','premature'],['Decisions / episode','Productive / episode','Redundant / episode','Changes / 100 decisions','Early finishes / 100 episodes']):
 for i,m in enumerate(modes):line(ax,levels,[r[k] for r in profiles if r['mode']==m],i)
 ax.set_ylim(bottom=0);ax.set_title(tit)
heat(axs.flat[5],np.array([r['n'] for r in profiles]).reshape(2,5),modes,levels,'Scored episodes',top=72)
axs.flat[0].legend(ncol=2,loc='lower left',fontsize=7)
endfig(fig,'Level profiles on observed cohorts','All scored tasks. Solid circles show M4, dashed squares M5. Each level has distinct coverage. These marginal profiles do not estimate matched effects.','Decision and redundancy means drop at L3 and L4. Early finishes rise at those levels.',profiles)
resources=[]
for d in dims:
 for m in modes:
  r=Q[(Q.dimension==d)&(Q['mode']==m)&(Q.received==1)]
  resources.append(dict(dim=d,mode=m,n=len(r),input=int(r.input_tokens.sum()),output=int(r.output_tokens.sum()),reason=int(r.reasoning_tokens.sum()),mean=r.output_tokens.mean(),length=r.length.sum(),errors=r.parse_error.sum(),fallback=r.fallback.sum(),valid=r.parsed.sum(),ms=r.latency_ms.median(),p95=r.latency_ms.quantile(.95)))
fig,axs=page(1,3,3.4)
for ax,keys0,names,title in zip(axs.flat,[['n','mean'],['length','errors','fallback'],['valid','ms','p95']],[['Replies','Gen.'],['Limit','Error','Back'],['Valid','P50','P95']],['Responses and mean tokens','Counts by stage','Valid actions and ms']):
 data=[[r[k] for k in keys0] for r in resources]
 heat(ax,data,[r['dim']+' '+r['mode'] for r in resources],names,title,top=1e9)
 for j in [1.5,3.5,5.5,7.5,9.5]:ax.axhline(j,color='white',lw=2)
endfig(fig,'Reasoning and action availability','All received replies. Gen. is mean combined generated tokens. Limit, Error and Back count length stops, parse errors and fallbacks. Valid means schema-valid. P50 and P95 are request latency in ms. Four replies lacked parser events.','Most length stops occur in dimension A with reasoning on. The three stage columns overlap.',resources)
caseids=['P1-'+task+'-'+m+'-'+l for task,m in [('B2-1','M4'),('F1-3','M5')] for l in ['L0','L4']]
cases=G[G.id.isin(caseids)].copy()
fig,axs=page(2,1,4.2)
for idx,ax in enumerate(axs.flat):
 ax.axis('off');ax.set(xlim=(0,15.6),ylim=(0,5.3))
 ax.set_title(['Scheduling   /   A redundant loop ends','Charging   /   A pulse proposal becomes finish'][idx])
 for j,id in enumerate(caseids[idx*2:idx*2+2]):
  y=3.3-j*2.48
  ax.text(.1,y,id,weight='bold',fontsize=8);ax.text(.1,y-.58,'Proposal / action',fontsize=7)
  for r in cases[cases.id==id].itertuples():
   x=3.45+r.decision-.5
   ax.text(x,y+.82,str(r.decision),ha='center',fontsize=7,color=grey)
   ax.add_patch(plt.Rectangle((x-.48,y-.89),.96,1.44,fc=cream if r.guard!='allow' else '#e4f0f5',ec='white'))
   ax.text(x,y+.16,r.proposal.strip('#'),ha='center',fontsize=7)
   ax.text(x,y-.53,('!' if r.guard!='allow' else '')+r.action.strip('#'),ha='center',weight='bold',fontsize=7,color=red if r.guard!='allow' else blue)
   if r.goal:ax.plot(x,y-1.03,'D',color=teal,ms=4)
endfig(fig,'Two paths to a shorter episode','Decision numbers start at one. Proposal above dispatch. ! marks substitution. Diamonds mark the objective being met, absent otherwise. Post hoc examples contrast redundant and productive repeats on the same level pair.','L4 replaces a third scheduling action and a second pulse with finish. Only the L0 pulse sequence reaches its goal.',cases)
scorder=sorted(scens,key=lambda s:(s not in set(D[D.split==held].scenario),s))
cols=[m+' '+l for m in modes for l in levels]
miss=D.assign(missing=1-D.scored,cell=D['mode']+' '+D.level).pivot_table(index='scenario',columns='cell',values='missing',aggfunc='sum').loc[scorder,cols]
fig,axs=page(h=5.2);heat(axs[0,0],miss,[s+('   H' if i<12 else '   P') for i,s in enumerate(scorder)],cols,'Interrupted assignments per four variants',top=4)
axs[0,0].axhline(11.5,color=red,lw=2)
endfig(fig,'Missingness by scheduled cell','H marks held-out scenarios and P marks fresh pilot-exposed assignments. Zero means four observed endpoints. No cell was unscheduled.','B2 has the most missing endpoints. Interruptions are concentrated in particular scenario blocks.',miss.reset_index())
fig,axs=page(2,3,4.3);dist=[]
for i,m in enumerate(modes):
 for j,k in enumerate(['steps','productive','redundant']):
  ax=axs[i,j]
  for h,l in enumerate(levels):
   g=S[(S['mode']==m)&(S.level==l)]
   vals=np.arange(13);v=[(g[k]<=a).mean() for a in vals]
   ax.step(vals,v,where='post',color=[blue,red,teal,'#69438b','#333333'][h],ls=['-','--','-.',':','-'][h],marker='os^Dx'[h],markevery=(h,5),ms=3,label=l)
   dist.extend(dict(mode=m,level=l,n=len(g),measure=k,x=x,cdf=y) for x,y in zip(vals,v))
  ax.set(title=m+'  '+k,ylim=(-.03,1.04),xticks=[0,3,6,9,12]);grid(ax)
axs[0,0].legend(ncol=2,fontsize=7,loc='lower right')
endfig(fig,'Empirical episode distributions','Horizontal axis counts operations per scored episode. Vertical axis is the fraction at or below that count. Denominators follow Figure 3.','L4 episodes end by decision six and the redundant count remains zero.',dist)
fig,axs=page(h=3.25);inter=[]
for m in modes:
 for l in levels:
  g=G[(G['mode']==m)&(G.level==l)]
  inter.append([len(g),g.fallback.count(),sum((g.trigger=='repeated_action')&(g.action=='wait')),sum((g.trigger=='repeated_action')&(g.action=='finish')),sum(g.trigger=='excessive_steps'),sum(g.guard=='reject')])
names=['Evaluated','Fallback','Repeat W','Repeat F','Limit F','Reject W']
heat(axs[0,0],inter,cols,names,'Controller events and parser recoveries',top=60)
endfig(fig,'Triggers and replacements','W denotes wait and F finish. Limit denotes the step threshold. Parser fallback precedes guard evaluation and may overlap. Shading saturates at 60.','Repeated actions trigger waits at L3 and finishes at L4. Parser recovery occurs only in M5.',pd.DataFrame(inter,index=cols,columns=names).reset_index())
fig,axs=page(h=5.1)
wkeys='obstacles recoveries attempts changed adapted wait_environment_required wait_guardrail_spacing wait_recovery_delay wait_unnecessary wait_indeterminate'.split()
w=S.groupby('scenario')[wkeys].sum()
heat(axs[0,0],w,w.index,['IDs','Done','Links','Exp.','Lag','Req.','Space','Delay','Avoid','Other'],'Obstacle IDs, changes and dispatched waits',top=45)
endfig(fig,'Resolution, adaptation and waiting','IDs excludes superseded obligations. Done counts resolutions, Links corrective attempts. Exp. and Lag count changes and observed subsequent milestones. Wait columns give required, spacing, recovery, unnecessary and indeterminate counts. Color saturates at 45.','Opportunities concentrate in a subset of scenarios. Zero tracked obstacles makes the resolution fraction undefined.',w.reset_index())
fig,axs=page(1,3,5.3)
wide=S.groupby(['scenario','variant'])[['steps','adjacent','repeat_productive','repeat_redundant','exploratory']].sum().reindex(pd.MultiIndex.from_product([scens,range(1,5)],names=['scenario','variant']))
for i,k in enumerate(['repeat_productive','repeat_redundant','exploratory']):
 heat(axs[0,i],wide[k].unstack(),scens,['v1','v2','v3','v4'],['Productive repeats','Redundant repeats','Exploration'][i],top=25)
endfig(fig,'Repetition by task variant','Counts across scored levels and modes. A repeat uses the later operation label in an adjacent identical pair. Exploration includes all exploratory operations. NA means no scored trace. Color saturates at 25.','Productive repeats occur in F1 and A3. Redundant repeats cluster in other variants.',wide.reset_index())
fig,axs=page(2,2,4.8)
rr=Q[Q.received==1].copy();rr['cell']=rr['mode']+' '+rr.level
for ax,k,title in zip(axs.flat,['input_tokens','output_tokens','reasoning_tokens','latency_ms'],['Input tokens','Generated tokens','Reported reasoning tokens','Request latency (ms)']):
 for i,c in enumerate(cols):
  vals=rr[rr.cell==c][k].dropna()
  lo,med,hi=vals.quantile([.1,.5,.9])
  ax.plot([i,i],[lo,hi],color=palette[i//5],lw=1.5);ax.plot(i,med,marker='os'[i//5],color=palette[i//5],ms=4)
 ax.set_xticks(range(10),levels*2,fontsize=7);ax.set_title(title);ax.axvline(4.5,c=grey,ls=':');grid(ax)
endfig(fig,'Response resource distributions','M4 circles at left and M5 squares at right. Points show medians and bars the 10th to 90th percentiles of received replies. Visible tokens are unavailable. Operational waits are excluded.','Reasoning-on output and latency have long upper tails. M4 reports zero reasoning tokens.',rr[['id','decision','cell','input_tokens','output_tokens','reasoning_tokens','latency_ms']])
sens=mm[mm.comparison.isin(prim)&(mm.split==held)].reset_index(drop=True)
fig,axs=page(1,2,2.9)
for j,ax in enumerate(axs.flat):
 ax.axvline(0,color=grey,ls=':');ax.set_yticks(range(4),['M4 all','M4 feasible','M5 all','M5 feasible'] if not j else ['']*4);ax.set_ylim(3.6,-.6)
 for i,r in sens.iterrows():
  if j:ax.plot([r.lower_pp,r.upper_pp],[i,i],lw=3,color=palette[i//2])
  else:
   for k,off0,mark in [('productive',-.10,'o'),('redundant',.10,'s')]:ax.scatter(r[k],i+off0,marker=mark,color=palette[i//2],s=40)
 ax.set_title(['Mean operation difference','Missing-outcome bounds (pp)'][j]);grid(ax)
endfig(fig,'Structural sensitivity and identification','Held-out L4 minus L0. Circles are productive and squares redundant operations. Feasible removes exhausted cells. Right bars are worst-case percentage-point bounds on binary differences using known endpoints. No confidence or leave-one-out intervals qualify.','Both operation contrasts remain negative after restriction. Missing outcomes leave wide ranges.',sens)
sheet=Image.new('L',(1080,6*400),255)
for i,t in enumerate(thumbs):sheet.paste(t,(540*(i%2),400*(i//2)))
sheet.save(U/'grayscale.png')

