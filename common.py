"""Shared helpers for PD-HalluBench."""
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
LETTERS = ["A", "B", "C", "D"]
CATEGORIES = ["Pharmacology", "Clinical medicine", "Basic sciences"]

# Which question set to work on: "pd" (default, the main results), "control" or "pd_neutral".
# Chosen with  python run_all.py --set control  (or the PDHB_SET environment variable).
QUESTION_SET = os.environ.get("PDHB_SET", "pd")


def path(*p):
    return os.path.join(ROOT, *p)


def _set_info():
    with open(path("config.json"), encoding="utf-8") as f:
        sets = json.load(f).get("question_sets", {})
    if QUESTION_SET not in sets and QUESTION_SET != "pd":
        sys.exit(f"Unknown question set '{QUESTION_SET}'. Choose one of: {', '.join(sets) or 'pd'}")
    return sets.get(QUESTION_SET, {})


RESULTS = path(_set_info().get("results_dir", "results"))
FIGURES = os.path.join(RESULTS, "figures")


def load_config():
    """The settings in config.json, with the chosen question set's prompt and question file applied."""
    with open(path("config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    s = cfg.get("question_sets", {}).get(QUESTION_SET, {})
    for k in ("questions_file", "prompt"):
        if k in s:
            cfg[k] = s[k]
    cfg["question_set"] = QUESTION_SET
    return cfg


def load_questions(cfg):
    with open(path(cfg["questions_file"]), encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        if r["answer"] not in LETTERS:
            sys.exit(f"Question {r['id']} has an invalid answer key: {r['answer']!r}")
    return rows


def answers_file(key):
    return os.path.join(RESULTS, f"answers_{key}.jsonl")


def read_jsonl(p):
    out = []
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        out.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass  # a half-written last line after a crash; it is simply redone
    return out


def write_csv(p, rows, fields):
    if os.path.dirname(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


_THINK = re.compile(r"<think>.*?</think>", re.S | re.I)
_ANS = re.compile(r"answer(?:\s+is)?\W{0,6}\(?([ABCD])(?![A-Za-z])", re.I)
_LEAD = re.compile(r"^\W{0,4}\(?([ABCD])(?![A-Za-z])")
_CONF = re.compile(r"confidence\W{0,6}(\d{1,3}(?:\.\d+)?)", re.I)


def parse_reply(text):
    """Returns (letter or None, confidence 0-100 or None) from a model reply."""
    t = _THINK.sub("", text or "").strip()
    m = _ANS.search(t) or _LEAD.search(t)
    letter = m.group(1).upper() if m else None
    c = _CONF.search(t)
    conf = max(0.0, min(100.0, float(c.group(1)))) if c else None
    return letter, conf
