# TD 3 - Pair B: outcomes and decision

Command, from the repository root:

```powershell
python td3/outcomes.py
```

It adds the 20 lines of the day model to our TD 1 traces (`td3/traces-td1-with-day-model.csv`), runs our `vote_k_sur_n` from `esilv-student-2026-10-14/kit-td1/skeleton-multi-llm-en.py` on each quorum, and writes `td3/outcomes.csv`, `td3/vote-decisions.csv` and `td3/decision-costs.csv`. It needs `td3/configuration-table.csv` from pair A (`python td3/config_table.py`).

## 1. Outcomes of each configuration

For one model alone, a right answer is a value equal to the reference, a wrong answer is another value, and a question has no answer when the model returned no value. For a quorum, the vote does not read the reference: a member with no value stays in n and does not vote, and the question has no answer when no value reaches k = 2 votes.

| Configuration | Right | Wrong | No answer | Wrong cases | No answer cases |
|---|---|---|---|---|---|
| gpt-oss-20b alone | 18 of 20 | 2 of 20 | 0 of 20 | C02, C11 | |
| gpt-oss-120b alone | 20 of 20 | 0 of 20 | 0 of 20 | | |
| day model alone (replay) | 18 of 20 | 2 of 20 | 0 of 20 | C18, C19 | |
| 2-of-3 quorum of TD 2 (120b, north, qwen) | 18 of 20 | 1 of 20 | 1 of 20 | C09 | C17 |
| 2-of-3 quorum of the day (120b, 20b, day model) | 20 of 20 | 0 of 20 | 0 of 20 | | |
| Routing rule of TD 2, dashboard column | 20 of 20 | 0 of 20 | 0 of 20 | | |

Source: `td3/outcomes.csv`. These counts are the same as the correct, incorrect and abstentions columns of `td3/configuration-table.csv`.

In the TD 2 quorum, C09 is a wrong consensus: north and qwen both return 0, the reference is 487980. C17 has three different values (258180, 371990, 248490), so the vote abstains. On C20 qwen was refused (HTTP 429) and does not vote, but 120b and north agree on the right value. In the quorum of the day, 120b and 20b agree on C09, and the day model is outvoted on C18 and C19.

## 2. Use case

Internal dashboard: the revenue figures are read by our own sales team. They are not shown to a customer and no money is paid from them.

- Cost of an error: 20 USD. An analyst spends about 30 minutes finding and fixing a wrong figure, at about 40 USD per hour.
- Cost of an abstention: 10 USD. An analyst writes and runs the SQL query by hand, about 15 minutes.

Origin: these two costs are our own estimate. No business gave us these figures, so they are assumptions of the sub-group.

## 3. Total cost per question

total cost per question = cost of the calls per question + (wrong answers / 20) x 20 USD + (questions with no answer / 20) x 10 USD

| Configuration | Calls per question (USD) | Wrong | No answer | Errors part (USD) | Abstentions part (USD) | Total per question (USD) |
|---|---|---|---|---|---|---|
| gpt-oss-20b alone | 0.00019986 | 2 of 20 | 0 of 20 | 2.00 | 0.00 | 2.00019986 |
| gpt-oss-120b alone | 0.00041069 | 0 of 20 | 0 of 20 | 0.00 | 0.00 | 0.00041069 |
| day model alone | N/A | 2 of 20 | 0 of 20 | 2.00 | 0.00 | N/A |
| 2-of-3 quorum of TD 2 | N/A | 1 of 20 | 1 of 20 | 1.00 | 0.50 | N/A |
| 2-of-3 quorum of the day | N/A | 0 of 20 | 0 of 20 | 0.00 | 0.00 | N/A |
| Routing rule of TD 2, dashboard column | 0.00107477 | 0 of 20 | 0 of 20 | 0.00 | 0.00 | 0.00107477 |

Source: `td3/decision-costs.csv`. The calls per question come from the `api_equivalent_per_question_usd_ex_tax` column of `td3/configuration-table.csv` (prices of the day, 2026-12-02). Three lines are N/A because they call a model with no dated paid price (north, the day model). For them we only give the part of the errors and of the abstentions.

## 4. Recommendation

We recommend gpt-oss-120b alone. It has the lowest total cost per question that we can compute, 0.00041069 USD, with 0 of 20 wrong answers and 0 of 20 questions with no answer in this batch.

The routing rule and the quorum of the day also have 0 of 20 wrong answers, but the routing rule costs 0.00107477 USD per question, about 2.6 times more, for the same result on these 20 questions. The cost of the quorum of the day is N/A, and its day model has no endpoint that serves it today (`td3/day-prices.csv`), so we cannot deploy it.

This is a low-stakes use, and gpt-oss-120b is right on all the questions of every family in our traces (20 of 20), so one model with no check on each answer is acceptable here. The check we name: once a week, we run the 20 reference queries of `reference-td1.csv` through the assistant and compare its values with the reference values (deterministic SQL). If a value differs, the dashboard goes back to our routing rule until we find the cause.

## 5. Frequencies

All the frequencies above are written "x of 20". They are observations of this batch of twenty questions, run once on 2026-10-21 (and 2026-09-25 for the replayed day model). They are not a general error rate of the models.
