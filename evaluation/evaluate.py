import json
import time
import sys
from pathlib import Path


# Allow importing from src/
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_DIR))

from agents.orchestrator import run_research


# ============================================================
# LOAD QUESTIONS
# ============================================================

QUESTIONS_FILE = PROJECT_ROOT / "evaluation" / "questions.json"

with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
    questions = json.load(file)


# ============================================================
# RUN EVALUATION
# ============================================================

total = len(questions)
successful = 0
total_time = 0


print("\n==============================")
print(" ResearchMate Evaluation")
print("==============================\n")


for index, item in enumerate(questions, start=1):

    question = item["question"]

    print(f"Question {index}/{total}")
    print(f"Q: {question}")

    start_time = time.time()

    try:

        result = run_research(question)

        answer = result["answer"]
        sources = result["sources"]

        elapsed = time.time() - start_time

        total_time += elapsed

        if answer and sources:
            successful += 1
            status = "PASS"
        else:
            status = "FAIL"

        print(f"Status: {status}")
        print(f"Time: {elapsed:.2f} seconds")
        print(
            "Sources:",
            ", ".join(
                source["paper"]
                for source in sources
            )
        )

        print(f"Answer: {answer[:300]}...")
        print("-" * 60)

    except Exception as error:

        print("Status: ERROR")
        print(f"Error: {error}")
        print("-" * 60)


# ============================================================
# SUMMARY
# ============================================================

accuracy = (
    successful / total * 100
    if total > 0
    else 0
)

average_time = (
    total_time / total
    if total > 0
    else 0
)


print("\n==============================")
print(" Evaluation Summary")
print("==============================")

print(f"Total Questions : {total}")
print(f"Passed          : {successful}")
print(f"Failed          : {total - successful}")
print(f"Success Rate    : {accuracy:.2f}%")
print(f"Average Time    : {average_time:.2f} seconds")

print("==============================\n")