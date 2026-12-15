"""Deterministic, safe OS-concept simulators. These never control host processes."""
from collections import deque


def _processes(items):
    if not isinstance(items, list) or not items or len(items) > 30:
        raise ValueError("Provide between 1 and 30 processes")
    out=[]
    for i,p in enumerate(items):
        name=str(p.get('name') or f'P{i+1}')[:20]
        arrival=int(p.get('arrival',0)); burst=int(p.get('burst',0)); priority=int(p.get('priority',1))
        if arrival < 0 or burst < 1 or burst > 10000 or priority < 0:
            raise ValueError("Arrival must be >= 0, burst 1..10000, priority >= 0")
        out.append({'pid':name,'arrival':arrival,'burst':burst,'priority':priority})
    return out


def cpu_schedule(payload):
    jobs=_processes(payload.get('processes'))
    algo=str(payload.get('algorithm','fcfs')).lower()
    q=max(1,min(100,int(payload.get('quantum',2))))
    remaining={p['pid']:p['burst'] for p in jobs}; start={}; finish={}; timeline=[]; t=0
    if algo in ('fcfs','sjf','priority'):
        pending=jobs[:]
        while pending:
            ready=[p for p in pending if p['arrival']<=t]
            if not ready:
                nt=min(p['arrival'] for p in pending); timeline.append({'start':t,'end':nt,'pid':'IDLE'}); t=nt; continue
            if algo=='fcfs': p=min(ready,key=lambda x:(x['arrival'],jobs.index(x)))
            elif algo=='sjf': p=min(ready,key=lambda x:(x['burst'],x['arrival']))
            else: p=min(ready,key=lambda x:(x['priority'],x['arrival']))
            pending.remove(p); start[p['pid']]=t; end=t+p['burst']; timeline.append({'start':t,'end':end,'pid':p['pid']}); t=end; finish[p['pid']]=t
    elif algo=='rr':
        pending=sorted(jobs,key=lambda x:x['arrival']); ready=deque(); idx=0
        while idx<len(pending) or ready:
            if not ready and idx<len(pending) and t<pending[idx]['arrival']:
                timeline.append({'start':t,'end':pending[idx]['arrival'],'pid':'IDLE'}); t=pending[idx]['arrival']
            while idx<len(pending) and pending[idx]['arrival']<=t: ready.append(pending[idx]); idx+=1
            p=ready.popleft(); start.setdefault(p['pid'],t); run=min(q,remaining[p['pid']]); end=t+run
            timeline.append({'start':t,'end':end,'pid':p['pid']}); t=end; remaining[p['pid']]-=run
            while idx<len(pending) and pending[idx]['arrival']<=t: ready.append(pending[idx]); idx+=1
            if remaining[p['pid']]: ready.append(p)
            else: finish[p['pid']]=t
    elif algo=='srtf':
        while len(finish)<len(jobs):
            ready=[p for p in jobs if p['arrival']<=t and remaining[p['pid']]>0]
            if not ready:
                nt=min(p['arrival'] for p in jobs if remaining[p['pid']]>0); timeline.append({'start':t,'end':nt,'pid':'IDLE'}); t=nt; continue
            p=min(ready,key=lambda x:(remaining[x['pid']],x['arrival'])); start.setdefault(p['pid'],t)
            # run to next arrival or completion
            next_arr=min([x['arrival'] for x in jobs if x['arrival']>t] or [10**12]); run=min(remaining[p['pid']],max(1,next_arr-t)); end=t+run
            timeline.append({'start':t,'end':end,'pid':p['pid']}); remaining[p['pid']]-=run; t=end
            if remaining[p['pid']]==0: finish[p['pid']]=t
    else: raise ValueError('Algorithm must be fcfs, sjf, srtf, priority or rr')
    rows=[]
    for p in jobs:
        tat=finish[p['pid']]-p['arrival']; wt=tat-p['burst']
        rows.append({'pid':p['pid'],'arrival':p['arrival'],'burst':p['burst'],'priority':p['priority'],'completion':finish[p['pid']],'turnaround':tat,'waiting':wt,'response':start[p['pid']]-p['arrival']})
    return {'algorithm':algo,'quantum':q if algo=='rr' else None,'timeline':timeline,'processes':rows,'averages':{'waiting':round(sum(x['waiting'] for x in rows)/len(rows),2),'turnaround':round(sum(x['turnaround'] for x in rows)/len(rows),2)}}


def page_replacement(payload):
    refs=payload.get('references',[]); frames=int(payload.get('frames',3)); algo=str(payload.get('algorithm','lru')).lower()
    if not 1 <= frames <= 10: raise ValueError('Frame count must be between 1 and 10')
    if not isinstance(refs,list) or not refs or len(refs)>100: raise ValueError('Provide 1..100 page references')
    refs=[int(x) for x in refs]
    memory=[]; last={}; fifo=deque(); steps=[]; faults=0
    for i,page in enumerate(refs):
        hit=page in memory; evicted=None
        if not hit:
            faults+=1
            if len(memory)>=frames:
                if algo=='fifo': victim=fifo.popleft()
                elif algo=='lru': victim=min(memory,key=lambda x:last.get(x,-1))
                elif algo=='optimal':
                    future=refs[i+1:]; victim=max(memory,key=lambda x:future.index(x) if x in future else float('inf'))
                else: raise ValueError('Algorithm must be fifo, lru or optimal')
                memory.remove(victim); evicted=victim
            memory.append(page)
            if algo=='fifo': fifo.append(page)
        last[page]=i
        steps.append({'reference':page,'frames':memory[:],'hit':hit,'fault':not hit,'evicted':evicted})
    return {'algorithm':algo,'frames':frames,'steps':steps,'page_faults':faults,'hits':len(refs)-faults,'fault_rate':round(faults/len(refs)*100,2)}


def banker(payload):
    alloc=payload.get('allocation'); maximum=payload.get('maximum'); available=payload.get('available')
    if not isinstance(alloc,list) or not alloc or len(alloc)>20 or not isinstance(maximum,list) or len(maximum)!=len(alloc): raise ValueError('Allocation and maximum matrices must have same 1..20 rows')
    n=len(alloc); m=len(available or [])
    if not 1<=m<=10 or any(len(r)!=m for r in alloc+maximum): raise ValueError('Matrices must have equal resource columns (1..10)')
    alloc=[[int(v) for v in r] for r in alloc]; maximum=[[int(v) for v in r] for r in maximum]; work=[int(v) for v in available]
    if any(v<0 for r in alloc+maximum for v in r) or any(v<0 for v in work): raise ValueError('Resource counts cannot be negative')
    need=[[maximum[i][j]-alloc[i][j] for j in range(m)] for i in range(n)]
    if any(v<0 for r in need for v in r): raise ValueError('Maximum cannot be less than allocation')
    finish=[False]*n; seq=[]
    while len(seq)<n:
        found=False
        for i in range(n):
            if not finish[i] and all(need[i][j]<=work[j] for j in range(m)):
                work=[work[j]+alloc[i][j] for j in range(m)]; finish[i]=True; seq.append(f'P{i}'); found=True
        if not found: break
    return {'safe':all(finish),'safe_sequence':seq if all(finish) else None,'need':need,'final_work':work,'message':'Safe state' if all(finish) else 'Unsafe state: no complete safe sequence found'}


def disk_schedule(payload):
    req=payload.get('requests',[]); head=int(payload.get('head',50)); size=int(payload.get('disk_size',200)); algo=str(payload.get('algorithm','sstf')).lower(); direction=str(payload.get('direction','right')).lower()
    if not isinstance(req,list) or not req or len(req)>100 or size<2 or size>100000 or not 0<=head<size or any(not 0<=int(x)<size for x in req): raise ValueError('Invalid disk requests, head or disk size')
    req=[int(x) for x in req]; order=[]; movement=0; cur=head
    def visit(x):
        nonlocal cur,movement
        order.append(x); movement+=abs(x-cur); cur=x
    if algo=='fcfs': seq=req[:]
    elif algo=='sstf':
        left=req[:]; seq=[]
        while left:
            x=min(left,key=lambda v:abs(v-cur)); seq.append(x); left.remove(x); visit(x)
        return {'algorithm':algo,'order':[head]+order,'total_movement':movement,'average_movement':round(movement/len(req),2)}
    elif algo in ('scan','cscan','look','clook'):
        low=sorted(x for x in req if x<head); high=sorted(x for x in req if x>=head)
        if direction=='right':
            if algo=='scan': seq=high+([size-1] if not high or high[-1]!=size-1 else [])+low[::-1]
            elif algo=='cscan': seq=high+([size-1] if not high or high[-1]!=size-1 else [])+[0]+low
            elif algo=='look': seq=high+low[::-1]
            else: seq=high+low
        else:
            if algo=='scan': seq=low[::-1]+([0] if not low or low[0]!=0 else [])+high
            elif algo=='cscan': seq=low[::-1]+([0] if not low or low[0]!=0 else [])+[size-1]+high[::-1]
            elif algo=='look': seq=low[::-1]+high
            else: seq=low[::-1]+high[::-1]
        # Remove synthetic endpoints for LOOK variants; C-SCAN wrap is counted as physical travel.
    else: raise ValueError('Algorithm must be fcfs, sstf, scan, cscan, look or clook')
    for x in seq: visit(x)
    return {'algorithm':algo,'order':[head]+order,'total_movement':movement,'average_movement':round(movement/len(req),2)}


def file_allocation(payload):
    files=payload.get('files',[]); blocks=max(1,min(500,int(payload.get('blocks',64)))); algo=str(payload.get('algorithm','indexed')).lower()
    if not isinstance(files,list) or not files or len(files)>40: raise ValueError('Provide 1..40 files')
    reserved=[int(x) for x in payload.get('reserved_blocks',[])]
    if any(x<0 or x>=blocks for x in reserved) or len(set(reserved))!=len(reserved): raise ValueError('Reserved blocks must be unique valid disk positions')
    used=set(reserved); result=[]
    for f in files:
        name=str(f.get('name') or f'file{len(result)+1}')[:30]; count=int(f.get('size',1))
        if count<1 or count>blocks: raise ValueError('File block size must be within disk capacity')
        free=[x for x in range(blocks) if x not in used]
        if len(free)<count: raise ValueError('Not enough free disk blocks')
        if algo=='contiguous':
            chosen=None
            for start in range(blocks-count+1):
                run=list(range(start,start+count))
                if all(x not in used for x in run): chosen=run; break
            if chosen is None: raise ValueError('No contiguous extent available (external fragmentation)')
        elif algo in ('linked','indexed'): chosen=free[:count]
        else: raise ValueError('Algorithm must be contiguous, linked or indexed')
        used.update(chosen); result.append({'name':name,'blocks':chosen,'index_block':chosen[0] if algo=='indexed' else None,'next_links':{str(chosen[i]):(chosen[i+1] if i+1<len(chosen) else None) for i in range(len(chosen))} if algo=='linked' else None})
    return {'algorithm':algo,'disk_blocks':blocks,'used_blocks':len(used),'free_blocks':blocks-len(used),'fragmentation_percent':round((blocks-len(used))/blocks*100,2),'files':result}
