"""Local scripted evaluation CLI, no remote transport."""
from dashboard import server
from reports import *
import argparse

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['serve','run','resume','report','index','inspect','replay','verify'])
    parser.add_argument('experiment',nargs='?')
    parser.add_argument('--port',type=int,default=8765)
    parser.add_argument('--mode',default='demo',choices=['demo','screening','pilot','held-out','full','custom','repeated'])
    parser.add_argument('--models',nargs='+',default=['reference'])
    parser.add_argument('--levels',nargs='+',choices=GUARDS)
    parser.add_argument('--tasks',nargs='+')
    parser.add_argument('--trials',type=int,default=1)
    parser.add_argument('--seed',type=int)
    parser.add_argument('--budget',default='0.1')
    parser.add_argument('--episode',type=int,default=0)
    args=parser.parse_args()
    if args.action=='serve':
        app=server(args.port)
        print('Scripted only http://127.0.0.1:'+str(app.server_port),flush=True)
        app.serve_forever()
    elif args.action=='verify':print('401 originals verified',verify())
    elif args.action=='run':
        f=prepare(plan(args.mode,args.models,args.tasks,args.levels,args.trials,args.budget,seed=args.seed))
        print(f,flush=True)
        print(execute(f)/'index.html')
    elif args.action=='index':index()
    else:
        if not re.fullmatch('[a-f0-9]{32}',args.experiment or ''):parser.error('supply experiment ID')
        f=RESULTS/args.experiment
        if not f.exists() and args.action in ('inspect','replay'):f=next((root/args.experiment for root in (PREVIOUS,ARCHIVE) if (root/args.experiment).exists()),f)
        if args.action=='resume':print(execute(f))
        if args.action=='inspect':print(encode(dict(plan=load(f),finance=financials(f),records=rows(f))))
        if args.action=='replay':
            for e in replay(list(saved(f))[args.episode]):
                print(encode(e))
        if args.action=='report':
            print(report(f)/'index.html')
            index()
if __name__=='__main__':main()
