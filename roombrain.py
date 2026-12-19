#!/usr/bin/env python3
"""RoomBrain: read a huge team-chat corpus in ONE SubQ Savant request (no RAG),
return a decision map with message-ID citations, contradictions and open tasks.
Every claim is validated locally: cited IDs must exist in the corpus."""
import json, os, random, sys, urllib.request

API = "https://api.subq.ai/v1/chat/completions"
MODEL = os.environ.get("SUBQ_MODEL", "subq-savant-1.4")

def gen_corpus(n=50000, seed=7):
    rng = random.Random(seed)
    people = ["Adi","Ren","Blue","Gita","Luna","Dodi","Dimas","Glen","Putri","Queen","Kimi"]
    topics = ["harga kopi","stok gula","jadwal kirim","promo","kemasan","supplier","kasir","utang pelanggan"]
    msgs, truth = [], {"decisions":[], "contradictions":[], "tasks":[]}
    for i in range(1, n+1):
        msgs.append({"id": i, "from": rng.choice(people),
                     "text": f"ngobrol soal {rng.choice(topics)} #{rng.randint(1,999)}"})
    def plant(pos, text, kind):
        if pos > n: return
        msgs[pos-1] = {"id": pos, "from": "Adi", "text": text}
        truth[kind].append(pos)
    plant(1234,  "KEPUTUSAN: harga kopi naik jadi Rp12.000 mulai Senin.", "decisions")
    plant(23456, "KEPUTUSAN: supplier gula diganti ke Toko Bibit Mekar Mukti.", "decisions")
    plant(45678, "KEPUTUSAN: promo akhir tahun diskon 50% untuk voucher.", "decisions")
    plant(3456,  "Stok gula tinggal 3 karung.", "contradictions")
    plant(34567, "Stok gula masih 13 karung, aman.", "contradictions")
    plant(9876,  "TUGAS: Blue buat thumbnail sebelum Jumat.", "tasks")
    plant(43210, "TUGAS: Ren posting voting ke X pagi ini.", "tasks")
    return msgs, truth

PROMPT = """You are given an entire team chat corpus, one message per line as [id] sender: text.
Read ALL of it in this single context. Return ONLY JSON:
{"decisions":[{"claim":"...","cite":[id]}],
 "contradictions":[{"claim":"...","cite":[id,id]}],
 "open_tasks":[{"claim":"...","cite":[id]}]}
Rules: cite exact message ids; never invent ids; a decision is a settled choice;
a contradiction is two messages that cannot both be true; an open task is work assigned and not reported done."""

def ask_savant(msgs):
    key = os.environ["SUBQ_API_KEY"]
    corpus = "\n".join(f"[{m['id']}] {m['from']}: {m['text']}" for m in msgs)
    body = {"model": MODEL, "messages": [
        {"role":"system","content":PROMPT},
        {"role":"user","content":corpus}]}
    req = urllib.request.Request(API, data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=600) as r:
        out = json.load(r)
    return out["choices"][0]["message"]["content"], out.get("usage", {})

def validate(result, msgs):
    ids = {m["id"] for m in msgs}
    bad = []
    for section in ("decisions","contradictions","open_tasks"):
        for item in result.get(section, []):
            for c in item.get("cite", []):
                if c not in ids: bad.append((section, c))
    return bad

def score(result, truth):
    found = {}
    for section, key in (("decisions","decisions"),("contradictions","contradictions"),("open_tasks","tasks")):
        cited = {c for item in result.get(section,[]) for c in item.get("cite",[])}
        found[key] = f"{len(cited & set(truth[key]))}/{len(truth[key])}"
    return found

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 50000
    msgs, truth = gen_corpus(n)
    print(f"corpus: {len(msgs)} messages, planted truth: {truth}")
    raw, usage = ask_savant(msgs)
    result = json.loads(raw[raw.index("{"):raw.rindex("}")+1])
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("invalid citations:", validate(result, msgs))
    print("planted-truth recall:", score(result, truth))
    print("usage:", usage)
