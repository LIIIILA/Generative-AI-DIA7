import csv
import importlib.util
import sys
from types import SimpleNamespace

TD1_TRACES = "esilv-student-2026-10-14/kit-td1/TD1_traces/traces-td1.csv"
DAY_TRACES = "td3/traces-day-model.csv"
SKELETON = "esilv-student-2026-10-14/kit-td1/skeleton-multi-llm-en.py"
MERGED = "td3/traces-td1-with-day-model.csv"
TABLE = "td3/configuration-table.csv"
OUTCOMES = "td3/outcomes.csv"
VOTES = "td3/vote-decisions.csv"
DECISION = "td3/decision-costs.csv"

ERROR_COST = 20.0
ABSTENTION_COST = 10.0

M120 = "openai/gpt-oss-120b"
M20 = "openai/gpt-oss-20b"
QWEN = "qwen/qwen3.8-27b"
NORTH = "cohere/north-mini-code:free"
DOTS = "dots-studio/dots-3-note-preview:free"
DAY = "inclusionai/ling-3.0-flash-sante:free"

CASES = ["C%02d" % i for i in range(1, 21)]
CHEAP_FAMILIES = ["C01", "C04", "C05", "C06", "C07", "C20", "C03", "C12", "C13", "C14"]


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


spec = importlib.util.spec_from_file_location("skeleton", SKELETON)
skeleton = importlib.util.module_from_spec(spec)
sys.modules["skeleton"] = skeleton
spec.loader.exec_module(skeleton)


def vote_k_sur_n(proposals, k):
    return skeleton.Orchestrateur.vote_k_sur_n(None, proposals, k)


traces = read_csv(TD1_TRACES) + read_csv(DAY_TRACES)
write_csv(MERGED, traces)

last_call = {}
for t in traces:
    last_call[(t["model_requested"], t["case_id"])] = t

references = {}
for t in traces:
    if t["reference"] != "":
        references[t["case_id"]] = int(t["reference"])


def value_of(model, case):
    t = last_call[(model, case)]
    if t["http_status"] != "200" or t["value"] == "":
        return None
    return int(t["value"])


def proposal(model, case):
    t = last_call[(model, case)]
    value = value_of(model, case)
    verdict = "executed" if value is not None else "error"
    return SimpleNamespace(provider=t["provider"], model_requested=model, value=value, verdict=verdict)


def quorum(models, case, k):
    result = vote_k_sur_n([proposal(m, case) for m in models], k)
    return result["value"] if result["consensus"] else None


def routing(case):
    if case in CHEAP_FAMILIES:
        return value_of(M20, case)
    return quorum([M120, M20, QWEN], case, 2)


configurations = [
    ("gpt-oss-20b alone", lambda case: value_of(M20, case)),
    ("gpt-oss-120b alone", lambda case: value_of(M120, case)),
    ("day model alone", lambda case: value_of(DAY, case)),
    ("2-of-3 quorum of TD 2", lambda case: quorum([M120, NORTH, QWEN], case, 2)),
    ("2-of-3 quorum of the day", lambda case: quorum([M120, M20, DAY], case, 2)),
    ("routing rule of TD 2 (dashboard column)", routing),
]

outcomes = []
for name, answer in configurations:
    correct, incorrect, no_answer = [], [], []
    for case in CASES:
        value = answer(case)
        if value is None:
            no_answer.append(case)
        elif value == references[case]:
            correct.append(case)
        else:
            incorrect.append(case)
    outcomes.append({
        "configuration": name,
        "correct": len(correct),
        "incorrect": len(incorrect),
        "abstentions": len(no_answer),
        "incorrect_cases": " ".join(incorrect),
        "abstention_cases": " ".join(no_answer),
    })
write_csv(OUTCOMES, outcomes)

votes = []
for case in CASES:
    votes.append({
        "case_id": case,
        "reference": references[case],
        "quorum_td2_value": quorum([M120, NORTH, QWEN], case, 2),
        "quorum_day_value": quorum([M120, M20, DAY], case, 2),
    })
for v in votes:
    for key in ["quorum_td2_value", "quorum_day_value"]:
        if v[key] is None:
            v[key] = "abstain"
write_csv(VOTES, votes)

table = {row["configuration"]: row for row in read_csv(TABLE)}
decision = []
for o in outcomes:
    calls = table[o["configuration"]]["api_equivalent_per_question_usd_ex_tax"]
    errors_part = o["incorrect"] / 20 * ERROR_COST
    abstentions_part = o["abstentions"] / 20 * ABSTENTION_COST
    if calls == "N/A":
        total = "N/A"
    else:
        total = "%.8f" % (float(calls) + errors_part + abstentions_part)
    decision.append({
        "configuration": o["configuration"],
        "calls_per_question_usd": calls,
        "incorrect": "%d of 20" % o["incorrect"],
        "abstentions": "%d of 20" % o["abstentions"],
        "errors_part_usd": "%.2f" % errors_part,
        "abstentions_part_usd": "%.2f" % abstentions_part,
        "total_per_question_usd": total,
    })
write_csv(DECISION, decision)

for d in decision:
    print(d)
