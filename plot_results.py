"""Plot measured regression output after running regression.py."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parent / "results"
df = pd.read_csv(out / "summary.csv")
summary = df.groupby("fault")[["checks", "failures"]].sum()
summary["passed"] = summary["checks"] - summary["failures"]
summary.index = summary.index.map({0: "Normal RAM", 1: "Address Aliasing", 2: "Write Failure", 3: "Data Corruption"})
summary[["passed", "failures"]].plot(kind="bar", figsize=(10, 5), color=["#2E8B57", "#DC3545"])
plt.title("Memory Functional Verification - Regression Results")
plt.xlabel("Fault Configuration")
plt.ylabel("Verification Checks")
plt.xticks(rotation=0)
plt.legend(["Passed Checks", "Failed Checks"])
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(out / "regression_analysis.png", dpi=300)
