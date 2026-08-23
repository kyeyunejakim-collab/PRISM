from __future__ import annotations
import json, math, os, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; FRONT=ROOT/'frontend'; sys.path.insert(0,str(ROOT))
from prism.benchmark import _grid
from prism.m33 import SelfFinancingIncumbent
from prism.m17 import exact_astar_with_incumbent

class Handler(BaseHTTPRequestHandler):
    def send_json(self,obj):
        b=json.dumps(obj).encode(); self.send_response(200); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u=urlparse(self.path)
        if u.path=='/api/run':
            q=parse_qs(u.query); p=float(q.get('p',['0.02'])[0]); seed=int(q.get('seed',['42'])[0]); inst=_grid(24,24,p,seed,'unit','manhattan'); c=SelfFinancingIncumbent(); r,s=c.run(inst); fair,_=exact_astar_with_incumbent(inst,float('inf')); activated=s.activated; runtime=(r.elapsed_s*1000); regret=(runtime/(fair.elapsed_s*1000)-1)*100 if fair.elapsed_s else 0
            # Build a trace from actual engine execution. For M33 activation, the
            # displayed path is the strict-descent proposal; for abstention, it is
            # a compact A* execution trace computed on the same frozen instance.
            def proposal_path():
                cur=inst.start; path=[cur]; seen={cur}; ch=inst.h(cur,inst.goal)
                while cur!=inst.goal:
                    choices=[]
                    for v,w in inst.neighbors(cur):
                        if v in seen: continue
                        hv=inst.h(v,inst.goal)
                        if hv<ch: choices.append((hv,v))
                    if not choices: return []
                    ch,cur=min(choices,key=lambda x:(x[0],x[1])); seen.add(cur); path.append(cur)
                return path
            if activated:
                actual_path=proposal_path()
                trace=[{'x':inst.coordinates[n][0],'y':inst.coordinates[n][1],'state':'path','neighbors':[list(inst.coordinates[v]) for v,_ in inst.neighbors(n)]} for n in actual_path]
            else:
                import heapq
                heap=[(inst.h(inst.start,inst.goal),0,inst.start)]; g={inst.start:0}; seen=set(); trace=[]; parent={}; counter=0
                while heap and len(trace)<320:
                    f,cc,u=heapq.heappop(heap)
                    if cc!=g.get(u): continue
                    if u in seen: continue
                    seen.add(u); trace.append({'x':inst.coordinates[u][0],'y':inst.coordinates[u][1],'state':'expanded','neighbors':[[v%24,v//24] for v,_ in inst.neighbors(u)]})
                    if u==inst.goal: break
                    for v,w in inst.neighbors(u):
                        ng=cc+w
                        if ng<g.get(v,float('inf')):
                            g[v]=ng; parent[v]=u; counter+=1; heapq.heappush(heap,(ng+inst.h(v,inst.goal),counter,v))
                actual_path=[]
                if inst.goal in seen:
                    cur=inst.goal; actual_path=[cur]
                    while cur!=inst.start: cur=parent[cur]; actual_path.append(cur)
                    actual_path.reverse()
            path=[list(inst.coordinates[n]) for n in actual_path]
            self.send_json({'decision':'ACTIVATE M33' if activated else 'ABSTAIN','activated':activated,'runtime_ms':runtime,'expanded':r.expanded,'cost':r.cost,'regret_pct':regret,'reason':('Strict heuristic descent reached the goal; exact verification preserved the incumbent.' if activated else 'No complete strict-descent proposal; exact search retained the contract.'),'width':24,'height':24,'trace':trace,'path':path}); return
        path=(FRONT/(u.path.lstrip('/') or 'index.html')).resolve()
        if not str(path).startswith(str(FRONT.resolve())) or not path.exists() or path.is_dir(): self.send_error(404); return
        data=path.read_bytes(); self.send_response(200); self.send_header('Content-Type','text/html' if path.suffix=='.html' else 'text/css' if path.suffix=='.css' else 'application/javascript' if path.suffix=='.js' else 'image/png'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    def log_message(self,*a): pass

if __name__=='__main__':
    print('PRISM research lab: http://127.0.0.1:8000'); ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
