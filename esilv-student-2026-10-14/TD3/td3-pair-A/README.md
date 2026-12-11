# TD 3 - Pair A: configuration table

## Files

| File | Content |
|---|---|
| `day-prices.csv` | Prices of the day, copied as received (SHA-256 4b0ee6a9…521e) |
| `traces-day-model.csv` | 20 replay lines of the day model, copied as received (SHA-256 52e5a5e3…5c6b) |
| `traces-day-model.jsonl` | Same 20 lines, one JSON line per call (SHA-256 f37a43b8…10e7) |
| `modified-case-en.md` | Modified case of the day, copied as received (SHA-256 5333163b…f592) |
| `config_table.py` | Script that builds the table |
| `configuration-table.csv` | The configuration table, one line per configuration |

The four day files were downloaded on 2026-12-11 from `https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/td3-day/`. Their SHA-256 hashes match the online files.

## Command

From the repository root:

```powershell
python td3/config_table.py
```

It reads `esilv-student-2026-10-14/kit-td1/TD1_traces/traces-td1.csv`, `td3/traces-day-model.csv` and `td3/day-prices.csv`, then writes `td3/configuration-table.csv`.

## The table

| Configuration | Nature | Attempts | Access failures | Coverage | Input / output tokens | API equivalent (USD ex. tax) | Known subtotal | Per question | Actual spend | Correct / incorrect / abstentions |
|---|---|---:|---:|---|---|---:|---:|---:|---|---|
| gpt-oss-20b alone | real | 20 | 0 | 20/20 | 12,814 / 5,052 | 0.003997 | | 0.00019986 | N/A | 18 / 2 / 0 |
| gpt-oss-120b alone | real | 20 | 0 | 20/20 | 12,814 / 5,613 | 0.008214 | | 0.00041069 | N/A | 20 / 0 / 0 |
| day model alone | replay | 20 | 0 | 0/20 | 12,958 / 2,527 | N/A | 0.000000 | N/A | 0 | 18 / 2 / 0 |
| 2-of-3 quorum of TD 2 (120b, north, qwen) | real | 62 | 3 | 39/59 | 35,976 / 10,843 | N/A | 0.028452 | N/A | N/A | 18 / 1 / 1 |
| 2-of-3 quorum of the day (120b, 20b, day model) | real + replay | 60 | 0 | 40/60 | 38,586 / 13,192 | N/A | 0.012211 | N/A | N/A | 20 / 0 / 0 |
| Routing rule of TD 2, dashboard column | real | 40 | 0 | 40/40 | 25,552 / 11,242 | 0.021495 | | 0.00107477 | N/A | 20 / 0 / 0 |

Prices (USD per million tokens, ex. tax, dated 2026-12-02, source https://console.groq.com/docs/models through `day-prices.csv`): gpt-oss-120b 0.33 / 0.71, gpt-oss-20b 0.17 / 0.36, qwen3.8-27b 0.80 / 4.00. cohere/north-mini-code:free and the day model inclusionai/ling-3.0-flash-sante:free have no dated paid route for the exact same model, so their calls are not costed.

## How we read the traces

- Attempts count every call: retries, every quorum member, and every model the rule calls.
- Access failures are the three HTTP 429 calls of qwen (C14 first try, C20 twice). They have no token counter, so they are not in known_usage_attempts.
- Output tokens are `tokens_completion` only. On Groq, reasoning tokens are already inside it, so we do not add `tokens_reasoning`.
- A configuration with at least one call that cannot be costed gets N/A as its total. We give the known subtotal next to it. The subtotal is not the cost of the configuration.
- Votes use the last attempt of each member. A member that was refused stays in n and does not vote. A value needs 2 votes out of 3.
- In the TD 2 quorum, C09 is a wrong consensus (north and qwen both return 0, reference 487980) and C17 has three different values, so the quorum abstains.
- Actual spend: Groq lines have an empty `cost_native` and we have no dated proof of the Groq Free plan in the repository, so we write N/A and not 0. OpenRouter lines have `cost_native = 0`. The day model lines are replay from 2026-09-25: their counters are kept, but they are not a consumption of today.
- The routing rule line uses the dashboard column of our TD 2 rule: gpt-oss-20b alone on F1 and F3 (C01, C03, C04, C05, C06, C07, C12, C13, C14, C20), and a 2-of-3 vote of 120b, 20b and qwen on the age families (C02, C08 to C11, C15 to C19).

## Hand computation of one call

Formula: (input tokens × input price + output tokens × output price) / 1,000,000.

Day model, question C01 (line C01 of `td3/traces-day-model.csv`): model inclusionai/ling-3.0-flash-sante:free, 648 input tokens, 94 output tokens. `day-prices.csv` gives N/A for the input and output prices (no endpoint serves this model, checked 2026-12-02). So the API equivalent of this call is N/A, not 0.

To show the formula with a real price, gpt-oss-120b, question C01 (line `groq:openai/gpt-oss-120b:C01` of `traces-td1.csv`): 638 input tokens, 101 output tokens (the 19 reasoning tokens are already inside the 101). Prices of the day: 0.33 input, 0.71 output.

(638 × 0.33 + 101 × 0.71) / 1,000,000 = (210.54 + 71.71) / 1,000,000 = 0.00028225 USD ex. tax.

## Checks done

- Each line: correct + incorrect + abstentions = 20.
- Per question cost = total / 20, only when the total is complete.
- The four day files have the same SHA-256 as the online files.
