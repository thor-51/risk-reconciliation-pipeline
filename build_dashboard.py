"""
build_dashboard.py
Generates a matplotlib preview dashboard (4 panels, mirrors what the Tableau
dashboard should show) and exports a clean, Tableau-ready CSV.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")

def main():
    df = pd.read_csv("outputs/reconciliation_results.csv")
    exceptions = df[df["category"] != "clean_match"].copy()

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    fig.suptitle("Risk Reconciliation & Exception Dashboard", fontsize=15, fontweight="bold")

    # Panel 1: Exceptions by category
    cat_counts = exceptions["category"].value_counts()
    axes[0, 0].bar(cat_counts.index, cat_counts.values, color="#2b5b84")
    axes[0, 0].set_title("Exceptions by Category")
    axes[0, 0].set_ylabel("Count")
    axes[0, 0].tick_params(axis='x', rotation=25)

    # Panel 2: Exception value by desk
    value_by_desk = exceptions.groupby("desk")["amount_diff"].sum().sort_values(ascending=False)
    axes[0, 1].bar(value_by_desk.index, value_by_desk.values, color="#a83232")
    axes[0, 1].set_title("Total Exception Value by Desk")
    axes[0, 1].set_ylabel("$ Value")
    axes[0, 1].tick_params(axis='x', rotation=25)

    # Panel 3: High priority vs normal (value concentration)
    hp_value = exceptions[exceptions["high_priority"]]["amount_diff"].sum()
    other_value = exceptions[~exceptions["high_priority"]]["amount_diff"].sum()
    axes[1, 0].pie([hp_value, other_value],
                   labels=[f"High Priority\n(21 accounts)", "All Other Exceptions"],
                   autopct="%1.1f%%", colors=["#c0392b", "#95a5a6"], startangle=90)
    axes[1, 0].set_title("Exception Value Concentration")

    # Panel 4: Top 10 counterparties by exception count
    top_cpty = exceptions["counterparty"].value_counts().head(10)
    axes[1, 1].barh(top_cpty.index[::-1], top_cpty.values[::-1], color="#2b8446")
    axes[1, 1].set_title("Top 10 Counterparties by Exception Count")
    axes[1, 1].set_xlabel("Count")

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig("outputs/dashboard_preview.png", dpi=150)
    print("Saved dashboard preview to outputs/dashboard_preview.png")

    # Tableau-ready export: clean, well-typed, single flat table
    tableau_export = df.copy()
    tableau_export.to_csv("outputs/tableau_import_ready.csv", index=False)
    print("Saved Tableau-ready export to outputs/tableau_import_ready.csv")

if __name__ == "__main__":
    main()
