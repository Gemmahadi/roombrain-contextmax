import json, sys, time
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
sys.path.insert(0, "/home/hatch/workspace/contextmaxxing-roombrain")
from roombrain import gen_corpus, PROMPT, validate, score
import urllib.request
from dynamic_credentials import add_surrogate_to_request, read_json_response
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): raise RuntimeError("redirect refused")
def ask(msgs):
    corpus="\n".join(f"[{m['id']}] {m['from']}: {m['text']}" for m in msgs)
    body={"model":"subq-savant-1.4","messages":[{"role":"system","content":PROMPT},{"role":"user","content":corpus}]}
    req=urllib.request.Request("https://api.subq.ai/v1/chat/completions",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","User-Agent":"Mozilla/5.0"})
    add_surrogate_to_request(req,"custom.subq",allowed_hosts=["api.subq.ai"])
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=900) as r:
        return read_json_response(r)
results={}
for n in (1000,10000,50000):
    msgs,truth=gen_corpus(n)
    # planted positions beyond n are absent; adjust truth
    truth={k:[p for p in v if p<=n] for k,v in truth.items()}
    t0=time.time(); out=ask(msgs); dt=round(time.time()-t0,1)
    raw=out["choices"][0]["message"]["content"]
    result=json.loads(raw[raw.index("{"):raw.rindex("}")+1])
    results[str(n)]={"seconds":dt,"usage":out.get("usage"),"invalid_citations":validate(result,msgs),"recall":score(result,truth),"result":result}
    print(n, dt, out.get("usage"), "invalid", validate(result,msgs), "recall", score(result,truth), flush=True)
json.dump(results,open("/home/hatch/workspace/contextmaxxing-roombrain/results.json","w"),indent=2,ensure_ascii=False)
print("saved results.json")
