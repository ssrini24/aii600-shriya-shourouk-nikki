"""Quantile decision rule for the curve. Run: python curve_decision.py
Simulates the week-9 predictive distribution of the curve (seed 600), picks the
1/3 quantile (overcurve costs 2x undercurve), and writes fig/ + results.json."""
import json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from grading import effective_scores, course_grades, curve_size, future_schedule, projected_grades

SEED, N_DRAWS, CUT = 600, 1000, 9
def loss(rec, truth):
    d = np.asarray(rec) - np.asarray(truth)
    return np.where(d > 0, 2 * d, -d)          # 2x if overcurve, 1x if undercurve

gb = effective_scores(pd.read_csv("data/gradebook.csv"))
T = float(pd.read_csv("data/policy.csv").set_index("field")["value"].loc["cut_B-"])
train = gb[gb.week <= CUT].copy(); tv = train.dropna(subset=["score"]).copy()
mu = tv.score.mean(); alpha = tv.groupby("category").score.mean() - mu
tv["r"] = tv.score - mu - tv.category.map(alpha)
st = tv.groupby("student_id").r.agg(["mean", "var", "count"])
s2 = max(st["var"].mean(), 1e-6); t2 = max(st["mean"].var() - (s2 / st["count"]).mean(), 1e-6)
k = st["count"] / (st["count"] + s2 / t2); theta = k * st["mean"]
fut = future_schedule(gb, CUT)
m = (mu + fut.category.map(alpha).fillna(0) + fut.student_id.map(theta).fillna(0)).clip(0, 100).to_numpy()
sd = np.sqrt(s2 + t2 * (1 - fut.student_id.map(k).fillna(0))).to_numpy()
rng = np.random.default_rng(SEED)
draws = np.array([curve_size(projected_grades(train, fut, pd.Series(np.clip(m + rng.normal(0, sd), 0, 100))), T)
                  for _ in range(N_DRAWS)])
actual = curve_size(course_grades(gb), T)
point = curve_size(projected_grades(train, fut, pd.Series(m)), T)
sm = tv.groupby("student_id").score.mean()
base = curve_size(projected_grades(train, fut, fut.student_id.map(sm).fillna(tv.score.mean()).clip(0, 100)), T)
q = float(np.quantile(draws, 1 / 3))
grid = np.linspace(0, 10, 1001)
exp_loss = np.array([loss(g, draws).mean() for g in grid])
res = dict(target=T, n_draws=N_DRAWS, seed=SEED, actual=actual, baseline_point=base, model_point=point,
           rec_q33=q, rec_median=float(np.median(draws)), draw_min=float(draws.min()), draw_max=float(draws.max()),
           p5=float(np.quantile(draws, .05)), p95=float(np.quantile(draws, .95)),
           heldout_loss_baseline=float(loss(base, actual)), heldout_loss_model_point=float(loss(point, actual)),
           heldout_loss_q33=float(loss(q, actual)), heldout_loss_zero=float(loss(0, actual)),
           exp_loss_q33=float(loss(q, draws).mean()), exp_loss_median=float(loss(np.median(draws), draws).mean()),
           exp_loss_model_point=float(loss(point, draws).mean()), exp_loss_baseline=float(loss(base, draws).mean()),
           evpi=float(loss(q, draws).mean()), grid_best=float(grid[exp_loss.argmin()]),
           p_under=float((draws > q).mean()), p_actual_beyond=float((draws >= actual).mean()))
np.save("fig/curve_draws.npy", draws)
json.dump(res, open("results.json", "w"), indent=1); print(json.dumps(res, indent=1))
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
ax[0].hist(draws, bins=30, color="#9db8d2"); ax[0].axvline(q, color="C3", lw=2, label=f"33rd pct = {q:.2f}")
ax[0].axvline(actual, color="k", ls="--", lw=2, label=f"actual = {actual:.2f}")
ax[0].set(xlabel="Simulated curve (points)", ylabel="Draws", title="Week-9 predictive curve"); ax[0].legend()
ax[1].plot(grid, exp_loss); ax[1].axvline(q, color="C3", lw=2)
ax[1].set(xlabel="Recommended curve (points)", ylabel="Expected loss", title="Expected loss vs recommendation")
fig.tight_layout(); fig.savefig("fig/curve_decision.png", dpi=150)
