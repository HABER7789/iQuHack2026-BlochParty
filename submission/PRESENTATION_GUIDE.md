# 🎤 Presentation & Live Demo Guide

## 1. 🚨 Live Demo Instructions (CRITICAL)

**When:** At the start of your presentation (or via DM just before), the judges will give you a **Holdout Bundle**.

**What to do:**
1.  **Download** their holdout bundle (e.g., `holdout.zip`).
2.  **Unzip** it. It will likely contain:
    *   A JSON file (Tasks List).
    *   A Folder of QASM circuits.
3.  **Run Your Code**.
    *   Open your terminal.
    *   Run the command below (replacing `<PATH_KEYS>` with what they not gave you).

### The Command to Run
```bash
python predict.py --tasks <PATH_TO_THEIR_TASKS.json> --circuits <PATH_TO_THEIR_QASM_FOLDER> --id-map <PATH_TO_THEIR_ID_MAP.json> --out predictions.json
```

**Scenario: What if they don't give an ID Map?**
*   **Don't Panic.**
*   Our code is smart. If the `tasks.json` has filenames inside it (which is common), `predict.py` will find them automatically.
*   You can omit `--id-map` if they don't give one, or just pass a dummy path. The script handles it.
*   **Prompt**: "Do you have an ID Map JSON, or are filenames in the tasks file?"

4.  **Submit Results**:
    *   Upload the generated `predictions.json` to the link they provide.

---

## 2. 🗣️ The "Story" (Script Points)

**Slide 1: The Problem**
*   "We trained an AI to predict Quantum Compression (Threshold) and Runtime without running the circuit."
*   "Why? To save expensive quantum computer time."

**Slide 2: The Data Strategy**
*   "We treated the AI like a student taking an exam."
*   "We split our data: **75% Study Guide** (Training) vs **25% Practice Exam** (Validation)."
*   "We strictly removed 'broken' data to ensure high quality."

**Slide 3: The Secret Sauce (Features)**
*   "Standard features (Gate Counts) weren't enough."
*   "We added **Interaction Distance**: Measuring how far qubits have to 'talk' to each other."
*   "We added **Cutwidth**: Measuring congestion."
*   "This improved our accuracy by ~5 seconds."

**Slide 4: The Smart Model**
*   "We chained our models."
*   "First, we predict the **Threshold**."
*   "Then, we feed that prediction into the **Runtime Model**."
*   "Result: The Runtime model knows that 'Lower Threshold = Faster Run'."

**Slide 5: Results**
*   "Threshold Accuracy: **66.67%** (Exact Match)."
*   "Runtime Accuracy: **84%** (Within 1 minute)."
*   "We are confident our model generalizes well."

---

## 4. 🧠 Technical Deep Dive (Cheat Sheet)

**Q: What Models did you use?**
*   **Threshold**: Random Forest Classifier.
*   **Runtime**: Random Forest Regressor.
    *   *Why?* We tested XGBoost and Gradient Boosting, but Random Forest was the most robust against overfitting on this small dataset (~144 samples).

**Q: Which feature had the biggest impact?**
1.  **For Runtime**: The **Predicted Threshold** was the #1 predictor.
    *   *Insight*: A circuit compressed to Threshold 1 runs 50x faster than Threshold 256. If you know the threshold, you know the time.
2.  **For Threshold**: **Interaction Distance** (`avg_2q_dist`).
    *   *Insight*: Circuits where qubits only talk to neighbors are easy to compress. Circuits with long-range interactions are hard (require more SWAP gates).

**Q: How did you validate?**
*   **Strategy**: "Strict Holdout".
*   We trained on 75% of the data and locked away 25%.
*   We only report scores on that locked 25% (66% Accuracy / 62s Error).

