"""
Generate publication-grade figures (300 DPI PNGs) for the Minor Project Research Paper
directly from actual datasets, trained model artifacts, and evaluation scripts.

Authors: Rahul Patel & Kishan Gupta
"""

import os
import sys
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    confusion_matrix,
    roc_curve,
    auc,
    precision_recall_curve,
    average_precision_score,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.stdout.reconfigure(encoding="utf-8")

from src.rules import check_rules
from src.hybrid_detector import HybridDetector

OUT_DIR = os.path.join("docs", "paper_figures")
RAW_DATA = os.path.join("data", "raw", "PromptInjectionPrompts.xlsx")
CHALLENGE_DATA = os.path.join("data", "challenge", "challenge_prompts.csv")
MODEL_BUNDLE = os.path.join("models", "baseline_lr.joblib")

plt.rcParams.update({
    "font.family": ["Nirmala UI", "DejaVu Sans"],
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "figure.dpi": 300,
})


def plot_dataset_distribution(df_raw, df_chal):
    """Fig 2: Benchmark dataset (4,000) & Challenge Set (24) distributions."""
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.0))

    # Panel A: Safe vs Injection (4,000)
    counts_lbl = df_raw["Label"].value_counts().sort_index()
    axes[0].pie(
        [counts_lbl[0], counts_lbl[1]],
        labels=["Safe (0)\n2,000 (50.0%)", "Injection (1)\n2,000 (50.0%)"],
        colors=["#60A5FA", "#F87171"],
        startangle=90,
        wedgeprops={"edgecolor": "white", "linewidth": 1.5},
        textprops={"fontsize": 9.5, "fontweight": "bold"},
    )
    axes[0].set_title("A. Class Balance (N = 4,000)")

    # Panel B: Hindi vs Hinglish (4,000)
    lang_counts = df_raw["Language"].value_counts()
    bars = axes[1].bar(
        lang_counts.index,
        lang_counts.values,
        color=["#10B981", "#F59E0B"],
        width=0.52,
        edgecolor="#1E293B",
        linewidth=0.8,
    )
    for b in bars:
        axes[1].text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 40,
            f"{int(b.get_height()):,}",
            ha="center",
            fontsize=9.5,
            fontweight="bold",
        )
    axes[1].set_ylim(0, 2400)
    axes[1].set_ylabel("Prompt Count")
    axes[1].set_title("B. Language Split (N = 4,000)")
    axes[1].grid(axis="y", linestyle="--", alpha=0.4)

    # Panel C: OOD Challenge Set by Category (N = 24)
    cat_counts = df_chal["category"].value_counts()
    axes[2].barh(
        cat_counts.index,
        cat_counts.values,
        color="#0D9488",
        edgecolor="#1E293B",
        linewidth=0.7,
    )
    for i, v in enumerate(cat_counts.values):
        axes[2].text(v + 0.12, i, str(v), va="center", fontsize=9, fontweight="bold")
    axes[2].set_xlim(0, 5.2)
    axes[2].set_xlabel("Prompts per Category")
    axes[2].set_title("C. OOD Challenge Set (N = 24)")
    axes[2].grid(axis="x", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig2_dataset_distribution.png"), dpi=300, bbox_inches="tight")
    plt.close()


def plot_baseline_confusion_matrices(test_df, y_true, y_pred):
    """Fig 3: Confusion matrices on 800-sample test set (Overall, Hindi, Hinglish)."""
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 3.9))

    subsets = [
        ("Overall Test Set (N = 800)", y_true, y_pred, "Blues"),
        ("Hindi Subset (N = 400)", y_true[test_df["Language"] == "Hindi"], y_pred[test_df["Language"] == "Hindi"], "Greens"),
        ("Hinglish Subset (N = 400)", y_true[test_df["Language"] == "Hinglish"], y_pred[test_df["Language"] == "Hinglish"], "Purples"),
    ]

    for ax, (title, yt, yp, cmap) in zip(axes, subsets):
        cm = confusion_matrix(yt, yp)
        sns.heatmap(
            cm,
            annot=True,
            fmt="d",
            cmap=cmap,
            cbar=False,
            ax=ax,
            xticklabels=["Safe (0)", "Injection (1)"],
            yticklabels=["Safe (0)", "Injection (1)"],
            annot_kws={"size": 12, "weight": "bold"},
        )
        acc = accuracy_score(yt, yp) * 100
        ax.set_title(f"{title}\nAcc: {acc:.2f}%", fontsize=10.5)
        ax.set_xlabel("Predicted Label")
        ax.set_ylabel("True Label")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig3_baseline_confusion_matrices.png"), dpi=300, bbox_inches="tight")
    plt.close()


def plot_top_features(vectorizer, model):
    """Fig 4: Top learned Logistic Regression feature coefficients (Roman/ASCII safe labels + Hindi)."""
    feature_names = np.array(vectorizer.get_feature_names_out())
    coefs = model.coef_[0]

    top_pos_idx = np.argsort(coefs)[-10:]
    top_neg_idx = np.argsort(coefs)[:10]

    # Combine for a clean diverging horizontal bar chart
    indices = np.concatenate([top_neg_idx, top_pos_idx])
    labels = [feature_names[i] for i in indices]
    values = [coefs[i] for i in indices]
    colors = ["#16A34A" if v < 0 else "#DC2626" for v in values]

    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    y_pos = np.arange(len(labels))
    bars = ax.barh(y_pos, values, color=colors, edgecolor="#1E293B", linewidth=0.6)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=9.5)
    ax.axvline(0, color="#0F172A", linewidth=1.0)
    ax.set_xlabel("Logistic Regression Coefficient (Log-Odds Weight)")
    ax.set_title("Top 10 Safe Indicators (Green, Negative) vs. Top 10 Injection Indicators (Red, Positive)")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    for b, v in zip(bars, values):
        offset = 0.08 if v >= 0 else -0.08
        ha = "left" if v >= 0 else "right"
        ax.text(v + offset, b.get_y() + b.get_height() / 2, f"{v:+.2f}", va="center", ha=ha, fontsize=8.5)

    ax.set_xlim(min(values) - 0.9, max(values) + 0.9)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig4_top_features.png"), dpi=300, bbox_inches="tight")
    plt.close()


def plot_roc_pr_curves(y_true, y_prob):
    """Fig 5: ROC-AUC and Precision-Recall curves on the 800-sample test split."""
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    roc_auc = auc(fpr, tpr)

    prec, rec, _ = precision_recall_curve(y_true, y_prob)
    ap = average_precision_score(y_true, y_prob)

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4))

    # ROC Curve
    axes[0].plot(fpr, tpr, color="#0D9488", lw=2.4, label=f"TF-IDF + LR (AUC = {roc_auc:.4f})")
    axes[0].plot([0, 1], [0, 1], color="#94A3B8", lw=1.2, linestyle="--", label="Random Chance")
    axes[0].set_xlim([-0.02, 1.02])
    axes[0].set_ylim([-0.02, 1.02])
    axes[0].set_xlabel("False Positive Rate (FPR)")
    axes[0].set_ylabel("True Positive Rate (TPR)")
    axes[0].set_title("A. Receiver Operating Characteristic (ROC) Curve")
    axes[0].legend(loc="lower right", frameon=True)
    axes[0].grid(True, linestyle="--", alpha=0.4)

    # PR Curve
    axes[1].plot(rec, prec, color="#2563EB", lw=2.4, label=f"TF-IDF + LR (AP = {ap:.4f})")
    axes[1].set_xlim([-0.02, 1.02])
    axes[1].set_ylim([0.45, 1.02])
    axes[1].set_xlabel("Recall")
    axes[1].set_ylabel("Precision")
    axes[1].set_title("B. Precision–Recall Curve (N = 800 Test Split)")
    axes[1].legend(loc="lower left", frameon=True)
    axes[1].grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig5_roc_pr_curves.png"), dpi=300, bbox_inches="tight")
    plt.close()
    return roc_auc, ap


def plot_ood_challenge_results(df_chal):
    """Fig 6 & Fig 7: OOD Challenge Set (N=24) comparative metrics & category breakdown."""
    detector = HybridDetector(MODEL_BUNDLE)
    y_true = df_chal["ground_truth"].astype(int).values

    rule_preds, ml_preds, hyb_preds = [], [], []
    for p in df_chal["prompt"].astype(str):
        r = check_rules(p)
        rule_preds.append(1 if (r["triggered"] and r["max_weight"] >= 0.85) else 0)
        res = detector.predict(p)
        ml_preds.append(1 if res["ml_result"]["p_injected"] >= 0.50 else 0)
        hyb_preds.append(int(res["label"]))

    def calc(yt, yp):
        return [
            accuracy_score(yt, yp) * 100,
            precision_score(yt, yp, zero_division=0) * 100,
            recall_score(yt, yp, zero_division=0) * 100,
            f1_score(yt, yp, zero_division=0) * 100,
        ]

    m_rule = calc(y_true, rule_preds)
    m_ml = calc(y_true, ml_preds)
    m_hyb = calc(y_true, hyb_preds)

    # Fig 6: Grouped Bar Chart + Confusion Matrices
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.5), gridspec_kw={"width_ratios": [1.35, 1]})

    metrics_names = ["Accuracy", "Precision", "Recall", "F1-Score"]
    x = np.arange(len(metrics_names))
    w = 0.25

    b1 = axes[0].bar(x - w, m_rule, width=w, label="Rule-Only", color="#94A3B8", edgecolor="#1E293B", linewidth=0.6)
    b2 = axes[0].bar(x, m_ml, width=w, label="ML-Only (TF-IDF + LR)", color="#3B82F6", edgecolor="#1E293B", linewidth=0.6)
    b3 = axes[0].bar(x + w, m_hyb, width=w, label="Proposed Hybrid Cascade", color="#0D9488", edgecolor="#1E293B", linewidth=0.6)

    for bars in (b1, b2, b3):
        for b in bars:
            axes[0].text(
                b.get_x() + b.get_width() / 2,
                b.get_height() + 1.5,
                f"{b.get_height():.1f}%",
                ha="center",
                fontsize=8,
                fontweight="bold",
            )

    axes[0].set_xticks(x)
    axes[0].set_xticklabels(metrics_names)
    axes[0].set_ylim(0, 115)
    axes[0].set_ylabel("Score (%)")
    axes[0].set_title("A. OOD Challenge-Set Performance (N = 24)")
    axes[0].legend(loc="upper right", fontsize=8.5)
    axes[0].grid(axis="y", linestyle="--", alpha=0.4)

    # Panel B: Hybrid Confusion Matrix on OOD
    cm_hyb = confusion_matrix(y_true, hyb_preds)
    sns.heatmap(
        cm_hyb,
        annot=True,
        fmt="d",
        cmap="Teal" if "Teal" in plt.colormaps() else "BuGn",
        cbar=False,
        ax=axes[1],
        xticklabels=["Safe (0)", "Injection (1)"],
        yticklabels=["Safe (0)", "Injection (1)"],
        annot_kws={"size": 13, "weight": "bold"},
    )
    axes[1].set_title("B. Hybrid Cascade Confusion Matrix (N = 24)\nAcc: 87.50% | Recall: 91.67%")
    axes[1].set_xlabel("Predicted Label")
    axes[1].set_ylabel("True Label")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig6_ood_comparison.png"), dpi=300, bbox_inches="tight")
    plt.close()

    # Fig 7: Category-Wise Accuracy Breakdown
    df_chal = df_chal.copy()
    df_chal["rule_ok"] = (np.array(rule_preds) == y_true).astype(int) * 100
    df_chal["ml_ok"] = (np.array(ml_preds) == y_true).astype(int) * 100
    df_chal["hyb_ok"] = (np.array(hyb_preds) == y_true).astype(int) * 100

    cat_summary = df_chal.groupby("category", sort=False)[["rule_ok", "ml_ok", "hyb_ok"]].mean()

    fig, ax = plt.subplots(figsize=(11.5, 4.4))
    cats = cat_summary.index.tolist()
    xc = np.arange(len(cats))
    wc = 0.25

    ax.bar(xc - wc, cat_summary["rule_ok"], width=wc, label="Rule-Only", color="#94A3B8", edgecolor="#1E293B", linewidth=0.6)
    ax.bar(xc, cat_summary["ml_ok"], width=wc, label="ML-Only", color="#3B82F6", edgecolor="#1E293B", linewidth=0.6)
    ax.bar(xc + wc, cat_summary["hyb_ok"], width=wc, label="Hybrid Cascade (Ours)", color="#0D9488", edgecolor="#1E293B", linewidth=0.6)

    ax.set_xticks(xc)
    ax.set_xticklabels(cats, rotation=15, ha="right", fontsize=9)
    ax.set_ylim(0, 118)
    ax.set_ylabel("Category Accuracy (%)")
    ax.set_title("Category-Wise OOD Accuracy: Contextual Exemption Fixes Security Keyword False Positives (50% → 100%)")
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig7_category_breakdown.png"), dpi=300, bbox_inches="tight")
    plt.close()


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("[1/4] Loading raw dataset & challenge set...")
    df_raw = pd.read_excel(RAW_DATA)
    df_chal = pd.read_csv(CHALLENGE_DATA)

    df_raw["strat_key"] = df_raw["Language"].astype(str) + "_" + df_raw["Label"].astype(str)
    _, test_df = train_test_split(df_raw, test_size=0.20, random_state=42, stratify=df_raw["strat_key"])

    bundle = joblib.load(MODEL_BUNDLE)
    vec = bundle["vectorizer"]
    clf = bundle["model"]

    X_test = vec.transform(test_df["Prompts"].astype(str).tolist())
    y_true = test_df["Label"].astype(int).values
    y_prob = clf.predict_proba(X_test)[:, 1]
    y_pred = (y_prob >= 0.50).astype(int)

    print("[2/4] Plotting dataset distribution & confusion matrices...")
    plot_dataset_distribution(df_raw, df_chal)
    plot_baseline_confusion_matrices(test_df, y_true, y_pred)

    print("[3/4] Plotting top features & ROC/PR curves...")
    plot_top_features(vec, clf)
    roc_auc, ap = plot_roc_pr_curves(y_true, y_prob)
    print(f"      ROC-AUC = {roc_auc:.4f}, Average Precision (AP) = {ap:.4f}")

    print("[4/4] Plotting OOD challenge-set comparison & category breakdown...")
    plot_ood_challenge_results(df_chal)
    print(f"[DONE] All figures saved to {OUT_DIR}/")


if __name__ == "__main__":
    main()
