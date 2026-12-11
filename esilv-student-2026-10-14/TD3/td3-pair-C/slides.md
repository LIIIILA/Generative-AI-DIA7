---
marp: true
---

# 1. The models compared

| Model | C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 | C09 | C10 | C11 | C12 | C13 | C14 | C15 | C16 | C17 | C18 | C19 | C20 | Right |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gpt-oss-120b | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 20 of 20 |
| gpt-oss-20b | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 18 of 20 |
| qwen3.8-27b | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ | ✓ | ✗ | 429 | 14 of 20 |
| north-mini-code:free | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ | 14 of 20 |
| dots-3-note-preview:free | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✓ | ✓ | ✓ | ✗ | ✓ | SQL | ✗ | ✓ | ✓ | 13 of 20 |
| day model, ling-3.0-flash-sante:free (replay) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ | ✓ | 18 of 20 |

✗ wrong value, SQL invalid SQL, 429 refused by the provider (not a model error).

Causes of the failures: all the wrong values are on the age questions (C02, C08 to C11, C15 to C19). Read in the returned SQL: wrong birth-date window, year difference never computed, contradictory bounds, only one branch of the completed-age rule. The day model fails C18 (only keeps orders placed on the birthday) and C19 (only keeps customers born exactly on 2001-09-25).

Dated prices of the paid routes (USD per million tokens, input / output, Groq Developer, 2026-12-02, https://console.groq.com/docs/models): gpt-oss-120b 0.33 / 0.71, gpt-oss-20b 0.17 / 0.36, qwen3.8-27b 0.80 / 4.00. north, dots and the day model: no paid route for the exact same model, N/A.

---

# 2. The quorum and the wrong consensus

| 2-of-3 vote | Right | Wrong | No answer |
|---|---|---|---|
| Without the day model: 120b, north, qwen (TD 2) | 18 of 20 | 1 of 20 (C09) | 1 of 20 (C17) |
| With the day model: 120b, 20b, day model | 20 of 20 | 0 of 20 | 0 of 20 |

Decisions that differ between the two votes (all 20 in `td3/vote-decisions.csv`):

| Question | Reference | Vote without the day model | Vote with the day model |
|---|---|---|---|
| C09 | 487980 | 0 (north and qwen agree, wrong) | 487980 |
| C17 | 258180 | abstain (258180, 371990, 248490) | 258180 |

Wrong consensus, C09 (real TD 1 traces): north and qwen both return 0. Two votes reach k = 2, so the quorum keeps a wrong value. The abstention on C17 is not a detected error: the vote just finds no majority.

What would have detected it: an independent deterministic check, the reference query run on the database (487980), or a recomputation of the age filter. The vote alone cannot see that two models are wrong together.

---

# 3. The recommended configuration

Use case: internal dashboard. Cost of an error 20 USD, cost of an abstention 10 USD (our own estimate, no business figure).

Configuration: gpt-oss-120b alone, 0 of 20 wrong, 0 of 20 no answer.
Check: once a week, the 20 reference queries are run and compared with the reference values.

| Cost per question | API equivalent (USD ex. tax) | Actual spend |
|---|---|---|
| gpt-oss-120b alone | 0.00041069 | N/A (no dated proof of the Groq Free plan) |
| Routing rule of TD 2 | 0.00107477 | N/A |

Total cost per question with errors and abstentions: gpt-oss-120b alone 0.00041069 USD, gpt-oss-20b alone 2.00019986 USD, routing rule 0.00107477 USD.

Tipping point (gpt-oss-20b alone against gpt-oss-120b alone, cost of an error): 0.0021 USD per error. Our dashboard is at 20 USD per error, far above, so gpt-oss-120b alone.

95 % interval of 0 of 20 wrong answers: 0 % to 16.1 %. At 16.1 %, gpt-oss-120b alone costs 3.22 USD per question, still less than gpt-oss-20b at its upper bound (6.02 USD) or everything by hand (10 USD).

What our work does not cover: 20 questions only, not drawn from real traffic; reference values that exist only on this test bench; the day model lines are replayed; no general error rate, no permanent ranking, no error bound guaranteed by a quorum.
