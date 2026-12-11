import csv
from collections import Counter

TD1_TRACES = "esilv-student-2026-10-14/kit-td1/TD1_traces/traces-td1.csv"
DAY_TRACES = "td3/traces-day-model.csv"
PRICES = "td3/day-prices.csv"
OUTPUT = "td3/configuration-table.csv"

M120 = "openai/gpt-oss-120b"
M20 = "openai/gpt-oss-20b"
QWEN = "qwen/qwen3.8-27b"
NORTH = "cohere/north-mini-code:free"
DAY = "inclusionai/ling-3.0-flash-sante:free"

CASES = ["C%02d" % i for i in range(1, 21)]
CHEAP_FAMILIES = ["C01", "C04", "C05", "C06", "C07", "C20", "C03", "C12", "C13", "C14"]


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


calls = read_csv(TD1_TRACES) + read_csv(DAY_TRACES)
prices = {}
for p in read_csv(PRICES):
    if p["input_usd_per_million"] != "N/A":
        prices[p["model_id"]] = p

last_call = {}
for c in calls:
    last_call[(c["model_requested"], c["case_id"])] = c


def answer(model, case):
    c = last_call[(model, case)]
    if c["http_status"] != "200" or c["verdict"] == "sql_invalid":
        return None
    return c["value"]


def vote(models, case, k):
    values = [answer(m, case) for m in models]
    counts = Counter(v for v in values if v is not None)
    for value, n in counts.items():
        if n >= k:
            return value
    return None


def reference(case):
    return last_call[(M120, case)]["reference"]


def cost(c):
    p = prices[c["model_requested"]]
    tokens_in = int(c["tokens_prompt"])
    tokens_out = int(c["tokens_completion"])
    return (tokens_in * float(p["input_usd_per_million"]) + tokens_out * float(p["output_usd_per_million"])) / 1000000


def build_line(name, panel, threshold, plan, trace_file, limitations):
    used = []
    correct = incorrect = abstentions = 0
    for case in CASES:
        models, k = plan(case)
        used += [c for c in calls if c["case_id"] == case and c["model_requested"] in models]
        if k == 1:
            result = answer(models[0], case)
        else:
            result = vote(models, case, k)
        if result is None:
            abstentions += 1
        elif result == reference(case):
            correct += 1
        else:
            incorrect += 1

    answered = [c for c in used if c["http_status"] == "200" and c["tokens_prompt"] != ""]
    costed = [c for c in answered if c["model_requested"] in prices]
    failures = [c for c in used if c["http_status"] != "200"]
    subtotal = sum(cost(c) for c in costed)
    complete = len(costed) == len(answered)

    natures = sorted(set(c["nature"] for c in used))
    spend_known = all(c["cost_native"] != "" for c in used if c["http_status"] == "200")
    models_used = sorted(set(c["model_requested"] for c in used))

    return {
        "configuration": name,
        "panel": panel,
        "threshold": threshold,
        "nature": " + ".join(natures),
        "attempts": len(used),
        "access_failures": len(failures),
        "known_usage_attempts": len(answered),
        "costed_attempts": len(costed),
        "coverage": "%d/%d" % (len(costed), len(answered)),
        "input_tokens": sum(int(c["tokens_prompt"]) for c in answered),
        "output_tokens": sum(int(c["tokens_completion"]) for c in answered),
        "api_equivalent_usd_ex_tax": "%.6f" % subtotal if complete else "N/A",
        "known_subtotal_usd_ex_tax": "" if complete else "%.6f" % subtotal,
        "api_equivalent_per_question_usd_ex_tax": "%.8f" % (subtotal / 20) if complete else "N/A",
        "actual_spend_usd_ex_tax": "0" if spend_known else "N/A",
        "actual_spend_evidence": spend_evidence(spend_known, used),
        "correct": correct,
        "incorrect": incorrect,
        "abstentions": abstentions,
        "price_date": "; ".join(m + " " + prices[m]["price_date"] if m in prices else m + " N/A" for m in models_used),
        "price_source": "td3/day-prices.csv (Groq: https://console.groq.com/docs/models)",
        "trace_file": trace_file,
        "limitations": limitations,
    }


def spend_evidence(spend_known, used):
    if spend_known:
        return "cost_native = 0 on every answered line"
    return "cost_native empty on Groq lines and no dated proof of the Groq Free plan in the repository"


def routing(case):
    if case in CHEAP_FAMILIES:
        return [M20], 1
    return [M120, M20, QWEN], 2


lines = [
    build_line("gpt-oss-20b alone", M20, "1 of 1", lambda case: ([M20], 1),
               "kit-td1/TD1_traces/traces-td1.csv",
               "one run per question on 2026-10-21"),
    build_line("gpt-oss-120b alone", M120, "1 of 1", lambda case: ([M120], 1),
               "kit-td1/TD1_traces/traces-td1.csv",
               "one run per question on 2026-10-21"),
    build_line("day model alone", DAY, "1 of 1", lambda case: ([DAY], 1),
               "td3/traces-day-model.csv",
               "replay lines from 2026-09-25, no paid route for this model"),
    build_line("2-of-3 quorum of TD 2", M120 + " | " + NORTH + " | " + QWEN, "2 of 3",
               lambda case: ([M120, NORTH, QWEN], 2),
               "kit-td1/TD1_traces/traces-td1.csv",
               "north has no dated paid price; qwen C20 refused twice (HTTP 429) and does not vote"),
    build_line("2-of-3 quorum of the day", M120 + " | " + M20 + " | " + DAY, "2 of 3",
               lambda case: ([M120, M20, DAY], 2),
               "kit-td1/TD1_traces/traces-td1.csv + td3/traces-day-model.csv",
               "day model lines are replay, no paid route for the day model"),
    build_line("routing rule of TD 2 (dashboard column)", "F1, F3: " + M20 + "; F2, F2b, F2+: 2 of 3 " + M120 + " | " + M20 + " | " + QWEN,
               "1 of 1 or 2 of 3", routing,
               "kit-td1/TD1_traces/traces-td1.csv",
               "rule written on the same 20 questions it is scored on"),
]

with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(lines[0].keys()))
    writer.writeheader()
    writer.writerows(lines)

for line in lines:
    print(line["configuration"], "|", line["attempts"], line["access_failures"], line["coverage"],
          line["input_tokens"], line["output_tokens"], line["api_equivalent_usd_ex_tax"],
          line["known_subtotal_usd_ex_tax"], line["actual_spend_usd_ex_tax"],
          line["correct"], line["incorrect"], line["abstentions"])
