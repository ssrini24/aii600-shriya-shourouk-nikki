"""Slide figures from results.json (run curve_decision.py first)."""
import json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
r = json.load(open("results.json"))
NAVY, BLUE, RED, GREY = "#1b2a41", "#2f6db5", "#d1495b", "#9aa5b1"
plt.rcParams.update({"font.size": 15, "axes.spines.top": False, "axes.spines.right": False, "font.family": "sans-serif"})
# Reason: held-out loss bars
fig, ax = plt.subplots(figsize=(6.4, 4))
names = ["Baseline", "Model\n(point)", "33rd pct\nrule"]
vals = [r["heldout_loss_baseline"], r["heldout_loss_model_point"], r["heldout_loss_q33"]]
b = ax.bar(names, vals, color=[GREY, GREY, BLUE], width=.6)
for x, v in zip(b, vals): ax.text(x.get_x() + x.get_width()/2, v + .06, f"{v:.2f}", ha="center", fontweight="bold")
ax.set(ylim=(0, 4.8), ylabel="Held-out loss (weighted points)", title="Loss at the actual 6.99-point curve")
fig.tight_layout(); fig.savefig("fig/slide_reason.png", dpi=170, transparent=True)
# Risk: where the actual curve falls
import pandas as pd
fig, ax = plt.subplots(figsize=(6.4, 4))
draws = np.load("fig/curve_draws.npy")
h, edges = np.histogram(draws, bins=30, range=(0, 8), density=True); y = h / h.max()
ax.bar(edges[:-1], y, width=np.diff(edges), align="edge", color="#c9dcf2", edgecolor=BLUE)
ax.axvline(r["rec_q33"], color=NAVY, lw=2); ax.text(r["rec_q33"] - .1, 1.02, "plan\n3.09", ha="right", color=NAVY, fontweight="bold")
ax.axvline(r["actual"], color=RED, lw=3); ax.text(r["actual"] - .1, .55, "actual\n6.99", ha="right", color=RED, fontweight="bold")
ax.set(xlim=(0, 8), ylim=(0, 1.3), xlabel="Final curve (points)", yticks=[], title="Simulated curves vs. what happened")
ax.spines["left"].set_visible(False)
fig.tight_layout(); fig.savefig("fig/slide_risk.png", dpi=170, transparent=True)
