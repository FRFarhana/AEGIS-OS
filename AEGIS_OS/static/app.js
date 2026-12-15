const $=id=>document.getElementById(id);
let history=[], incidents=[], snapshot=null, currentView='overview', processCache=[];
function toast(msg){const t=$('toast');t.textContent=msg;t.classList.add('show');setTimeout(()=>t.classList.remove('show'),2600)}
function fmtUptime(s){let d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60);return `${d}d ${h}h ${m}m`}
function setMetric(id,val){$(id+'Val').textContent=val;$(id+'Bar').style.width=Math.min(100,Math.max(0,val))+'%';}
function healthScore(s){return Math.max(0,Math.round(100-(Math.max(0,s.cpu_percent-35)*.55)-(Math.max(0,s.memory_percent-45)*.9)-(Math.max(0,s.disk_percent-80)*.25)))}
function drawChart(){const c=$('trendChart'),ctx=c.getContext('2d'),w=c.clientWidth,h=c.clientHeight,dpr=window.devicePixelRatio||1;c.width=w*dpr;c.height=h*dpr;ctx.scale(dpr,dpr);ctx.clearRect(0,0,w,h);const pad={l:28,r:8,t:10,b:20},cw=w-pad.l-pad.r,ch=h-pad.t-pad.b;
ctx.font='9px DM Mono';ctx.fillStyle='#71859d';ctx.strokeStyle='#24354a';ctx.lineWidth=1;
for(let v=0;v<=100;v+=25){let y=pad.t+ch-(v/100)*ch;ctx.beginPath();ctx.moveTo(pad.l,y);ctx.lineTo(w-pad.r,y);ctx.stroke();ctx.fillText(v+'%',1,y+3)}
const draw=(key,color)=>{if(history.length<2)return;ctx.beginPath();history.forEach((p,i)=>{let x=pad.l+(i/(Math.max(1,history.length-1)))*cw,y=pad.t+ch-(p[key]/100)*ch;i?ctx.lineTo(x,y):ctx.moveTo(x,y)});ctx.strokeStyle=color;ctx.lineWidth=2;ctx.shadowColor=color;ctx.shadowBlur=7;ctx.stroke();ctx.shadowBlur=0};
draw('cpu_percent','#54d9e8');draw('memory_percent','#a78bfa');
}
function renderFeed(){const list=$('feedList');if(!incidents.length){list.innerHTML='<div class="empty">No risk signals detected. System telemetry is being monitored.</div>';return}
list.innerHTML=incidents.slice(0,3).map(x=>`<div class="feed-item"><div class="feed-icon ${x.severity}">${x.severity==='critical'?'!':'⌁'}</div><div><b>${esc(x.title)}</b><p>${esc(x.detail)}</p></div><span class="feed-time">${new Date(x.timestamp).toLocaleTimeString()}</span></div>`).join('')}
function renderIncidents(){$('incidentBadge').textContent=incidents.length;$('incidentRows').innerHTML=incidents.length?incidents.map(x=>`<article class="incident-card"><div class="severity ${x.severity}"></div><div><h4>${esc(x.title)}</h4><p>${esc(x.detail)}</p><div class="recommend">↳ ${esc(x.recommendation)}</div></div><span class="incident-meta">${new Date(x.timestamp).toLocaleString()}</span></article>`).join(''):'<div class="panel empty">No incidents recorded. AEGIS has not detected threshold breaches.</div>'}
function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function refresh(){try{const s=await fetch('/api/snapshot').then(r=>r.json());snapshot=s;history=await fetch('/api/history').then(r=>r.json());incidents=await fetch('/api/incidents').then(r=>r.json());
setMetric('cpu',s.cpu_percent);setMetric('mem',s.memory_percent);setMetric('disk',s.disk_percent);
$('memDetail').textContent=`${s.memory_used_gb} / ${s.memory_total_gb} GB`;['cpu','mem','disk'].forEach(k=>$(k+'State').textContent=({cpu:s.cpu_percent>85?'HIGH':'NORMAL',mem:s.memory_percent>82?'HIGH':'NORMAL',disk:s.disk_percent>90?'HIGH':'NORMAL'})[k]);
$('procVal').textContent=s.process_count;$('healthScore').textContent=healthScore(s);$('healthRing').style.background=`conic-gradient(#63e0d7 ${healthScore(s)*3.6}deg,#34536a 0deg)`;
$('platform').textContent=s.platform;$('arch').textContent=s.architecture;$('uptime').textContent=fmtUptime(s.uptime_seconds);$('capacity').textContent=s.memory_total_gb+' GB';$('available').textContent=s.memory_available_gb+' GB';$('lastUpdated').textContent='UPDATED '+new Date(s.timestamp).toLocaleTimeString();
renderFeed();renderIncidents();updateLab(s.lab);drawChart();
}catch(e){toast('Cannot reach AEGIS service. Is the Python server running?')}}
async function loadProcesses(){try{processCache=await fetch('/api/processes').then(r=>r.json());renderProcesses()}catch(e){toast('Could not load process inventory')}}
function renderProcesses(){let q=$('processSearch').value.toLowerCase();let rows=processCache.filter(p=>p.name.toLowerCase().includes(q)||String(p.pid).includes(q));$('processCount').textContent=rows.length+' PROCESSES';$('processRows').innerHTML=rows.map(p=>`<tr><td><div class="proc-name"><span class="proc-avatar">${esc(p.name.slice(0,1).toUpperCase())}</span>${esc(p.name)}</div></td><td>${p.pid}</td><td>${esc(p.user)}</td><td><span class="status-label">${esc(p.status)}</span></td><td>${p.cpu_percent.toFixed(1)}%</td><td>${p.memory_mb.toFixed(1)} MB</td><td><span class="status-label">${p.risk_score}/100</span></td></tr>`).join('')||'<tr><td colspan="7" class="empty">No matching processes.</td></tr>'}
function updateLab(l){let run=l?.running;$('labStatus').textContent=run?'RUNNING':'STOPPED';$('labStatus').classList.toggle('running',!!run);$('labStart').disabled=!!run;$('labStop').disabled=!run;$('labMessage').textContent=run?`Controlled workload active · PID ${l.pid}. Monitor memory trend, then stop the workload.`:'Ready for a controlled experiment.';$('labStart').textContent=run?'Simulation running':'▶ Start simulation';}
async function loadDiagnostics(){try{const d=await fetch('/api/diagnostics').then(r=>r.json());$('diagApi').textContent=d.api.toUpperCase();$('diagDb').textContent=d.database_status.toUpperCase();$('diagSamples').textContent=d.stored_samples.toLocaleString();$('diagIncidents').textContent=d.stored_incidents.toLocaleString();$('diagMonitor').textContent=d.monitor;$('diagDetector').textContent=d.detector;$('diagPlatform').textContent=d.platform;$('diagPath').textContent=d.database;$('diagRetention').textContent=d.retention}catch(e){toast('Diagnostics unavailable')}}
function navigate(view){currentView=view;document.querySelectorAll('.view').forEach(x=>x.classList.add('hidden'));$(view+'View').classList.remove('hidden');document.querySelectorAll('.nav').forEach(x=>x.classList.toggle('active',x.dataset.view===view));const names={overview:['OVERVIEW','System overview','Real-time visibility. Explainable intelligence. Safer recovery.'],processes:['PROCESSES','Process intelligence','Inspect the largest visible workloads on this host.'],incidents:['INCIDENTS','Incident intelligence','Understand system signals and recommended next steps.'],lab:['RECOVERY LAB','Recovery laboratory','Run a safe, bounded experiment and observe the response.'],diagnostics:['DIAGNOSTICS','Platform diagnostics','Verify the monitoring stack and persistent telemetry store.'],oslab:['OS ALGORITHM LABS','Operating systems laboratory','Experiment with scheduling, memory, deadlock, disk and file allocation algorithms.'],network:['NETWORK & I/O','Network and I/O telemetry','Inspect aggregate network and storage counters from the local host.'],security:['SECURITY CENTER','File integrity security center','Verify read-only SHA-256 file integrity baselines in the watched folder.']};$('pageName').textContent=names[view][0];$('pageTitle').textContent=names[view][1];$('pageSub').textContent=names[view][2];if(view==='processes')loadProcesses();if(view==='diagnostics')loadDiagnostics()}
document.querySelectorAll('.nav').forEach(b=>b.addEventListener('click',()=>navigate(b.dataset.view)));
document.querySelectorAll('[data-goto]').forEach(b=>b.addEventListener('click',()=>navigate(b.dataset.goto)));
$('refreshBtn').onclick=()=>{refresh();if(currentView==='processes')loadProcesses();toast('Telemetry refreshed')};
$('processRefresh').onclick=loadProcesses;$('diagnosticsRefresh').onclick=loadDiagnostics;$('processSearch').addEventListener('input',renderProcesses);
$('labStart').onclick=async()=>{try{let r=await fetch('/api/lab/start',{method:'POST'}).then(x=>x.json());if(!r.ok)throw Error(r.error);updateLab(r);toast('Controlled workload started')}catch(e){toast('Unable to start lab workload')}};
$('labStop').onclick=async()=>{try{let r=await fetch('/api/lab/stop',{method:'POST'}).then(x=>x.json());updateLab(r);toast('Lab workload stopped')}catch(e){toast('Unable to stop lab workload')}};
window.addEventListener('resize',drawChart);
refresh();setInterval(refresh,2500);
// AEGIS OS 3.0 interactive OS-concept laboratories
const labEndpoints={cpu:'/api/lab/cpu-schedule',memory:'/api/lab/page-replacement',banker:'/api/lab/banker',disk:'/api/lab/disk-schedule',files:'/api/lab/file-allocation'};
function parseJsonField(id){return JSON.parse($(id).value)}
function csvNumbers(id){return $(id).value.split(',').map(x=>Number(x.trim())).filter(x=>Number.isFinite(x))}
async function runOsLab(kind){
  const out=$(kind+'Result');out.textContent='Running simulation…';
  try{
    let body={};
    if(kind==='cpu')body={algorithm:$('cpuAlgo').value,quantum:Number($('cpuQuantum').value),processes:parseJsonField('cpuInput')};
    if(kind==='memory')body={algorithm:$('pageAlgo').value,frames:Number($('pageFrames').value),references:csvNumbers('pageRefs')};
    if(kind==='banker')body={allocation:parseJsonField('bankAlloc'),maximum:parseJsonField('bankMax'),available:csvNumbers('bankAvail')};
    if(kind==='disk')body={algorithm:$('diskAlgo').value,requests:csvNumbers('diskReq'),head:Number($('diskHead').value),disk_size:Number($('diskSize').value),direction:$('diskDir').value};
    if(kind==='files')body={algorithm:$('fileAlgo').value,blocks:Number($('fileBlocks').value),reserved_blocks:csvNumbers('fileReserved'),files:parseJsonField('fileInput')};
    const response=await fetch(labEndpoints[kind],{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    const data=await response.json();if(!response.ok)throw new Error(data.detail||'Simulation failed');
    out.textContent=JSON.stringify(data,null,2);if(kind==='cpu'){const total=Math.max(1,...data.timeline.map(x=>x.end));$('cpuGantt').innerHTML='<div class="gantt-label">Execution timeline</div><div class="gantt-track">'+data.timeline.map(x=>`<div class="gantt-block" title="${esc(x.pid)}: ${x.start}-${x.end}" style="width:${(x.end-x.start)/total*100}%"><b>${esc(x.pid)}</b><small>${x.start}–${x.end}</small></div>`).join('')+'</div>'}toast('Simulation completed successfully');
  }catch(e){out.textContent='Input / simulation error: '+e.message;toast('Please check the simulator inputs')}
}
document.querySelectorAll('[data-runlab]').forEach(b=>b.addEventListener('click',()=>runOsLab(b.dataset.runlab)));
function humanBytes(n){if(n===null||n===undefined)return 'Unavailable';const u=['B','KB','MB','GB','TB'];let i=0,v=n;while(v>=1024&&i<u.length-1){v/=1024;i++}return v.toFixed(1)+' '+u[i]}
async function loadNetwork(){try{const [n,d,s,power]=await Promise.all([fetch('/api/network').then(r=>r.json()),fetch('/api/io').then(r=>r.json()),fetch('/api/system-details').then(r=>r.json()),fetch('/api/power').then(r=>r.json())]);$('netSent').textContent=humanBytes(n.bytes_sent);$('netRecv').textContent=humanBytes(n.bytes_recv);$('ioRead').textContent=humanBytes(d.read_bytes);$('ioWrite').textContent=humanBytes(d.write_bytes);const rows=[['Hostname',s.hostname],['Operating system',s.system+' '+s.release],['Architecture',s.machine],['Processor',s.processor||'Not reported'],['Physical cores',s.physical_cores??'—'],['Logical cores',s.logical_cores??'—'],['Python runtime',s.python],['Logged-in sessions',(s.users||[]).join(', ')||'Not available'],['Battery',power.available?`${power.percent}% · ${power.plugged?'Plugged in':'On battery'}`:'No battery reported']];$('systemDetails').innerHTML=rows.map(x=>`<div><span>${esc(x[0])}</span><b>${esc(x[1])}</b></div>`).join('')}catch(e){toast('Network telemetry unavailable')}}
$('networkRefresh')?.addEventListener('click',loadNetwork);
const originalNavigate=navigate;
navigate=function(view){originalNavigate(view);if(view==='network')loadNetwork()};

async function loadSecurity(){try{const b=await fetch('/api/security/baseline').then(r=>r.json());$('baselineCount').textContent=b.length; }catch(e){toast('Security baseline unavailable')}}
$('baselineBtn')?.addEventListener('click',async()=>{try{const r=await fetch('/api/security/baseline',{method:'POST'}).then(x=>x.json());$('securityResult').textContent=JSON.stringify(r,null,2);$('baselineCount').textContent=r.files_baselined;toast('Integrity baseline saved')}catch(e){toast('Could not create baseline')}});
$('verifyBtn')?.addEventListener('click',async()=>{try{const r=await fetch('/api/security/verify').then(x=>x.json());$('securityResult').textContent=JSON.stringify(r,null,2);$('integrityStatus').textContent=r.status.toUpperCase();$('integritySummary').textContent=`${r.changed.length} changed · ${r.missing.length} missing · ${r.added.length} added`;$('baselineCount').textContent=r.checked;toast(r.status==='clean'?'No integrity differences':'Changes detected')}catch(e){toast('Integrity verification failed')}});
const navigateBeforeSecurity=navigate;
navigate=function(view){navigateBeforeSecurity(view);if(view==='security')loadSecurity()};
