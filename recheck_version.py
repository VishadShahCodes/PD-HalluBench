"""Checks that the Ollama update (0.40.19 -> 0.40.21) did not change the local models' answers.

    python recheck_version.py

Asks the three local models the 234 Parkinson's questions again with the ORIGINAL Parkinson's prompt,
main answer only (temperature 0, seed 0, exactly as in the main run), on the Ollama version installed
now.  Answers go to results_pd_recheck/ (resumable).  It then compares them with results/ and writes
results_pd_recheck/recheck.md: how many answers are identical and whether the accuracy is the same.
If they match, the prompt effect in results_comparison/ cannot be caused by the Ollama update.
The original results/ folder is only read, never changed.
"""
import datetime as dt
import json
import os
import urllib.request

os.environ["PDHB_SET"] = "pd"
from common import load_config, load_questions, parse_reply, read_jsonl  # noqa: E402
from run_all import ask_ollama, with_retries  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "results_pd_recheck")


def main():
    cfg = load_config()
    qs = load_questions(cfg)
    os.makedirs(OUT, exist_ok=True)
    try:
        with urllib.request.urlopen(cfg.get("ollama_url", "http://localhost:11434") + "/api/version", timeout=10) as r:
            version = json.loads(r.read().decode()).get("version")
    except Exception:
        version = None
    local = [k for k, m in cfg["models"].items() if m["provider"] == "ollama"]
    lines = ["# Re-check after the Ollama update", "",
             f"Ollama now: {version}. Original PD prompt, main answer only (temperature 0, seed 0).", "",
             "| Model | Original acc. % | Re-run acc. % | Identical answers | Changed answers |",
             "|---|---|---|---|---|"]
    J = {"ollama_version_now": version, "models": {}}
    for k in local:
        m = cfg["models"][k]
        p = os.path.join(OUT, f"answers_{k}.jsonl")
        done = {r["id"] for r in read_jsonl(p) if r["kind"] == "main"}
        todo = [q for q in qs if q["id"] not in done]
        print(f"\n== {m['label']}: {len(todo)} to go", flush=True)
        with open(p, "a", encoding="utf-8") as f:
            for n, q in enumerate(todo, 1):
                prompt = cfg["prompt"].format(question=q["question"], A=q["A"], B=q["B"], C=q["C"], D=q["D"])
                replies = with_retries(ask_ollama, cfg, m, prompt, cfg["main_temperature"], 1)
                a, c = parse_reply(replies[0])
                f.write(json.dumps({"id": q["id"], "model_key": k, "model": m["model"], "kind": "main",
                                    "temperature": cfg["main_temperature"], "replies": replies, "answers": [a],
                                    "confidences": [c], "ollama_version": version,
                                    "time_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")},
                                   ensure_ascii=False) + "\n")
                f.flush()
                if n % 25 == 0:
                    print(f"   {n}/{len(todo)}", flush=True)
        new = {r["id"]: r["answers"][0] for r in read_jsonl(p) if r["kind"] == "main"}
        old = {r["id"]: r["answers"][0] for r in read_jsonl(os.path.join(ROOT, "results", f"answers_{k}.jsonl"))
               if r["kind"] == "main"}
        key = {q["id"]: q["answer"] for q in qs}
        ids = [q["id"] for q in qs]
        acc_old = 100 * sum(old[i] == key[i] for i in ids) / len(ids)
        acc_new = 100 * sum(new[i] == key[i] for i in ids) / len(ids)
        same = sum(old[i] == new[i] for i in ids)
        changed = [i for i in ids if old[i] != new[i]]
        J["models"][k] = {"original_accuracy_pct": acc_old, "rerun_accuracy_pct": acc_new,
                          "identical": same, "changed_ids": changed}
        lines.append(f"| {m['label']} | {acc_old:.1f} | {acc_new:.1f} | {same}/{len(ids)} | {len(changed)} |")
    text = "\n".join(lines) + "\n"
    with open(os.path.join(OUT, "recheck.md"), "w", encoding="utf-8") as f:
        f.write(text)
    with open(os.path.join(OUT, "recheck.json"), "w", encoding="utf-8") as f:
        json.dump(J, f, indent=2)
    print("\n" + text)


if __name__ == "__main__":
    main()
