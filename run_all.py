"""PD-HalluBench: one command that runs the whole experiment.

    python run_all.py

What it does:
  1. Checks that Ollama is running and downloads the local models if they are missing.
  2. Asks for your Gemini API key (it is not saved anywhere).
  3. Asks every model every question: one main answer at temperature 0, plus 5 extra answers at
     temperature 0.7 that are used to measure consistency.
  4. Saves every answer in results/answers_<model>.jsonl.  If anything stops the run, just run the
     same command again: answers already saved are skipped.
  5. When answers are complete, runs analyze.py and makes results/PD_HalluBench_results.zip,
     which is the file to send back.

Optional:
    python run_all.py --models llama gemma     only some models
    python run_all.py --limit 5                quick test on the first 5 questions
"""
import argparse
import datetime as dt
import getpass
import json
import os
import sys
import time
import urllib.error
import urllib.request

# --set must be known before common.py picks the results folder
for _i, _a in enumerate(sys.argv):
    if _a == "--set" and _i + 1 < len(sys.argv):
        os.environ["PDHB_SET"] = sys.argv[_i + 1]

from common import LETTERS, RESULTS, answers_file, load_config, load_questions, parse_reply, read_jsonl


class DailyQuotaReached(Exception):
    pass


# ------------------------------------------------------------------ Ollama
def ollama_request(cfg, endpoint, body=None, timeout=600):
    url = cfg["ollama_url"].rstrip("/") + endpoint
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=timeout)


def ollama_ready(cfg):
    try:
        with ollama_request(cfg, "/api/tags", timeout=5) as r:
            return {m["name"] for m in json.loads(r.read().decode())["models"]}
    except Exception:
        return None


def ollama_pull(cfg, model):
    print(f"   Downloading {model} (one time only, this can take a while)...")
    last = -1
    with ollama_request(cfg, "/api/pull", {"model": model, "stream": True}, timeout=None) as r:
        for line in r:
            msg = json.loads(line.decode())
            if "error" in msg:
                raise RuntimeError(msg["error"])
            if msg.get("total") and msg.get("completed"):
                pct = int(100 * msg["completed"] / msg["total"])
                if pct // 10 != last // 10:
                    print(f"     {pct}%")
                    last = pct
    print(f"   {model} ready.")


def ask_ollama(cfg, m, prompt, temperature, n):
    """Returns a list of n raw replies."""
    out = []
    for i in range(n):
        body = {"model": m["model"], "messages": [{"role": "user", "content": prompt}], "stream": False,
                "options": {"temperature": temperature, "num_predict": cfg["max_output_tokens"]}}
        if temperature == 0:
            body["options"]["seed"] = 0
        if "think" in m:
            body["think"] = m["think"]
        with ollama_request(cfg, "/api/chat", body) as r:
            data = json.loads(r.read().decode())
        out.append(data["message"]["content"])
    return out


# ------------------------------------------------------------------ Gemini
_gemini_client = None


def ask_gemini(cfg, m, prompt, temperature, n):
    global _gemini_client
    from google import genai
    from google.genai import types
    if _gemini_client is None:
        _gemini_client = genai.Client(http_options=types.HttpOptions(timeout=60000))
    kw = dict(temperature=temperature, max_output_tokens=m.get("max_output_tokens", cfg["max_output_tokens"]),
              candidate_count=n)
    if m.get("disable_thinking"):
        kw["thinking_config"] = types.ThinkingConfig(thinking_budget=0)
    try:
        r = _gemini_client.models.generate_content(model=m["model"], contents=prompt,
                                                   config=types.GenerateContentConfig(**kw))
    except Exception as e:
        text = str(e)
        if "RESOURCE_EXHAUSTED" in text and ("PerDay" in text or "per day" in text.lower()):
            raise DailyQuotaReached(text)
        if n > 1 and ("candidate" in text.lower() or "INVALID_ARGUMENT" in text):
            # model does not allow several answers per request: ask one at a time instead
            return [ask_gemini(cfg, m, prompt, temperature, 1)[0] for _ in range(n)]
        raise
    replies = []
    for c in (r.candidates or []):
        parts = getattr(getattr(c, "content", None), "parts", None) or []
        replies.append("".join(getattr(p, "text", "") or "" for p in parts))
    while len(replies) < n:  # fewer candidates than asked for: top up one at a time
        replies.append(ask_gemini(cfg, m, prompt, temperature, 1)[0])
    return replies[:n]


def check_gemini_key(key):
    """Cheap check that a key is accepted before starting the long run."""
    from google import genai
    try:
        client = genai.Client(api_key=key)
        client.models.get(model="gemini-3.5-flash-lite")
        return True, ""
    except Exception as e:
        t = str(e)
        if "API key not valid" in t or "UNAUTHENTICATED" in t or "PERMISSION_DENIED" in t:
            return False, "Google says the key is not valid"
        return True, ""  # network hiccups etc.: let the normal retries handle it


# ------------------------------------------------------------------ shared
def with_retries(fn, *a):
    delay = 5
    for attempt in range(1, 8):
        try:
            return fn(*a)
        except DailyQuotaReached:
            raise
        except Exception as e:
            if "API key not valid" in str(e):
                raise

            if attempt == 7:
                raise
            print(f"     ! {type(e).__name__}: {str(e)[:150]}  -> retrying in {delay}s")
            time.sleep(delay)
            delay = min(delay * 2, 120)


def run_model(cfg, key, questions):
    m = cfg["models"][key]
    path = answers_file(key)
    rows = read_jsonl(path)
    # an answer cut off before the "Answer:" line (reply ran past the token limit) is asked again once
    cut = [r for r in rows if r.get("model_key") == key and all(a is None for a in r["answers"])
           and not r.get("retried")]
    if cut:
        keep = [r for r in rows if r not in cut]
        with open(path, "w", encoding="utf-8") as f:
            for r in keep:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        rows = keep
        print(f"   asking {len(cut)} cut-off answers again")
    retry_ids = {(r["id"], r["kind"]) for r in cut}
    done = {(r["id"], r["kind"]) for r in rows}
    todo = [q for q in questions if (q["id"], "main") not in done or (q["id"], "samples") not in done]
    print(f"\n== {m['label']}: {len(todo)} questions to go ({len(questions) - len(todo)} already done)")
    ask = ask_gemini if m["provider"] == "gemini" else ask_ollama
    t0 = time.time()
    with open(path, "a", encoding="utf-8") as f:
        for n, q in enumerate(todo, 1):
            prompt = cfg["prompt"].format(question=q["question"], A=q["A"], B=q["B"], C=q["C"], D=q["D"])
            for kind, temp, count in (("main", cfg["main_temperature"], 1),
                                      ("samples", cfg["sample_temperature"], cfg["num_samples"])):
                if (q["id"], kind) in done:
                    continue
                replies = with_retries(ask, cfg, m, prompt, temp, count)
                parsed = [parse_reply(x) for x in replies]
                rec = {"id": q["id"], "model_key": key, "model": m["model"], "kind": kind, "temperature": temp,
                       "replies": replies, "answers": [p[0] for p in parsed], "confidences": [p[1] for p in parsed],
                       "time_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
                if (q["id"], kind) in retry_ids:
                    rec["retried"] = True
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                if m.get("sleep_seconds"):
                    time.sleep(m["sleep_seconds"])
            if n % 25 == 0 or n == len(todo):
                rate = (time.time() - t0) / n
                print(f"   {n}/{len(todo)}  (about {rate * (len(todo) - n) / 60:.0f} min left)")


def record_model_info(cfg, local, cloud):
    """Saves exact model versions, quantisation and the run date for the paper's methods section."""
    p = os.path.join(RESULTS, "model_info.json")
    info = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    today = dt.date.today().isoformat()
    for k in local:
        name = cfg["models"][k]["model"]
        try:
            with ollama_request(cfg, "/api/show", {"model": name}, timeout=30) as r:
                d = json.loads(r.read().decode()).get("details", {})
            with ollama_request(cfg, "/api/tags", timeout=10) as r:
                digest = next((m.get("digest") for m in json.loads(r.read().decode())["models"]
                               if m["name"] in (name, name + ":latest")), None)
        except Exception:
            d, digest = {}, None
        info.setdefault(k, {}).update({"model": name, "parameter_size": d.get("parameter_size"),
                                       "quantization": d.get("quantization_level"), "family": d.get("family"),
                                       "digest": digest})
        info[k].setdefault("first_run_date", today); info[k]["last_run_date"] = today
    for k in cloud:
        info.setdefault(k, {}).update({"model": cfg["models"][k]["model"], "access": "Gemini API free tier"})
        info[k].setdefault("first_run_date", today); info[k]["last_run_date"] = today
    try:
        with ollama_request(cfg, "/api/version", timeout=5) as r:
            info["ollama_version"] = json.loads(r.read().decode()).get("version")
    except Exception:
        pass
    with open(p, "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--set", default=os.environ.get("PDHB_SET", "pd"),
                    help="question set from config.json: pd (default), control or pd_neutral")
    args = ap.parse_args()

    cfg = load_config()
    questions = load_questions(cfg)
    if args.limit:
        questions = questions[: args.limit]
    keys = args.models or list(cfg["models"])
    os.makedirs(RESULTS, exist_ok=True)
    print(f"PD-HalluBench [{cfg['question_set']}]: {len(questions)} questions, "
          f"models: {', '.join(cfg['models'][k]['label'] for k in keys)}")
    print(f"   answers are saved in {os.path.relpath(RESULTS)}")

    # ---- local models
    local = [k for k in keys if cfg["models"][k]["provider"] == "ollama"]
    skipped = []
    if local:
        installed = ollama_ready(cfg)
        if installed is None:
            print("\n!! Ollama is not running. Install it from https://ollama.com, open it once, then run this again.")
            print("   (Skipping the local models for now.)")
            skipped += local
            local = []
        else:
            for k in local:
                name = cfg["models"][k]["model"]
                if name not in installed and f"{name}:latest" not in installed:
                    with_retries(ollama_pull, cfg, name)

    # ---- Gemini key
    cloud = [k for k in keys if cfg["models"][k]["provider"] == "gemini"]
    key_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gemini_key.txt")
    if cloud and os.path.exists(key_file) and not os.environ.get("GEMINI_API_KEY"):
        raw = open(key_file, encoding="utf-8-sig").read()
        fk = "".join(ch for ch in raw if ch.isprintable() and not ch.isspace())
        ok, msg = check_gemini_key(fk) if fk else (False, "the file is empty")
        if ok:
            print(f"\nUsing the Gemini key from gemini_key.txt (ends in ...{fk[-4:]}). Key works.")
            os.environ["GEMINI_API_KEY"] = fk
        else:
            print(f"\n!! The key in gemini_key.txt did not work ({msg}).")
    if cloud and not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        print("\nPaste your Gemini API key and press Enter (it is not saved anywhere).")
        print("Get one free at https://aistudio.google.com  -> 'Get API key'.  Press Enter alone to skip Gemini.")
        k = ""
        for _try in range(3):
            raw = input("Gemini key (Ctrl+V or right-click to paste, then Enter): ")
            k = "".join(ch for ch in raw if ch.isprintable() and not ch.isspace())
            if not k:
                break
            ok, msg = check_gemini_key(k)
            if ok:
                print(f"   Key works (ends in ...{k[-4:]}).")
                break
            print(f"   That key did not work ({msg}). It ends in ...{k[-4:] if len(k) >= 4 else k}, "
                  f"{len(k)} characters.")
            print("   Copy it again from aistudio.google.com (use the Copy button), then RIGHT-CLICK here to paste.")
            k = ""
        if k:
            os.environ["GEMINI_API_KEY"] = k
        else:
            print("   Skipping Gemini for now; the local models will still run. Run again later to add Gemini.")
            skipped += cloud
            cloud = []

    record_model_info(cfg, local, cloud)
    for key in [k for k in keys if k in local or k in cloud]:
        try:
            run_model(cfg, key, questions)
        except DailyQuotaReached:
            print(f"\n!! Google's free daily limit for {cfg['models'][key]['label']} is used up for today.")
            print("   Everything so far is saved. Run this again tomorrow and it continues where it stopped.")
            skipped.append(key)
        except Exception as e:
            if "API key not valid" not in str(e):
                raise
            print(f"\n!! Google rejected the Gemini key. Skipping Gemini; run again later with a fresh key.")
            skipped.append(key)

    complete = []
    for k in cfg["models"]:   # every model, so a run of one model still analyses the others already done
        rows = read_jsonl(answers_file(k))
        have = {(r["id"], r["kind"]) for r in rows}
        if all((q["id"], "main") in have and (q["id"], "samples") in have for q in questions):
            complete.append(k)
    print("\nFinished models: " + (", ".join(cfg["models"][k]["label"] for k in complete) or "none yet"))
    unfinished = [k for k in cfg["models"] if k not in complete]
    if unfinished:
        print("Not finished yet: " + ", ".join(cfg["models"][k]["label"] for k in unfinished)
              + "  -> run this command again later.")
    if args.limit:
        print("\n(This was a test run on a few questions. Run 'python run_all.py' with no options for the real run.)")
        return
    if complete:
        import analyze
        analyze.main(complete)


if __name__ == "__main__":
    main()
