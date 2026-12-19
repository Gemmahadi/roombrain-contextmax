# RoomBrain — one request, the whole room

Built for the SubQ Contextmaxxing contest with **SubQ Savant** (`subq-savant-1.4`, 4M-token context).

Team chat rooms bury decisions. RoomBrain reads an entire synthetic team-chat corpus in **one** Savant request — no RAG, no chunking, no retrieval index — and returns a decision map: decisions, contradictions, and open tasks, each citing the exact message IDs it came from. A local validator rejects any cited ID that does not exist in the corpus, and a planted-truth scorer measures recall against ground truth hidden in the noise.

## Measured results (live Savant API, 19 Dec 2026)

| Corpus | Prompt tokens (one request) | Time | Invalid citations | Planted-truth recall |
|---|---|---|---|---|
| 1,000 messages | 15,563 | 2.7 s | 0 | no planted items at this size |
| 10,000 messages | 163,623 | 7.8 s | 0 | decisions 1/1, tasks 1/1, contradictions 0/1 (only one side of the pair exists at this size) |
| 50,000 messages | 821,011 | 42.6 s | 0 | **decisions 3/3, contradictions 2/2, tasks 2/2** |

At 50,000 messages the whole room fits in a single request and Savant found every planted decision, the contradiction pair (sugar stock 3 vs 13, ~31,000 messages apart), and both open tasks — with zero invented citations.

## How it works

1. `roombrain.py` generates a deterministic synthetic corpus (seed 7) with planted decisions, a contradiction pair, and open tasks at known message IDs.
2. The full corpus goes to Savant in one `POST /v1/chat/completions` request with a strict JSON schema prompt demanding exact ID citations.
3. `validate()` checks every cited ID exists; `score()` reports planted-truth recall.
4. `test_offline.py` verifies corpus generation, the citation validator, and the scorer without any API call.

## Run it

```bash
export SUBQ_API_KEY=...   # from console.subq.ai
python3 roombrain.py --messages 50000
python3 test_offline.py   # offline checks, no key needed
```

Raw measured outputs: `results.json`.
