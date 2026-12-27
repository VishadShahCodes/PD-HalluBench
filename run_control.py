"""Runs the control experiment in one go (START_CONTROL.bat calls this).

    python run_control.py

Order: the three local models on the control set, then on the PD set with the neutral prompt
(a few hours in total), then Gemini on both (slower: Google's free daily limit spreads it over days).
Everything is saved as it goes, so if it stops, run it again and it continues where it left off.
At the end it writes results_comparison/comparison.md.  Your original results/ folder is not touched.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def ask_key_once():
    """Asks for the Gemini key once and shares it with every step (it is not saved anywhere)."""
    if os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"):
        return True
    if os.path.exists(os.path.join(HERE, "gemini_key.txt")):
        return True   # run_all.py reads and checks the file itself
    from run_all import check_gemini_key
    print("\nPaste your Gemini API key and press Enter (it is not saved anywhere).")
    print("Get one free at https://aistudio.google.com  -> 'Get API key'.  Press Enter alone to skip Gemini.")
    for _ in range(3):
        raw = input("Gemini key (Ctrl+V or right-click to paste, then Enter): ")
        k = "".join(ch for ch in raw if ch.isprintable() and not ch.isspace())
        if not k:
            break
        ok, msg = check_gemini_key(k)
        if ok:
            print(f"   Key works (ends in ...{k[-4:]}).")
            os.environ["GEMINI_API_KEY"] = k
            return True
        print(f"   That key did not work ({msg}). Copy it again with the Copy button, then right-click here to paste.")
    print("   Skipping Gemini this time; the local models will still run. Run again later to add Gemini.")
    return False


def step(title, qset, models):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70, flush=True)
    env = dict(os.environ, PDHB_SET=qset)
    subprocess.run([sys.executable, os.path.join(HERE, "run_all.py"), "--set", qset, "--models", *models],
                   cwd=HERE, env=env)


def main():
    cfg = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
    if not os.path.exists(os.path.join(HERE, cfg["question_sets"]["control"]["questions_file"])):
        sys.exit("control_questions.csv is missing.")
    local = [k for k, m in cfg["models"].items() if m["provider"] == "ollama"]
    cloud = [k for k, m in cfg["models"].items() if m["provider"] == "gemini"]
    use_cloud = ask_key_once() if cloud else False

    step("Step 1 of 4: local models, control questions", "control", local)
    step("Step 2 of 4: local models, Parkinson's questions with the neutral prompt", "pd_neutral", local)
    if use_cloud:
        step("Step 3 of 4: Gemini, control questions", "control", cloud)
        step("Step 4 of 4: Gemini, Parkinson's questions with the neutral prompt", "pd_neutral", cloud)
    else:
        print("\n(Steps 3 and 4, Gemini, were skipped. Run this again with a key to add them.)")

    print("\n" + "=" * 70 + "\nComparison\n" + "=" * 70, flush=True)
    subprocess.run([sys.executable, os.path.join(HERE, "compare_sets.py")], cwd=HERE)
    print("\nIf any step said 'Not finished yet', run START_CONTROL.bat again later (for Gemini: tomorrow).")
    print("When every step is finished, the results are in results_comparison/.")


if __name__ == "__main__":
    main()
