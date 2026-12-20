# Datasheet for PD-HalluBench

This datasheet follows the question groups of Gebru et al., "Datasheets for Datasets" (Communications of the ACM, 2021). It covers both question sets and the released model outputs.

## Motivation

**Why was the dataset created?** To measure how often freely accessible large language models give wrong answers with high stated confidence on Parkinson's disease (PD) questions, and to check whether PD questions are harder for them than other medical questions.

**Who created it, and who paid for it?** Vishad Shah, a student at the Department of Computer Science and Engineering, Indus University, Ahmedabad, India. There was no external funding.

## Composition

**What does it contain?**

- `questions.csv`: 234 multiple-choice questions on PD and parkinsonism (ids PD001 to PD234).
- `control_questions.csv`: 234 multiple-choice questions on other medical topics (ids CT001 to CT234), matched to the first set by subject and question type.
- `results`, `results_control`, `results_pd_neutral`: every raw reply of four models under three conditions. Each condition has one main answer and five sampled answers per model and question, which makes 16,848 replies in total.
- `results_pd_recheck`: 702 main answers from a repeat run of the three local models on a newer Ollama version.

**What does each question consist of?** An id, the MedMCQA id, a category, the MedMCQA subject and topic, the question type, the stem, four options, the keyed answer letter, and the MedMCQA explanation where there is one.

**Is it a sample of a larger set?** Yes. Both sets come from the training split of MedMCQA. The PD set contains every item that passed the documented filter. The control set is a seeded random sample.

**Are there errors or redundancies?** Yes.

- The source text contains typing and encoding errors. Only two kinds of encoding artifact were repaired.
- The answer keys come from MedMCQA and were not re-checked by a neurologist. Some follow examination conventions that experts might dispute.
- Exact duplicates were removed, but reworded versions of the same question remain. For example, seven PD questions ask why levodopa is combined with carbidopa, and at least three pairs differ only in spelling or punctuation.
- At least one PD question refers to an image that is not included.

**Does it contain personal or sensitive data?** It contains examination questions, not patient records. Some stems are short clinical vignettes, and one vignette that appears twice uses a surname ("Mr. Ghai"), exactly as in MedMCQA. We have no indication that it refers to a real patient.

**Could any content be upsetting?** The questions describe diseases, drug side effects and, in some control items, injury or death, in the usual language of medical examinations.

## Collection process

**Where do the questions come from?** MedMCQA (Pal, Umapathi and Sankarasubbu, 2022), which collected them from Indian medical entrance examinations and preparation material. They were downloaded through the public Hugging Face dataset viewer. No new questions were written, and nobody was recruited or paid.

**How were the PD questions selected?** By a keyword search for 13 PD-related terms, followed by quality filters. An item was kept only if a PD-related term appears in the stem or in the keyed answer. `build_question_set.py` contains every step and reproduces the file exactly.

**How were the control questions selected?** MedMCQA was read in blocks of 100 rows in a random order with a fixed seed (2026). Items that mention a PD term in the stem or options were dropped, the same quality filters were applied, and the same number of items was drawn for each combination of subject and question type. `build_control_set.py` contains every step.

**When were the model outputs collected?** PD questions with the PD prompt: 3 to 6 December 2026. The other two conditions: 8 to 19 December 2026. The version re-check: 9 December 2026. All times in the files are UTC.

## Preprocessing

**What was changed?** White space was normalized and two encoding artifacts were repaired. All other wording is as in MedMCQA. Subjects were grouped into three categories (pharmacology, clinical medicine, basic sciences).

**Is the raw data available?** Yes, MedMCQA is public, and every item keeps its MedMCQA id.

## Uses

**What is it meant for?** Research on the accuracy, calibration and error detection of language models on medical multiple-choice questions, and research on how prompts and question filters affect benchmark scores.

**How should it be used?** Use the neutral prompt. The original prompt names Parkinson's disease, and for 51 questions the PD-related term appears only in the correct answer, so that prompt hints at the answer. Compare PD scores with the control set before drawing conclusions about the topic.

**What should it not be used for?** It should not be used to give medical advice, to teach patients, to guide treatment, or to certify a model as safe for clinical use. A high score shows only that a model answers these examination questions well. It should not be used as training data for models that will later be tested on it.

**Can it contain training-data overlap?** Yes. MedMCQA has been public since 2022, so models may have seen these questions.

## Distribution

**Where is it available?** At https://github.com/VishadShahCodes/PD-HalluBench, free of charge and without registration.

**Under which license?** Apache License 2.0, the same license as MedMCQA. The questions remain the work of their original authors and compilers. MedMCQA explanations sometimes cite or quote textbooks, and they are passed on here as they appear in MedMCQA.

## Maintenance

**Who maintains it?** Vishad Shah (vishadshah09@gmail.com). Errors can be reported by email or as a GitHub issue.

**Will it be updated?** Confirmed errors will be corrected in a new version, with the change listed in the repository. Earlier versions stay available in the git history, so published numbers can still be reproduced. There is no fixed schedule for extensions.

**How long will it be available?** It will stay in the public GitHub repository. A copy with a DOI in a long-term archive (Zenodo) is planned.

**Can others extend it?** Yes, under the Apache License 2.0. The build scripts can be changed to other topics by editing the keyword list.
