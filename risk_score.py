"""Rule-based risk score for gold loans. Every point comes from a named rule, so every flag is explainable."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LTV_LIMIT = 0.75      # internal limit (assumption, set by the client's policy)
FLAG_AT, HIGH_AT = 30, 50

df = pd.read_csv("loans_sample.csv")
df["ltv"] = df.loan_amount / df.gold_value

def shared_by_other_customers(col):
    n = df.groupby(col).customer_id.transform("nunique")
    return n >= 2

rules = {   # name: (points, boolean series, plain-words reason)
    "doc_reused":  (40, shared_by_other_customers("doc_hash"), "Same document file used by more than one customer"),
    "phone_shared": (30, shared_by_other_customers("phone"), "Same phone number used by different customers"),
    "address_shared": (15, shared_by_other_customers("address_id"), "Same address used by different customers"),
    "doc_edited":  (35, df.doc_software == "photo_editor", "Document was saved by photo-editing software"),
    "ltv_high":    (20, df.ltv > LTV_LIMIT, f"Loan is more than {LTV_LIMIT:.0%} of gold value"),
    "ltv_extreme": (10, df.ltv > 0.85, "Loan is more than 85% of gold value"),
    "odd_hour":    (10, (df.hour < 8) | (df.hour >= 20), "Submitted outside 8am to 8pm"),
    "rapid_repeat": (15, df.days_since_prev_loan < 30, "New loan less than 30 days after the previous one"),
    "paper_big":   (10, (df.kyc_method == "paper_scan") & (df.loan_amount > 500000), "Large loan on paper KYC only"),
}
df["score"] = 0
df["reasons"] = ""
for name, (pts, mask, why) in rules.items():
    df["score"] += mask.astype(int) * pts
    df.loc[mask, "reasons"] += why + f" (+{pts}); "
df["score"] = df.score.clip(upper=100)
df["flag"] = pd.cut(df.score, [-1, FLAG_AT - 1, HIGH_AT - 1, 100], labels=["ok", "review", "high"])

flagged = df[df.score >= FLAG_AT].sort_values("score", ascending=False)
flagged[["loan_id", "branch", "officer", "customer_name", "loan_amount", "ltv", "score", "flag", "reasons"]] \
    .round(2).to_csv("flagged_loans.csv", index=False)

tp = int(((df.score >= FLAG_AT) & (df.is_fraud == 1)).sum())
print(f"Loans: {len(df)}   flagged for review: {len(flagged)} ({len(flagged)/len(df):.1%})   high risk: {(df.flag=='high').sum()}")
print(f"Planted fraud: {df.is_fraud.sum()}   caught: {tp}   recall {tp/df.is_fraud.sum():.0%}   precision {tp/len(flagged):.0%}")
missed = df[(df.is_fraud == 1) & (df.score < FLAG_AT)]
print("Missed:", ", ".join(f"{r.loan_id} (score {r.score})" for r in missed.itertuples()) or "none")
print("\nTop 8 flags:")
for r in flagged.head(8).itertuples():
    print(f"  {r.loan_id}  {r.branch}  score {r.score}  {r.reasons}")
counts = {why: int(mask.sum()) for _, (_, mask, why) in rules.items()}
print("\nRule hits:"); [print(f"  {v:3d}  {k}") for k, v in counts.items()]

fig, ax = plt.subplots(1, 2, figsize=(12, 4.8))
ax[0].hist(df.score, bins=range(0, 105, 5), color="#2563eb")
ax[0].axvline(FLAG_AT, color="#f59e0b", ls="--", label=f"review at {FLAG_AT}")
ax[0].axvline(HIGH_AT, color="#dc2626", ls="--", label=f"high at {HIGH_AT}")
ax[0].set_yscale("log"); ax[0].set_xlabel("Risk score"); ax[0].set_ylabel("Loans (log scale)")
ax[0].set_title("Most loans score 0"); ax[0].legend()
ax[1].barh(list(counts)[::-1], list(counts.values())[::-1], color="#0f766e")
ax[1].set_title("Loans hit by each rule"); ax[1].set_xlabel("Loans")
ax[1].tick_params(axis="y", labelsize=8)
plt.tight_layout(); plt.savefig("screenshots/1_score_and_rules.png", dpi=150)

top = flagged.head(10)
fig = plt.figure(figsize=(13, 7.5))
fig.suptitle("Top 10 flagged loans with reasons (sample data)", fontsize=13, y=0.97)
ax = fig.add_axes([0.02, 0.02, 0.96, 0.88]); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
lines = [r.reasons.rstrip("; ").split("; ") for r in top.itertuples()]
unit = 0.88 / (1 + sum(len(l) for l in lines))
y = 1.0
for head, xs in [(["Loan", "Branch", "Score", "Why flagged"], [0.01, 0.1, 0.18, 0.26])]:
    for t, x in zip(head, xs):
        ax.text(x, y - unit / 2, t, weight="bold", va="center", fontsize=10)
y -= unit
for r, ls in zip(top.itertuples(), lines):
    h = unit * len(ls)
    ax.add_patch(plt.Rectangle((0, y - h), 1, h, fill=False, ec="#94a3b8", lw=0.8))
    ax.text(0.01, y - h / 2, r.loan_id, va="center", fontsize=9)
    ax.text(0.10, y - h / 2, r.branch, va="center", fontsize=9)
    ax.text(0.18, y - h / 2, str(int(r.score)), va="center", fontsize=9, weight="bold")
    ax.text(0.26, y - h / 2, "\n".join(ls), va="center", fontsize=8.5, linespacing=1.3)
    y -= h
plt.savefig("screenshots/2_top_flags.png", dpi=150)
