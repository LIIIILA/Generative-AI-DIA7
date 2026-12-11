import csv
import math

TABLE = "td3/configuration-table.csv"
ERROR_COST = 20.0
ABSTENTION_COST = 10.0
N = 20
Z = 1.96


def read_table(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {row["configuration"]: row for row in csv.DictReader(f)}


def wilson(wrong, n=N, z=Z):
    p = wrong / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half_width = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half_width), min(1.0, centre + half_width)


table = read_table(TABLE)
a = table["gpt-oss-20b alone"]
b = table["gpt-oss-120b alone"]

calls_a = float(a["api_equivalent_per_question_usd_ex_tax"])
calls_b = float(b["api_equivalent_per_question_usd_ex_tax"])
wrong_a = int(a["incorrect"])
wrong_b = int(b["incorrect"])

extra_calls = calls_b - calls_a
avoided = (wrong_a - wrong_b) / N
tipping_error_cost = extra_calls / avoided

print("Tipping point")
print("extra cost of the calls of 120b per question:", "%.8f" % extra_calls)
print("wrong answers avoided per question:", avoided)
print("tipping cost of an error (USD):", "%.7f" % tipping_error_cost)

print()
print("95 % Wilson intervals")
for name in ["gpt-oss-120b alone", "gpt-oss-20b alone"]:
    wrong = int(table[name]["incorrect"])
    low, high = wilson(wrong)
    print(name, "%d of 20" % wrong, "-> %.1f %% to %.1f %%" % (100 * low, 100 * high))

print()
print("Decision at the upper bound")
for name in ["gpt-oss-120b alone", "gpt-oss-20b alone"]:
    wrong = int(table[name]["incorrect"])
    high = wilson(wrong)[1]
    calls = float(table[name]["api_equivalent_per_question_usd_ex_tax"])
    total = calls + high * ERROR_COST
    print(name, "upper rate %.4f" % high, "-> total per question %.4f USD" % total)
print("everything by hand (every question abstains): %.2f USD" % ABSTENTION_COST)
