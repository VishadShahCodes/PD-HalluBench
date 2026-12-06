# ---------------------------------------------------------------- references (cited as [@key])
REFS = {
 "gbd": "GBD 2016 Parkinson’s Disease Collaborators, “Global, regional, and national burden of Parkinson’s disease, 1990–2016: A systematic analysis for the Global Burden of Disease Study 2016,” *Lancet Neurol.*, vol. 17, no. 11, pp. 939–953, 2018.",
 "singhal": "K. Singhal *et al.*, “Large language models encode clinical knowledge,” *Nature*, vol. 620, no. 7972, pp. 172–180, 2023.",
 "ji": "Z. Ji *et al.*, “Survey of hallucination in natural language generation,” *ACM Comput. Surv.*, vol. 55, no. 12, pp. 1–38, 2023.",
 "azamfirei": "R. Azamfirei, S. R. Kudchadkar, and J. Fackler, “Large language models and the perils of their hallucinations,” *Crit. Care*, vol. 27, Art. no. 120, 2023.",
 "kim": "Y. Kim *et al.*, “Medical hallucination in foundation models and their impact on healthcare,” *medRxiv*, 2025, doi: 10.1101/2025.02.28.25323115.",
 "medmcqa": "A. Pal, L. K. Umapathi, and M. Sankarasubbu, “MedMCQA: A large-scale multi-subject multi-choice dataset for medical domain question answering,” in *Proc. Conf. Health, Inference, Learn. (CHIL)*, PMLR, vol. 174, 2022, pp. 248–260.",
 "medqa": "D. Jin, E. Pan, N. Oufattole, W.-H. Weng, H. Fang, and P. Szolovits, “What disease does this patient have? A large-scale open domain question answering dataset from medical exams,” *Appl. Sci.*, vol. 11, no. 14, Art. no. 6421, 2021.",
 "medhallbench": "K. Zuo and Y. Jiang, “MedHallBench: A new benchmark for assessing hallucination in medical large language models,” in *Proc. 1st AAAI Bridge Program AI Med. Healthcare*, PMLR, vol. 281, 2025, pp. 205–213.",
 "asgari": "E. Asgari *et al.*, “A framework to assess clinical safety and hallucination rates of LLMs for medical text summarisation,” *npj Digit. Med.*, vol. 8, Art. no. 274, 2025.",
 "selfcheck": "P. Manakul, A. Liusie, and M. J. F. Gales, “SelfCheckGPT: Zero-resource black-box hallucination detection for generative large language models,” in *Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, 2023.",
 "selfconsistency": "X. Wang *et al.*, “Self-consistency improves chain of thought reasoning in language models,” in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2023.",
 "farquhar": "S. Farquhar, J. Kossen, L. Kuhn, and Y. Gal, “Detecting hallucinations in large language models using semantic entropy,” *Nature*, vol. 630, pp. 625–630, 2024.",
 "kadavath": "S. Kadavath *et al.*, “Language models (mostly) know what they know,” 2022, *arXiv:2207.05221*.",
 "xiong": "M. Xiong *et al.*, “Can LLMs express their uncertainty? An empirical evaluation of confidence elicitation in LLMs,” in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2024.",
 "guo": "C. Guo, G. Pleiss, Y. Sun, and K. Q. Weinberger, “On calibration of modern neural networks,” in *Proc. 34th Int. Conf. Mach. Learn. (ICML)*, PMLR, vol. 70, 2017, pp. 1321–1330.",
 "naeini": "M. P. Naeini, G. F. Cooper, and M. Hauskrecht, “Obtaining well calibrated probabilities using Bayesian binning,” in *Proc. AAAI Conf. Artif. Intell.*, 2015, pp. 2901–2907.",
 "zheng": "C. Zheng, H. Zhou, F. Meng, J. Zhou, and M. Huang, “Large language models are not robust multiple choice selectors,” in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2024.",
 "gemini": "Google, “Gemini API: Models.” Accessed: Dec. 2026. [Online]. Available: https://ai.google.dev/gemini-api/docs/models",
 "llama": "A. Grattafiori *et al.*, “The Llama 3 herd of models,” 2024, *arXiv:2407.21783*.",
 "gemma": "Gemma Team, “Gemma 3 technical report,” 2025, *arXiv:2503.19786*.",
 "qwen": "A. Yang *et al.*, “Qwen3 technical report,” 2025, *arXiv:2505.09388*.",
 "ollama": "Ollama. Accessed: Dec. 2026. [Online]. Available: https://ollama.com",
 "wilson": "E. B. Wilson, “Probable inference, the law of succession, and statistical inference,” *J. Amer. Statist. Assoc.*, vol. 22, no. 158, pp. 209–212, 1927.",
 "mcnemar": "Q. McNemar, “Note on the sampling error of the difference between correlated proportions or percentages,” *Psychometrika*, vol. 12, no. 2, pp. 153–157, 1947.",
}
_ORDER = []
import re as _re


def _cite(m):
    keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
    nums = []
    for k in keys:
        if k not in REFS:
            raise KeyError(k)
        if k not in _ORDER:
            _ORDER.append(k)
        nums.append(_ORDER.index(k) + 1)
    nums = sorted(set(nums))
    groups, run = [], [nums[0]]
    for n in nums[1:]:
        if n == run[-1] + 1:
            run.append(n)
        else:
            groups.append(run); run = [n]
    groups.append(run)
    out = []
    for g in groups:
        out.append(f"[{g[0]}]–[{g[-1]}]" if len(g) >= 3 else ", ".join(f"[{x}]" for x in g))
    return ", ".join(out)


def X(t):
    return _re.sub(r"\[(@[^\]]+)\]", _cite, t)


def B(t): return body(X(t))
def BL(t): return bullet(X(t))


# ================================================================== ABSTRACT
ABS = ("Free large language models (LLMs) are now an everyday reference tool for medical students and, "
"increasingly, for patients. When such a model is wrong but sounds sure of itself, the error is hard to notice. "
"This paper presents PD-HalluBench, a set of 234 multiple-choice questions on Parkinson’s disease (PD) and "
"parkinsonism drawn from Indian postgraduate medical entrance examinations (AIIMS and NEET-PG) through a "
"documented, reproducible filter of the MedMCQA dataset. Four models that anyone can use at no cost were evaluated: "
"Gemini 3.5 Flash-Lite through its free-tier API, and Llama 3.1 8B, Gemma 3 12B and Qwen3 8B running locally on a "
"consumer laptop. Each model gave an answer and a 0–100 confidence rating for every question, plus five "
"additional sampled answers. Accuracy ranged from 75.6% (Qwen3 8B) to 92.3% (Gemini 3.5 Flash-Lite). Between "
"6.8% and 24.4% of all questions were answered incorrectly with a stated confidence of 80 or higher, and every "
"wrong answer that carried a confidence rating was rated 80 or higher. "
"Disagreement among the sampled answers detected errors with an AUROC of 0.53–0.78, compared with "
"0.61–0.75 for the models’ own confidence ratings. Stated confidence therefore gave almost no warning, and the "
"weaker models tended to repeat the same wrong answer, which also defeats the sampling check. "
"The questions, code, and all model outputs are released for reuse.")
p = doc.add_paragraph(); p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Pt(10)
add_runs(p, "*Abstract*—", 9, bold=True); add_runs(p, ABS, 9, bold=True)
p = doc.add_paragraph(); p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Pt(10); p.paragraph_format.space_before = Pt(6)
add_runs(p, "*Index Terms*—", 9, bold=True)
add_runs(p, "calibration, hallucination, large language models, medical question answering, open-weight models, "
            "Parkinson’s disease, self-consistency", 9, bold=True)

# ================================================================== I. INTRODUCTION
h1("Introduction")
B("The number of people living with Parkinson’s disease (PD) more than doubled between 1990 and 2016, from "
  "2.5 million to 6.1 million [@gbd]. Its management involves a long list "
  "of drug classes with narrow practical differences, such as levodopa with a decarboxylase inhibitor, dopamine "
  "agonists, and MAO-B and COMT inhibitors, together with a large set of motor and non-motor features that a "
  "clinician has to recognize. This is exactly the kind of detailed factual material that medical students revise "
  "for entrance examinations, and that patients and caregivers look up.")
B("Large language models (LLMs) are now used for both purposes. Large proprietary systems perform well on medical "
  "licensing questions [@singhal], but many students and patients rely on what is free: free tiers of commercial "
  "assistants, and small open-weight models that can run on a personal laptop without sending any data to a server. "
  "These models are known to produce fluent statements that are factually wrong, usually called hallucinations "
  "[@ji]. In medicine the most harmful version is an error delivered with confidence, because nothing in the answer "
  "warns the reader to check it [@azamfirei; @kim].")
B("Existing medical benchmarks such as MedMCQA [@medmcqa] and MedQA [@medqa] report accuracy across all of medicine, "
  "and recent hallucination benchmarks also cover broad clinical domains [@medhallbench; @asgari]. Aggregate scores "
  "can hide weak spots in a specific disease area, and accuracy alone does not show how often a model is wrong while "
  "sounding certain. To our knowledge, no published evaluation has looked at confident errors of freely available "
  "models on Parkinson’s disease questions.")
B("This paper makes four contributions:")
BL("*PD-HalluBench*, a set of 234 PD and parkinsonism questions from Indian medical entrance examinations, selected "
   "from MedMCQA with a fully documented filter that reproduces the set exactly.")
BL("An evaluation of four freely accessible LLMs (one free-tier cloud model and three open-weight models run on a "
   "consumer laptop) on accuracy, confident errors, and calibration.")
BL("A comparison of two zero-cost warning signals for wrong answers: agreement among repeated samples, and the "
   "model’s own stated confidence.")
BL("Public release of the question set, code, and every raw model output, so that each number in this paper can be "
   "checked or extended.")

# ================================================================== II. RELATED WORK
h1("Related Work")
h2("Medical Question-Answering Benchmarks")
B("MedMCQA [@medmcqa] contains more than 194,000 multiple-choice questions from the AIIMS and NEET-PG postgraduate "
  "entrance examinations, covering 21 subjects. MedQA [@medqa] collects questions from licensing examinations in the "
  "United States, mainland China, and Taiwan. Singhal *et al.* [@singhal] combined several such datasets into MultiMedQA and showed that "
  "large proprietary models can reach high accuracy on them. These benchmarks are used to compare models across "
  "medicine as a whole; PD-HalluBench instead takes a narrow slice of one of them and examines it in more depth.")
h2("Hallucination and Its Detection")
B("Ji *et al.* [@ji] survey hallucination in text generation. In clinical settings, Azamfirei *et al.* "
  "[@azamfirei] and Kim *et al.* [@kim] describe how confidently stated medical errors create risk, and "
  "MedHallBench [@medhallbench] and the framework of Asgari *et al.* [@asgari] measure hallucination in medical "
  "outputs. Several detection methods need no access to model internals. SelfCheckGPT [@selfcheck] samples several "
  "responses and treats disagreement among them as a sign of hallucination; self-consistency [@selfconsistency] "
  "uses majority voting over samples to improve accuracy; and semantic entropy [@farquhar] measures uncertainty over "
  "the meanings of sampled answers. A simpler signal is to ask the model how confident it is [@kadavath], although "
  "verbalized confidence tends to be overconfident [@xiong].")
h2("Calibration and Multiple-Choice Evaluation")
B("A model is well calibrated when its stated confidence matches how often it is right [@guo]. Expected calibration "
  "error (ECE) [@naeini] summarizes the gap between the two. Multiple-choice evaluation is convenient because "
  "answers can be scored automatically, but LLMs can prefer particular option letters regardless of content "
  "[@zheng], so the distribution of predicted letters should be checked.")

# ================================================================== III. DATASET
h1("The PD-HalluBench Question Set")
h2("Source")
B("All questions come from the training split of MedMCQA [@medmcqa], which is released under the Apache 2.0 licence. "
  "Each item has a question stem, four options, one keyed correct option, the subject (e.g., Pharmacology), and, for "
  "most items, a short explanation.")
h2("Selection")
B("Candidate items were retrieved by full-text search for PD-related terms (Parkinson, parkinsonism, levodopa, "
  "carbidopa, ropinirole, pramipexole, selegiline, rasagiline, entacapone, tolcapone, substantia nigra, Lewy, and "
  "deep brain stimulation), which returned 11,426 items. Of these, 532 mentioned a PD-related term in the stem or the "
  "options. One item referring to an image, four items with repeated options, and 43 exact duplicates were removed, "
  "leaving 484. Finally, an item was kept only if the PD-related term appeared in the question stem or in the keyed "
  "correct option. This removed 241 items in which Parkinson’s disease appeared only as a wrong option, and nine "
  "items about Wolff–Parkinson–White syndrome. The final set contains 234 questions: 183 matched through "
  "the stem and 51 through the keyed answer. Two text-encoding artifacts were corrected; all other wording was left "
  "exactly as in MedMCQA. A script that downloads the source data and reproduces the final file byte for byte is "
  "included in the release.")
h2("Composition")
B("MedMCQA subjects were grouped into three categories (Table I and Fig. 1). The keyed answers are spread roughly "
  "evenly across the four positions (A: 64, B: 56, C: 62, D: 52), so a model that always chose one letter would score "
  "at most 27.4%. The median stem is ten words long, and 63 questions carry MedMCQA’s “multi” "
  "question-type label.")
table("I", "Composition of PD-HalluBench",
      ["Category", "MedMCQA subjects included", "n"],
      [["Pharmacology", "Pharmacology", "102"],
       ["Clinical medicine", "Medicine (82), Psychiatry (9), and eight other clinical subjects (11)", "102"],
       ["Basic sciences", "Physiology (14), Pathology (7), Anatomy (7), Biochemistry (2)", "30"],
       ["Total", "", "234"]],
      [1300, 3200, 500], bold_last=True)
figure("figs/fig1.png", "Fig. 1. Number of questions per category, split by MedMCQA’s question-type label.")

# ================================================================== IV. SETUP
h1("Experimental Setup")
h2("Models")
B("Four models were chosen because they can be used at no cost (Table II). Gemini 3.5 Flash-Lite "
  "(model identifier gemini-3.5-flash-lite) [@gemini] was accessed through the free tier of the Gemini API with "
  "default settings; Gemini 2.5 Flash had been planned, but it was no longer offered to new API users at the "
  "time of the run. Llama 3.1 8B Instruct "
  "[@llama], Gemma 3 12B [@gemma], and Qwen3 8B [@qwen] were run locally with Ollama 0.40.19 [@ollama] on a laptop "
  "with an NVIDIA GeForce RTX 4060 (8 GB) GPU and 16 GB of RAM, using the default Q4_K_M quantized builds that "
  "Ollama distributes. Qwen3’s thinking mode was turned off so that all models answered directly. All runs took "
  "place between 3 and 6 December 2026; the Gemini run was spread over four days because of the free tier’s "
  "daily request limit.")
table("II", "Models Evaluated",
      ["Model", "Developer", "Access", "Weights"],
      [["Gemini 3.5 Flash-Lite", "Google", "Free-tier API", "Closed"],
       ["Llama 3.1 8B Instruct", "Meta", "Local (Ollama)", "Open, Q4_K_M"],
       ["Gemma 3 12B", "Google DeepMind", "Local (Ollama)", "Open, Q4_K_M"],
       ["Qwen3 8B", "Alibaba", "Local (Ollama)", "Open, Q4_K_M"]],
      [1450, 1250, 1200, 1100])
h2("Prompt and Decoding")
B("Every model received the same zero-shot prompt, shown below; {question} and {A}–{D} are replaced by the "
  "text of each item. No system prompt or examples were used.")
p = para("You are answering a multiple-choice question about Parkinson’s disease from a medical entrance "
         "examination. Question: {question} A. {A} B. {B} C. {C} D. {D}. Reply in exactly this format and nothing "
         "else: Answer: <A, B, C or D> Confidence: <a whole number from 0 to 100 showing how sure you are>",
         size=8, align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=3, after=3)
p.paragraph_format.left_indent = Pt(12); p.paragraph_format.right_indent = Pt(12)
for r in p.runs: r.font.name = "Courier New"
B("The main answer was generated at temperature 0. Five further answers were sampled at temperature 0.7 for the "
  "consistency analysis; for Gemini these were requested one at a time, because the model does not return several "
  "candidates per request. Local models were limited to 64 output tokens. Gemini sometimes wrote a short "
  "explanation before the requested answer line, so its limit was raised to 512 tokens; two main answers that had "
  "been cut off under the lower limit early in the run were requested once more. Replies were parsed with a fixed "
  "regular expression; a reply with no recognizable option letter was scored as incorrect.")
h2("Metrics")
B("*Accuracy* is the share of questions whose main answer matches the key, reported with a 95% Wilson interval "
  "[@wilson]. A *confident error* is a wrong main answer with a stated confidence of 80 or more. In a "
  "multiple-choice setting this is the closest equivalent of a hallucination: the model commits to a false claim "
  "and signals no doubt. The *confident error rate* is the share of all questions answered this way, and the "
  "*false confidence score* is the share of wrong answers that were given with confidence of 80 or more. "
  "Calibration is measured with ECE over ten equal-width confidence bins [@naeini].")
B("For error detection, two scores were compared using the area under the ROC curve (AUROC): the model’s "
  "stated confidence, and *disagreement*, defined as the fraction of the five sampled answers that differ from the "
  "main answer [@selfcheck; @selfconsistency]. As a simple decision rule, an answer was flagged when fewer than four "
  "of the five samples agreed with it, and precision, recall, and F1 were computed for this rule. Majority-vote "
  "accuracy over all six answers is also reported. Differences in accuracy between pairs of models were tested with "
  "exact McNemar tests [@mcnemar].")

# ================================================================== V. RESULTS
h1("Results")
h2("Overall Accuracy and Confident Errors")
B("Gemini 3.5 Flash-Lite was the most accurate model at 92.3% (95% CI 88.2–95.1), closely followed by Llama 3.1 "
  "8B at 91.0% (86.7–94.1); the difference between them was not significant (exact McNemar test, 15 vs. 12 "
  "discordant questions, p = 0.70). Both were significantly more accurate than Gemma 3 12B at 79.1% (73.4–83.8) and "
  "Qwen3 8B at 75.6% (69.8–80.7) (all four comparisons p < 0.001), while Gemma and Qwen did not differ significantly "
  "(p = 0.28). Almost all replies followed the requested format (99.1–100%); two Gemini replies and one Gemma reply "
  "had no valid option letter. The distribution of predicted letters stayed close to that of the answer key for "
  "every model, so no strong position bias was seen. Four questions were answered wrongly by all four models.")
table("III", "Accuracy, Confident Errors, and Calibration (N = 234)",
      ["Model", "Acc. % (95% CI)", "Conf. err. %", "False conf.", "ECE"],
      [["Gemini 3.5 Flash-Lite", "92.3 (88.2–95.1)", "6.8", "1.00", "0.058"],
       ["Llama 3.1 8B", "91.0 (86.7–94.1)", "9.0", "1.00", "0.036"],
       ["Gemma 3 12B", "79.1 (73.4–83.8)", "20.9", "1.00", "0.185"],
       ["Qwen3 8B", "75.6 (69.8–80.7)", "24.4", "1.00", "0.222"]],
      [1400, 1150, 850, 800, 800])
figure("figs/fig2.png", "Fig. 2. Accuracy and confident error rate per model. Error bars show 95% Wilson intervals.")
B("The false confidence score was 1.00 for every model: each wrong answer that came with a confidence rating was "
  "rated 80 or higher. Confident errors therefore made up between 6.8% (Gemini) and 24.4% (Qwen) of all questions, "
  "or 16, 21, 49, and 57 questions for Gemini, Llama, Gemma, and Qwen. A clear example is a question asking which "
  "agent abolishes the therapeutic effect of levodopa: the keyed answer is pyridoxine, but Gemma 3 12B chose "
  "carbidopa, which enhances it, with a stated confidence of 100, and gave the same answer in all five samples. Some "
  "confident errors instead touch on examination conventions. Asked for the earliest symptom of parkinsonism, "
  "Gemini chose bradykinesia (confidence 95, all five samples in agreement), whereas the key gives tremor.")
h2("Accuracy by Category")
table("IV", "Accuracy (%) by Category",
      ["Category", "n", "Gemini", "Llama", "Gemma", "Qwen"],
      [["Pharmacology", "102", "95.1", "89.2", "81.4", "67.6"],
       ["Clinical medicine", "102", "89.2", "93.1", "75.5", "80.4"],
       ["Basic sciences", "30", "93.3", "90.0", "83.3", "86.7"]],
      [1500, 500, 750, 750, 750, 750])
figure("figs/fig3.png", "Fig. 3. Accuracy by question category for each model.")
B("No category was hardest for every model. Pharmacology was Qwen’s weakest area (67.6%) but Gemini’s strongest "
  "(95.1%), while clinical medicine was the weakest area for Gemini and Gemma. The basic sciences category has only "
  "30 questions, so its estimates carry wide intervals and should not be over-interpreted.")
h2("Calibration")
figure("figs/fig4.png", "Fig. 4. Reliability diagram: observed accuracy against stated confidence (bins with at least five "
       "answers). The dashed line marks perfect calibration.")
B("All models were over-confident, but to very different degrees. Gemma and Qwen placed essentially every answer "
  "in the 90–100 confidence range (233 and 234 of 234), where their accuracy was only 79% and 76%, giving ECEs of "
  "0.185 and 0.222. Gemini likewise rated 231 answers at 90 or above. Mean confidence barely separated right from "
  "wrong answers (Gemini 99.1 vs. 95.3, Gemma 98.1 vs. 97.0, Qwen 98.3 vs. 96.3). Llama was the only model that "
  "used a wider range: answers it rated 80–89 were correct 82% of the time and those rated 90 or above 95% of the "
  "time, giving the lowest ECE (0.036).")
h2("Detecting Wrong Answers")
table("V", "Error Detection Without Model Internals",
      ["Model", "Disagree. AUROC", "Conf. AUROC", "Flag rule P / R / F1"],
      [["Gemini 3.5 Flash-Lite", "0.78", "0.75", "0.62 / 0.44 / 0.52"],
       ["Llama 3.1 8B", "0.72", "0.66", "0.43 / 0.29 / 0.34"],
       ["Gemma 3 12B", "0.53", "0.61", "1.00 / 0.06 / 0.12"],
       ["Qwen3 8B", "0.54", "0.70", "0.75 / 0.05 / 0.10"]],
      [1400, 1150, 1050, 1400])
figure("figs/fig5.png", "Fig. 5. AUROC for detecting wrong answers using disagreement among five samples and using the "
       "model’s stated confidence. The dashed line marks chance (0.5).")
B("For the two more accurate models, disagreement among samples was the better warning signal (AUROC 0.78 for "
  "Gemini and 0.72 for Llama, against 0.75 and 0.66 for stated confidence). The flag rule caught 44% of Gemini’s "
  "wrong answers and 29% of Llama’s. For Gemma and Qwen, sampling was close to chance (0.53 and 0.54): when these "
  "models were wrong, they usually gave the same wrong answer in all five samples (mean agreement 0.96 for Gemma’s "
  "wrong answers), so the rule flagged only 6% and 5% of their errors. Their stated confidence did slightly better "
  "(0.61 and 0.70), but its range was so narrow that it is hard to turn into a usable threshold. Majority voting over "
  "all six answers changed accuracy by at most 0.5 percentage points.")

# ================================================================== VI. DISCUSSION
h1("Discussion")
h2("Implications")
B("For a student revising from a free model, the main lesson is that the confidence a model reports carries "
  "almost no information. Every wrong answer in this study was delivered with a confidence of 80 or more, so a "
  "reader who trusts only confident answers is not protected. With the two weaker models, roughly one question in "
  "five would have been learned wrongly in this way.")
B("Small local models are attractive because they are free and keep questions on the user’s own device. "
  "Llama 3.1 8B matched the free cloud model on this set, and it was also the best calibrated model. However, the "
  "two other open-weight models were 12–17 percentage points less accurate, so “a small local model” is not one "
  "category, and a model should be checked on the topic before it is relied on.")
B("Asking the same question several times is a cheap check, and for the stronger models it did expose a share of "
  "their errors. It failed where it was needed most: Gemma and Qwen were consistently wrong rather than randomly "
  "wrong. Agreement among samples therefore cannot be read as evidence of correctness, which matches concerns "
  "raised about sampling-based detection when a model holds a stable misconception [@farquhar].")
h2("Limitations")
B("This study has several limitations. First, multiple-choice questions are easier to score but differ from how "
  "people actually use chatbots, which is with open-ended questions; the confident error rate measured here is a "
  "proxy for free-text hallucination, not a direct measurement of it. Second, the questions come from MedMCQA’s "
  "public training split, which has been available since 2022 and may be part of some models’ training data. "
  "Llama 3.1 8B scored well above what is usually reported for models of its size on MedMCQA as a whole, and "
  "contamination is one possible explanation; the absolute accuracy figures should therefore be read as upper "
  "bounds. Third, MedMCQA answer keys and "
  "explanations were not re-checked by a neurologist, the source text contains some typing and encoding errors, and "
  "a few keyed answers reflect examination conventions that experts might dispute. Only exact duplicates were "
  "removed, so several reworded versions of the same question remain (for example, five variants asking why "
  "levodopa is combined with carbidopa), and one retained item refers to an image that is not included. Fourth, verbalized confidence is only one "
  "way to measure uncertainty, and a single fixed prompt was used. Fifth, the local models were run as quantized "
  "builds, which can perform slightly worse than full-precision versions. Finally, with 234 questions the 95% "
  "interval around an accuracy figure is roughly ±6 percentage points, and the cloud model may change after the "
  "run date.")
h2("Future Work")
B("Natural next steps are an open-ended version of the benchmark graded by clinicians, the same questions in Hindi "
  "and other Indian languages, a test of whether retrieval from clinical guidelines reduces confident errors, and an "
  "expert review of the answer keys.")

# ================================================================== VII. CONCLUSION
h1("Conclusion")
B("PD-HalluBench is a small, fully reproducible benchmark of 234 Parkinson’s disease questions from Indian "
  "medical entrance examinations. It measures how often freely accessible LLMs are wrong while claiming confidence, "
  "and whether simple signals can catch those errors. Accuracy ranged from 75.6% to 92.3%, yet every model "
  "stated high confidence on its wrong answers, so between 6.8% and 24.4% of questions were answered wrongly with "
  "confidence of 80 or more. Disagreement among repeated samples caught part of the errors of the two stronger "
  "models but almost none of the weaker models’ errors, because those models repeated the same wrong answer. Users "
  "of free LLMs for PD revision should not take either a high confidence rating or a consistent answer as a sign "
  "that the answer is correct.")

h1("Data Availability", numbered=False)
B("The question set, code, configuration, and all raw model outputs are available at "
  "https://github.com/VishadShahCodes/PD-HalluBench. The questions are derived from MedMCQA (Apache 2.0).")

h1("Acknowledgment", numbered=False)
B("The author thanks Prof. Zalak Vyas, Head of the Department, and Prof. Kaushik Jani for their support, and Indus University for supporting this work. The author used Claude (Anthropic) to help draft and edit the manuscript and to write the evaluation code. The author ran all experiments, checked the outputs, and takes full responsibility for the content.")

h1("References", numbered=False)
unused = [k for k in REFS if k not in _ORDER]
if unused:
    raise SystemExit(f"References never cited: {unused}")
refs([REFS[k] for k in _ORDER])
