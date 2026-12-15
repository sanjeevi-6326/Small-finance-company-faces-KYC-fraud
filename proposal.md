# Proposal: central KYC checks and an audit trail

**For:** Finance company management | **From:** M. Kaviyarasu, Data Analytics intern
*Practice proposal. Costs are illustrative.*

## The problem
Two fake-document loans slipped through, KYC is on paper and email, and there is no audit trail. Estimated cost: about Rs 1.25 lakh a month.

## What I will deliver
1. **Risk score** on every loan, with plain-words reasons (duplicate document, edited file, shared phone or address, high loan-to-value, odd timing).
2. **Review list** each morning for the head office: only flagged loans, with a one-click "true / false alarm" note.
3. **Audit log:** who uploaded, who checked, when, and the decision, for every loan.
4. **Branch upload page** in simple language, replacing emailed scans, and a plan to add DigiLocker or video KYC where the company is permitted to use them.
5. **One-page guide** for branch staff.

## Time
| Week | Work |
|---|---|
| 1-2 | Study 6 months of past loans and the two fake cases, agree rules with the credit head |
| 3-4 | Build score, review list and audit log, run beside the current process |
| 5-6 | Train 12 branches, go live, adjust rules |

## Rough cost (illustrative)
Rs 40,000 one-time and Rs 6,000 a month for hosting in an Indian region and rule updates.

## Risks and how I handle them
| Risk | Plan |
|---|---|
| Too many false alarms tire reviewers | Start with a threshold giving about 5% of loans, review weekly |
| Fraudsters learn the rules | Keep rules private, add new ones from each confirmed case |
| Customer data leaves India | Host and back up only in India, restrict access by role |
| Staff skip the new upload page | Make it quicker than email, and head office accepts no emailed scans |
| Privacy and consent rules | Collect only what is needed, with consent, and confirm with the company's compliance officer |

## How success is measured
- **Zero fake-document loans** reaching disbursal.
- **Audit trail for 100% of loans** (every loan has uploader, checker, time and decision).
- Share of flags that prove true is tracked monthly and improves.
- Review time per flagged loan under 15 minutes.
