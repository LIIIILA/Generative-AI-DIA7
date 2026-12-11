# TD 3 - Pair C: analysis

Command, from the repository root (it reads `td3/configuration-table.csv` from pair A):

```powershell
python td3/analysis.py
```

## 1. The tipping point

The two configurations: A is gpt-oss-20b alone, B is gpt-oss-120b alone. The number that moves is the cost of an error, E. The other numbers stay fixed (prices of the day, our twenty questions).

We did not compare gpt-oss-120b alone with the routing rule: both have 0 of 20 wrong answers and 0 of 20 questions with no answer, so the cost of an error cannot change the choice between them. Only the price of the calls separates them, and the rule is always more expensive (0.00107477 against 0.00041069 USD per question).

Figures from `td3/configuration-table.csv`:

- Calls per question: A 0.00019986 USD, B 0.00041069 USD. B costs 0.00041069 - 0.00019986 = 0.00021083 USD more per question.
- Wrong answers: A 2 of 20, B 0 of 20. B avoids 2 wrong answers out of 20.
- Questions with no answer: 0 of 20 for both, so the cost of an abstention does not enter.

Equal total costs:

0.00019986 + 2 / 20 x E = 0.00041069

2 / 20 x E = 0.00021083, so E = 0.0021083 USD.

Under 0.0021 USD per error, gpt-oss-20b alone is cheaper. Above, gpt-oss-120b alone is cheaper. Our use case is an internal dashboard at 20 USD per error: this is about 9,500 times the tipping point, so we keep gpt-oss-120b alone.

## 2. The uncertainty

Our decision uses the frequency of wrong answers of gpt-oss-120b alone: 0 of 20. The 95 % Wilson interval (n = 20, z = 1.96) is 0 % to 16.1 %. So the true rate on similar questions could be up to about 16 %, close to the quick rule 3 / 20 = 15 %.

For comparison, gpt-oss-20b alone has 2 of 20 wrong answers, interval 2.8 % to 30.1 %. The two intervals overlap, so these twenty questions do not prove that gpt-oss-120b is better than gpt-oss-20b in general.

## 3. The decision at the upper bound

With the upper bound of gpt-oss-120b, 16.1 %:

total cost per question = 0.00041069 + 0.1611 x 20 = 3.22 USD

The recommendation holds:

- gpt-oss-20b alone at its own upper bound (30.1 %) costs 0.00019986 + 0.3010 x 20 = 6.02 USD per question, more than 3.22 USD.
- Doing every question by hand (every question is an abstention) costs 10 USD per question, more than 3.22 USD.
- The price of the calls is very small next to the cost of the errors (0.00041 USD against 3.22 USD), so the choice depends on the error rate and not on the price of the model.

## 4. The limits

- The twenty questions are not independent: most of them reuse the same filters (period, product list, age of the customer). They are not drawn from real traffic of a dashboard.
- The reference values exist only on this test bench (`boutique.sqlite`, seed 20260925). For a new question in production there is no reference value, so our weekly check only covers these twenty questions.
- The lines of the day model are replayed from a run on 2026-09-25, not called today. Its model has no endpoint today and no price.
- Each question was run once per model (2026-10-21). A second run could give other answers.
- Twenty questions give no general error rate, no permanent ranking of the models, and no error bound guaranteed by a quorum: the 2-of-3 quorum of TD 2 kept a wrong value on C09.
- The routing rule of TD 2 was written on the same twenty questions it is scored on, so its 20 of 20 is optimistic.
- The cost of an error (20 USD) and of an abstention (10 USD) are our own estimates, not figures given by a business.
- Costs with north or the day model are N/A: no paid route of the exact same model. Actual spend is N/A for the Groq lines: no dated proof of the free plan in the repository.
- The routing simulator of TD 2 (`atelier-routage.py`) is not used for any figure here. It works on synthetic scenarios and assumes that a model correct on a family in TD 1 stays correct on that family.
