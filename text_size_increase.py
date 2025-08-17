import json
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

# Load intent report JSON
with open("results/intent_report.json", "r") as f:
    report = json.load(f)

# Filter out average metrics
intent_data = {
    intent: values
    for intent, values in report.items()
    if isinstance(values, dict) and "precision" in values
}

# Convert to DataFrame
df = pd.DataFrame(intent_data).T.reset_index().rename(columns={"index": "intent"})

# Plot F1-score per intent
plt.figure(figsize=(14, 7))
sns.barplot(data=df, x="intent", y="f1-score", color="skyblue")
plt.title("F1-score per Intent", fontsize=16)
plt.xticks(rotation=45, ha='right', fontsize=10)
plt.yticks(fontsize=12)
plt.xlabel("Intent", fontsize=14)
plt.ylabel("F1-score", fontsize=14)
plt.tight_layout()
plt.savefig("results/intent_f1_scores.png")
plt.show()

# Plot support per intent
plt.figure(figsize=(14, 7))
sns.barplot(data=df, x="intent", y="support", color="lightgreen")
plt.title("Support per Intent", fontsize=16)
plt.xticks(rotation=45, ha='right', fontsize=10)
plt.yticks(fontsize=12)
plt.xlabel("Intent", fontsize=14)
plt.ylabel("Support (Sample Count)", fontsize=14)
plt.tight_layout()
plt.savefig("results/intent_support.png")
plt.show()
