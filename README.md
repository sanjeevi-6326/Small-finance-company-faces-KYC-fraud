# Gold loan KYC risk score

Flags unusual loans with a **rule-based score (0-100)** and a plain-words reason for every point.

## Run
    pip install pandas numpy matplotlib
    python make_sample_data.py     # creates loans_sample.csv
    python risk_score.py           # writes flagged_loans.csv, output.txt, screenshots/

## Data source (read this)
`loans_sample.csv` is **fully made up** by `make_sample_data.py`: 600 loans, 12 branches, with 24 planted fraud loans. No real people, phones or documents. `doc_hash` stands for a fingerprint of the scanned file. Gold rate (Rs 8,000 per gram of 24k) is an assumption.

## The rules
| Rule | Points |
|---|---|
| Same document file used by more than one customer | 40 |
| Document saved by photo-editing software | 35 |
| Same phone number used by different customers | 30 |
| Loan above 75% of gold value (internal limit, assumption) | 20 (+10 above 85%) |
| Same address used by different customers | 15 |
| New loan less than 30 days after previous | 15 |
| Submitted before 8am or after 8pm | 10 |
| Loan above Rs 5 lakh on paper KYC only | 10 |

Score 30 or more = **review**. 50 or more = **high**. Reasons are written to `flagged_loans.csv`, so branch staff and auditors can read why.

## Results (sample data)
- 33 of 600 loans flagged (5.5%), 2 high risk.
- All 24 planted frauds were flagged; 9 flags were innocent oddities (precision 73%).

## Honest limits
- **The test is circular.** I planted the fraud patterns and wrote rules for them, so 100% recall only shows the rules work as written, not that they find real fraud.
- **I tuned the weights after a first run.** First run: recall 67% (phone sharing scored 25, below the threshold of 30). I raised phone sharing to 30 and added an address rule. With real data, tune on past confirmed cases.
- File fingerprints only catch exact copies, not a re-photographed document.
- A flag means "a person should look", never "this customer is a fraud".
- A rule score is not a trained model. With enough real labelled cases, try one later.

## Screenshots
`screenshots/1_score_and_rules.png` and `screenshots/2_top_flags.png`.

## If I used AI tools, what I checked myself
AI helped write the code and documents. Tick only what you really did:
- [ ] I ran both scripts myself and got the same output.
- [ ] I checked 3 flagged loans by hand against their reasons.
- [ ] I changed a weight and saw which loans moved in or out of review.
- [ ] I understood why the test is circular.

## What I would do differently next time
Ask the client for past fraud cases first, tune and test on separate data, and add a feedback column so reviewers can mark flags as true or false.
