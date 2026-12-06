"""How questions.csv was built (for reproducibility; you do NOT need to run this).

Source: MedMCQA (Pal et al., CHIL 2022), training split, Hugging Face dataset
"openlifescienceai/medmcqa", licence Apache-2.0.

1. Full-text search of the Hugging Face dataset-viewer API for the terms in TERMS.
2. Keep a question only if the question stem OR the keyed correct option mentions Parkinson's disease,
   parkinsonism, or a Parkinson's drug or structure (regex PD). Questions where Parkinson's appears only
   as a wrong option are excluded, and Wolff-Parkinson-White questions are excluded.
3. Drop questions with a missing answer key, an empty or duplicate option, a reference to an image, and
   exact duplicates (same normalised question + options).
4. Fix two encoding artefacts ("&;" and the Unicode replacement character). Other source typos are left
   unchanged so the text matches MedMCQA.
5. Group MedMCQA subjects into Pharmacology / Basic sciences / Clinical medicine (all other subjects).

Usage:  python build_question_set.py      (needs internet; writes questions_rebuilt.csv)
"""
import collections, csv, json, os, re, time, urllib.parse, urllib.request

TERMS = ["parkinson", "parkinsonism", "levodopa", "carbidopa", "substantia nigra", "ropinirole", "pramipexole",
         "selegiline", "rasagiline", "entacapone", "tolcapone", "lewy", "deep brain stimulation"]


def fetch(split="train"):
    out = {}
    for term in TERMS:
        off = 0
        while True:
            url = "https://datasets-server.huggingface.co/search?" + urllib.parse.urlencode(dict(
                dataset="openlifescienceai/medmcqa", config="default", split=split, query=term, offset=off, length=100))
            d = None
            for _ in range(5):
                try:
                    d = json.load(urllib.request.urlopen(url, timeout=30))
                    if "error" in d:
                        raise RuntimeError(d["error"])
                    break
                except Exception:
                    d = None
                    time.sleep(10)
            if d is None:
                raise SystemExit(f"Could not download '{term}' at offset {off}; try again later.")
            for r in d.get("rows", []):
                out[r["row"]["id"]] = r["row"]
            off += 100
            if off >= d.get("num_rows_total", 0) or not d.get("rows"):
                break
        print(term, "->", len(out), "candidate rows")
    return list(out.values())

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "questions_rebuilt.csv")
rows = fetch()
PD = re.compile(r"parkinson|levodopa|\bl\W?dopa\b|carbidopa|ropinirole|pramipexole|rotigotine|selegiline|rasagiline|safinamide|entacapone|tolcapone|opicapone|substantia nigra|deep brain stim|lewy bod", re.I)
WPW = re.compile(r"wolff|parkinson\W*white", re.I)
def clean(s):
    s = re.sub(r"(?<=[A-Za-z])\ufffd(?=s\b)", "'", s or "")
    s = s.replace("&;", "'").replace("\ufffd", "-").replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip()
PRE = re.compile(r"parkinson|levodopa|l-dopa|carbidopa|ropinirole|pramipexole|selegiline|rasagiline|entacapone|tolcapone|substantia nigra|deep brain stim", re.I)
IMG = re.compile(r"\b(image|picture|photograph|figure|x-ray shown|shown below|shown in|given below|identify the)\b", re.I)
keep, why, seen = [], collections.Counter(), set()
for r in rows:
    raw_opts = [r.get(k) or "" for k in ("opa", "opb", "opc", "opd")]
    text = (r["question"] or "") + " " + " ".join(raw_opts)
    if not PRE.search(text): why["no PD term"] += 1; continue
    if r.get("cop") not in (0, 1, 2, 3): why["no answer key"] += 1; continue
    if IMG.search(r["question"] or ""): why["image"] += 1; continue
    if any(not o.strip() for o in raw_opts): why["empty option"] += 1; continue
    if len(set(o.strip().lower() for o in raw_opts)) < 4: why["duplicate options"] += 1; continue
    norm = re.sub(r"\W+", " ", text.lower()).strip()
    if norm in seen: why["duplicate question"] += 1; continue
    seen.add(norm)
    opts = [clean(r[k]) for k in ("opa","opb","opc","opd")]
    stem = clean(r["question"]); gold = opts[r["cop"]]
    def hit(t): return PD.search(WPW.sub("", t))
    if WPW.search(stem): why["WPW"] += 1; continue
    if hit(stem): why["stem"] += 1
    elif hit(gold): why["gold option"] += 1
    else: why["only distractor"] += 1; continue
    keep.append(dict(r, question=stem, opa=opts[0], opb=opts[1], opc=opts[2], opd=opts[3], exp=clean(r.get("exp"))))
print("kept", len(keep), dict(why))
print(collections.Counter(r["subject_name"] for r in keep).most_common())
GROUP = {"Pharmacology": "Pharmacology", "Physiology": "Basic sciences", "Pathology": "Basic sciences",
         "Anatomy": "Basic sciences", "Biochemistry": "Basic sciences", "Microbiology": "Basic sciences"}
keep.sort(key=lambda r: r["id"])
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "medmcqa_id", "category", "subject", "topic", "choice_type", "question", "A", "B", "C", "D", "answer", "explanation"])
    for i, r in enumerate(keep, 1):
        w.writerow([f"PD{i:03d}", r["id"], GROUP.get(r["subject_name"], "Clinical medicine"), r["subject_name"],
                    r.get("topic_name") or "", r["choice_type"], r["question"], r["opa"], r["opb"], r["opc"], r["opd"],
                    "ABCD"[r["cop"]], r["exp"]])
print("categories", collections.Counter(GROUP.get(r["subject_name"], "Clinical medicine") for r in keep))
print("gold letters", collections.Counter("ABCD"[r["cop"]] for r in keep))
