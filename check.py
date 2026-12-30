import csv, collections
rows=list(csv.DictReader(open('/home/hatch/workspace/torodo-task4/torodo-devops-task-4/history/canary_metrics.csv')))
out={r['run_id']:r['outcome'] for r in csv.DictReader(open('/home/hatch/workspace/torodo-task4/torodo-devops-task-4/history/outcomes.csv'))}
# aggregate per run, minute, group
agg=collections.defaultdict(lambda:[0,0])
for r in rows:
    k=(r['run_id'],int(r['minute']),r['group'])
    agg[k][0]+=int(r['requests']); agg[k][1]+=int(r['errors_5xx'])
runs=sorted(out)
def decide(run, ratio, min_req):
    mins=sorted({m for (rn,m,g) in agg if rn==run})
    for m in mins:
        b=agg.get((run,m,'baseline')); c=agg.get((run,m,'canary'))
        if not b or not c: continue
        if c[0]>=min_req:
            br=b[1]/b[0] if b[0] else 0; cr=c[1]/c[0] if c[0] else 0
            if cr>ratio*max(br,0.001) and cr>0.01:
                return 'stop'
    return 'go on'
for ratio,min_req in [(2,200),(1.5,200),(3,200),(2,100)]:
    bad_stopped=sum(1 for r in runs if out[r]=='bad' and decide(r,ratio,min_req)=='stop')
    bad=sum(1 for r in runs if out[r]=='bad')
    good_stopped=sum(1 for r in runs if out[r]=='good' and decide(r,ratio,min_req)=='stop')
    print(ratio,min_req,'bad stopped',bad_stopped,'/',bad,'good stopped by mistake',good_stopped)
# tests
assert decide('R01',2,200) in ('stop','go on')
print('R01',decide('R01',2,200),out['R01'])
print('bad runs',[r for r in runs if out[r]=='bad'])

# cumulative version
def decide_cum(run, ratio, min_req, floor):
    mins=sorted({m for (rn,m,g) in agg if rn==run})
    brq=bre=crq=cre=0
    for m in mins:
        b=agg.get((run,m,'baseline')); c=agg.get((run,m,'canary'))
        if b: brq+=b[0]; bre+=b[1]
        if c: crq+=c[0]; cre+=c[1]
        if crq>=min_req and brq:
            if cre/crq>ratio*max(bre/brq,0.0005) and cre/crq>floor:
                return 'stop'
    return 'go on'
for ratio,min_req,floor in [(2,500,0.005),(1.5,500,0.005),(2,1000,0.003),(1.5,1000,0.003),(3,500,0.01)]:
    bs=sum(1 for r in runs if out[r]=='bad' and decide_cum(r,ratio,min_req,floor)=='stop')
    gs=sum(1 for r in runs if out[r]=='good' and decide_cum(r,ratio,min_req,floor)=='stop')
    print('cum',ratio,min_req,floor,'bad stopped',bs,'/10 good stopped',gs)
