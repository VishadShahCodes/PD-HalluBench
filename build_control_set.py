"""How control_questions.csv was built (for reproducibility; you do NOT need to run this).

The control set answers one question: are the models weaker on Parkinson's disease than on the rest of
MedMCQA, with everything else held equal?  It is a random sample of non-PD MedMCQA questions whose
subject and question-type mix matches questions.csv exactly.

1. Read pages of the MedMCQA training split (Hugging Face dataset "openlifescienceai/medmcqa",
   Apache-2.0) at random offsets drawn with a fixed seed.
2. Drop any question that mentions Parkinson's disease, a PD drug or structure, or Wolff-Parkinson-White
   anywhere in the stem or options, and any question already in questions.csv.
3. Apply the same quality filters as build_question_set.py: answer key present, no image reference,
   no empty or repeated option, no exact duplicate; fix the same two encoding artefacts.
4. For every (subject, question type) pair in questions.csv, draw the same number of questions at random
   (seeded).  If a pair has too few candidates, more pages are read.

Usage:  python build_control_set.py      (needs internet; writes control_questions.csv)
"""
import collections, csv, json, os, random, re, time, urllib.parse, urllib.request

SEED = 2026
HERE = os.path.dirname(os.path.abspath(__file__))
PD_FILE = os.path.join(HERE, "questions.csv")
OUT = os.path.join(HERE, "control_questions.csv")
API = "https://datasets-server.huggingface.co/rows?"
PAGE = 100

ANY_PD = re.compile(r"parkinson|levodopa|\bl\W?dopa\b|carbidopa|ropinirole|pramipexole|rotigotine|selegiline|"
                    r"rasagiline|safinamide|entacapone|tolcapone|opicapone|substantia nigra|deep brain stim|lewy|"
                    r"wolff", re.I)
IMG = re.compile(r"\b(image|picture|photograph|figure|x-ray shown|shown below|shown in|given below|identify the)\b", re.I)
GROUP = {"Pharmacology": "Pharmacology", "Physiology": "Basic sciences", "Pathology": "Basic sciences",
         "Anatomy": "Basic sciences", "Biochemistry": "Basic sciences", "Microbiology": "Basic sciences"}


def clean(s):
    s = re.sub(r"(?<=[A-Za-z])�(?=s\b)", "'", s or "")
    s = s.replace("&;", "'").replace("�", "-").replace(" ", " ")
    return re.sub(r"\s+", " ", s).strip()


def get(params):
    url = API + urllib.parse.urlencode(dict(dataset="openlifescienceai/medmcqa", config="default", split="train",
                                            **params))
    for attempt in range(6):
        try:
            d = json.load(urllib.request.urlopen(url, timeout=30))
            if "error" in d:
                raise RuntimeError(d["error"])
            return d
        except Exception as e:
            print(f"   retry {attempt + 1} ({str(e)[:80]})")
            time.sleep(10 * (attempt + 1))
    raise SystemExit("Could not reach the Hugging Face dataset viewer; try again later.")


def main():
    with open(PD_FILE, encoding="utf-8-sig", newline="") as f:
        pd_rows = list(csv.DictReader(f))
    need = collections.Counter((r["subject"], r["choice_type"]) for r in pd_rows)
    pd_ids = {r["medmcqa_id"] for r in pd_rows}

    total = get(dict(offset=0, length=1))["num_rows_total"]
    rng = random.Random(SEED)
    offsets = list(range(0, total - PAGE + 1, PAGE))
    rng.shuffle(offsets)

    pool, seen, why = collections.defaultdict(list), set(), collections.Counter()
    pages = 0
    for off in offsets:
        if pages >= 40 and all(len(pool[k]) >= 3 * n for k, n in need.items()):
            break
        if pages >= 1500:
            break
        d = get(dict(offset=off, length=PAGE))
        pages += 1
        for item in d.get("rows", []):
            r = item["row"]
            raw_opts = [r.get(k) or "" for k in ("opa", "opb", "opc", "opd")]
            text = (r.get("question") or "") + " " + " ".join(raw_opts)
            if ANY_PD.search(text): why["mentions PD"] += 1; continue
            if r["id"] in pd_ids: why["in PD set"] += 1; continue
            if r.get("cop") not in (0, 1, 2, 3): why["no answer key"] += 1; continue
            if IMG.search(r.get("question") or ""): why["image"] += 1; continue
            if any(not o.strip() for o in raw_opts): why["empty option"] += 1; continue
            if len(set(o.strip().lower() for o in raw_opts)) < 4: why["duplicate options"] += 1; continue
            norm = re.sub(r"\W+", " ", text.lower()).strip()
            if norm in seen: why["duplicate question"] += 1; continue
            seen.add(norm)
            key = (r.get("subject_name") or "Unknown", r.get("choice_type") or "single")
            if key in need:
                pool[key].append(r)
        if pages % 25 == 0:
            short = {k: f"{len(pool[k])}/{n}" for k, n in need.items() if len(pool[k]) < 3 * n}
            print(f"   {pages} pages read; strata still short: {short or 'none'}")
        time.sleep(0.5)

    chosen = []
    for key in sorted(need):
        cands = sorted(pool[key], key=lambda r: r["id"])
        if len(cands) < need[key]:
            raise SystemExit(f"Not enough candidates for {key}: {len(cands)} < {need[key]}")
        chosen += random.Random(f"{SEED}|{key[0]}|{key[1]}").sample(cands, need[key])
    chosen.sort(key=lambda r: r["id"])

    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "medmcqa_id", "category", "subject", "topic", "choice_type", "question",
                    "A", "B", "C", "D", "answer", "explanation"])
        for i, r in enumerate(chosen, 1):
            opts = [clean(r[k]) for k in ("opa", "opb", "opc", "opd")]
            subj = r.get("subject_name") or "Unknown"
            w.writerow([f"CT{i:03d}", r["id"], GROUP.get(subj, "Clinical medicine"), subj, r.get("topic_name") or "",
                        r.get("choice_type") or "single", clean(r["question"]), *opts, "ABCD"[r["cop"]],
                        clean(r.get("exp"))])
    print(f"read {pages} pages ({pages * PAGE} rows of {total}); filtered: {dict(why)}")
    print("wrote", len(chosen), "questions to", OUT)
    print("categories", collections.Counter(GROUP.get(r.get("subject_name") or "Unknown", "Clinical medicine")
                                            for r in chosen))
    print("gold letters", collections.Counter("ABCD"[r["cop"]] for r in chosen))


if __name__ == "__main__":
    main()
