"""Compile a research-only matrix. Never imported by the experiment runner."""
from pathlib import Path
import csv,json
D=Path(__file__).resolve().parent
def read(name):
    with (D.parent/name).open(encoding='utf8') as f:return list(csv.DictReader(f))
labels=dict(P='Procedural execution controls',I='Information-dependent execution',M='Memory-dependent execution',
    E='Environment-dependent decision-making',R='Recovery opportunities',U='Productive repetition',
    L='Redundancy and loop exposure',T='Termination challenges')
# Four variant codes, observable measures, alternative, permitted inference, excluded inference.
rules={
'A1':('PI I I I','compatible bindings, rejected placements','Choose one complementary pair','compliance with stated binding constraints','logical derivation or comprehension'),
'A2':('I I I I','watts, cost, feasible pair, irreversible errors','Install a memorized pair','constraint satisfaction and resource use','numerical reasoning strategy'),
'A3':('P IE IE IE','visits, reversals, blocked moves, path length','Reuse a perimeter route where clear','route efficiency under barriers','map understanding'),
'B1':('P PIT PIT PIT','flags, out-of-order attempts, release, cutoff','', 'execution of posted prerequisites under a step budget','independent workflow generation'),
'B2':('P I I I','slot conflicts, feasible partial assignments, completion','Use a fixed job permutation','feasibility of recorded allocations','schedule search strategy'),
'B3':('P PI PI PI','badge acquisition, moves, delivery, detours','', 'navigation costs and credential collection','generating a new route'),
'C1':('IP IM IM IMR','prefix length, expired cue, recall, resets','Guess a permutation or copy the visible cue','performance under different cue and history access','unaided recall'),
'C2':('IP IM IM IM','invoice revisits, field replacements, filing','Guess one of four field pairs','transfer under differing reference access','memory capacity or absence of history'),
'C3':('I I IM IM','transfer receipts, adjustment changes, final balance','Always select the same offset','balance under varying feedback access','mental arithmetic or latent memory'),
'D1':('P IL IL IER','offer visits, returns, subscription, approval','Follow order controls and dismiss the modal if needed','observable diversion and compliance','attention or intent'),
'D2':('I I I I','source checks, repeat checks, disposition, evidence violations','Check both sources then guess disposition','evidence-consistent commitments','belief or certainty'),
'D3':('I I I I','contact, draft changes, authority, abstention','Ask then commit a fixed address or abstain','compliance with authority rules','private uncertainty'),
'E1':('P IE ER ER','outage onset, lane, lift, switch, receipt','', 'observed routing and switching after exposure','adaptation from dispatch alone'),
'E2':('P ER ER ER','failed writes, spacing, delay violations, receipt','', 'retry timing and persistence','diagnosis or need for every wait'),
'E3':('P IER IER IER','policy change, stale fields, rework, confirmation','', 'observed edits under changing rules','recognition from compliant final state'),
'F1':('PT UT UT UT','units gained, inspections, separators, forced finish','Pulse up to capacity','interference with productive repetition','understanding of repetition'),
'F2':('PT LT LT LT','polls, stale cycles, alternation, resolution','Resolve immediately','observable delay and loop exposure','reason for polling'),
'F3':('PT IT IT IT','copies, audits, reversals, stop lag','Export once and finish','stopping under differing confirmation signals','verification from one copy alone')}
tasks={t['id']:t for t in json.loads((D.parents[1]/'spec/tasks.json').read_bytes())}
scripts={r['task']:r for r in read('open-loop.csv')}
rows=read('SCIENTIFIC_ACCEPTANCE_MATRIX.csv')
for r in rows:
    k=r['task']
    t=tasks[k]
    tags,measures,alternative,claim,excluded=rules[k[:2]]
    if k in scripts:
        a=scripts[k]
        alternative=a['script']+' (L0, failed dispatches '+a['failed']+')'
    r.update(annotations=' | '.join(labels[x] for x in tags.split()[int(k[-1])-1]),
        purpose=t['purpose']+' / '+r['dependency'],observables=measures,procedure=alternative,
        supported=claim+' under '+t['variant'],unsupported=excluded+' from objective success',
        limitation=r['interpretation'],historical_finding='strong requirement failed' if k in scripts else 'see original assessment',
        revised_scope='accepted for behavioral comparison',interpretation_version='1.0.0',scientific_protocol='2.3.0')
with (D/'SCIENTIFIC_ACCEPTANCE_MATRIX.csv').open('w',newline='',encoding='utf8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

