import os
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, roc_curve, auc, precision_recall_curve

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "evaluation_results_all.csv")

# Set global publication style
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "axes.labelweight": "bold",
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "legend.fontsize": 9.5,
    "figure.titlesize": 15,
    "figure.titleweight": "bold"
})

def load_data():
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    for r in rows:
        r["ground_truth"] = int(r["ground_truth"])
        r["fraud_score"] = float(r["fraud_score"])
        r["ela_score"] = float(r["ela_score"])
        r["ocr_match_ratio"] = float(r["ocr_match_ratio"])
    return rows

def draw_beautiful_confusion_matrix(ax, cm, title, subtitle="", threshold=60.0):
    """
    Renders a stylized, publication-ready confusion matrix with full semantic labels.
    cm layout:
    [[TN, FP],
     [FN, TP]]
    """
    tn, fp, fn, tp = cm.ravel()
    total = tn + fp + fn + tp
    
    # Custom color matrix: high green/blue for TN & TP, white for FP, light orange for FN
    # Normalize by total
    cell_values = np.array([[tn, fp], [fn, tp]])
    
    # Colormap: modern Teal/Cyan palette
    cmap = sns.color_palette(["#f8fafc", "#e0f2fe", "#38bdf8", "#0284c7", "#0369a1"], as_cmap=True)
    
    # Plot background heatmap
    sns.heatmap(
        cell_values,
        annot=False,
        cmap=cmap,
        cbar=False,
        ax=ax,
        linewidths=2.5,
        linecolor="#ffffff"
    )
    
    # Cell descriptions
    annotations = [
        [
            f"TRUE NEGATIVE\n(Authentic Cleared)\n\n{tn} / {tn+fp}\n({tn/total*100:.1f}%)",
            f"FALSE POSITIVE\n(False Alarm)\n\n{fp} / {tn+fp}\n({fp/total*100:.1f}%)"
        ],
        [
            f"FALSE NEGATIVE\n(Review Queue)\n\n{fn} / {fn+tp}\n({fn/total*100:.1f}%)",
            f"TRUE POSITIVE\n(Blocked 422)\n\n{tp} / {fn+tp}\n({tp/total*100:.1f}%)"
        ]
    ]
    
    # Text colors depending on background intensity
    colors = [
        ["#0f172a" if tn < total*0.4 else "#ffffff", "#dc2626" if fp > 0 else "#64748b"],
        ["#b45309" if fn > 0 else "#64748b", "#ffffff" if tp > total*0.25 else "#0f172a"]
    ]
    
    for i in range(2):
        for j in range(2):
            ax.text(
                j + 0.5, i + 0.5,
                annotations[i][j],
                ha="center", va="center",
                color=colors[i][j],
                fontsize=9.5,
                fontweight="bold"
            )
            
    ax.set_xticks([0.5, 1.5])
    ax.set_xticklabels(["Minted (Pass)\n(Score < 60)", "Rejected (HTTP 422)\n(Score ≥ 60)"], fontweight="bold")
    ax.set_yticks([0.5, 1.5])
    ax.set_yticklabels(["Authentic (0)", "Forged / Tampered (1)"], fontweight="bold", rotation=90, va="center")
    
    ax.set_xlabel("Predicted System Action", fontweight="bold", labelpad=8)
    ax.set_ylabel("Actual Ground Truth", fontweight="bold", labelpad=8)
    
    # Compute accuracy & metrics
    acc = (tp + tn) / total * 100
    prec = (tp / (tp + fp) * 100) if (tp + fp) > 0 else 0
    rec = (tp / (tp + fn) * 100) if (tp + fn) > 0 else 0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0
    spec = (tn / (tn + fp) * 100) if (tn + fp) > 0 else 0
    
    full_title = f"{title}\nAccuracy: {acc:.1f}% | Precision: {prec:.1f}% | Recall: {rec:.1f}% | F1: {f1:.1f}%"
    if subtitle:
        full_title = f"{title} ({subtitle})\nAcc: {acc:.1f}% | Prec: {prec:.1f}% | Rec: {rec:.1f}% | Spec: {spec:.1f}% | F1: {f1:.1f}%"
    ax.set_title(full_title, pad=12, fontsize=10.5)

def generate_matrices_figure(rows):
    """
    Creates a dedicated 4-panel figure comparing the confusion matrices:
    Master (300), Shriram (100), Sharun (100), Srihari (100).
    """
    shriram_rows = [r for r in rows if "Shriram" in r["dataset"]]
    sharun_rows = [r for r in rows if "Sharun" in r["dataset"]]
    srihari_rows = [r for r in rows if "Srihari" in r["dataset"]]
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 13))
    
    # 1. Combined Master
    y_true_all = [r["ground_truth"] for r in rows]
    y_pred_all = [1 if r["fraud_score"] >= 60.0 else 0 for r in rows]
    cm_all = confusion_matrix(y_true_all, y_pred_all, labels=[0, 1])
    draw_beautiful_confusion_matrix(axes[0, 0], cm_all, "Combined Master Corpus", "All 300 Documents Across 3 Partitions")
    
    # 2. Shriram
    y_true_sh = [r["ground_truth"] for r in shriram_rows]
    y_pred_sh = [1 if r["fraud_score"] >= 60.0 else 0 for r in shriram_rows]
    cm_sh = confusion_matrix(y_true_sh, y_pred_sh, labels=[0, 1])
    draw_beautiful_confusion_matrix(axes[0, 1], cm_sh, "Dataset 1: Shriram", "50 Authentic, 50 Forged across 4 Attack Vectors")
    
    # 3. Sharun
    y_true_sn = [r["ground_truth"] for r in sharun_rows]
    y_pred_sn = [1 if r["fraud_score"] >= 60.0 else 0 for r in sharun_rows]
    cm_sn = confusion_matrix(y_true_sn, y_pred_sn, labels=[0, 1])
    draw_beautiful_confusion_matrix(axes[1, 0], cm_sn, "Dataset 2: Sharun", "50 Genuine, 50 Fraudulent [001–050]")
    
    # 4. Srihari
    y_true_si = [r["ground_truth"] for r in srihari_rows]
    y_pred_si = [1 if r["fraud_score"] >= 60.0 else 0 for r in srihari_rows]
    cm_si = confusion_matrix(y_true_si, y_pred_si, labels=[0, 1])
    draw_beautiful_confusion_matrix(axes[1, 1], cm_si, "Dataset 3: Srihari", "50 Genuine, 50 Fraudulent [051–100]")
    
    fig.suptitle("CertChain Multi-Dataset Forensic Confusion Matrices (Hard Rejection Cutoff T = 60.0)", fontsize=16, y=0.99)
    plt.tight_layout()
    out_path = os.path.join(BASE_DIR, "fig_confusion_matrices.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[+] Saved confusion matrices figure to: {out_path}")

def generate_master_dashboard(rows):
    """
    Creates a comprehensive 6-panel evaluation dashboard combining:
    1. Master Confusion Matrix (300)
    2. Multi-Dataset ROC Curves
    3. Precision-Recall Curves
    4. Threshold Sensitivity Curves (0 to 100)
    5. Fraud Score Distribution (Authentic vs Forged)
    6. Per-Attack Category Detection Rates
    """
    fig = plt.figure(figsize=(18, 11))
    gs = fig.add_gridspec(2, 3, hspace=0.32, wspace=0.28)
    
    y_true_all = np.array([r["ground_truth"] for r in rows])
    scores_all = np.array([r["fraud_score"] for r in rows])
    
    # --- PANEL 1: Master Confusion Matrix ---
    ax1 = fig.add_subplot(gs[0, 0])
    y_pred_all = (scores_all >= 60.0).astype(int)
    cm_all = confusion_matrix(y_true_all, y_pred_all, labels=[0, 1])
    draw_beautiful_confusion_matrix(ax1, cm_all, "Combined Master Confusion Matrix", "N = 300 Documents")
    
    # --- PANEL 2: Multi-Corpus ROC Curves ---
    ax2 = fig.add_subplot(gs[0, 1])
    colors = {"Shriram": "#0284c7", "Sharun": "#10b981", "Srihari": "#f59e0b", "Combined": "#dc2626"}
    
    for ds_name, key, col in [
        ("Shriram (Dataset 1)", "Shriram", colors["Shriram"]),
        ("Sharun (Dataset 2)", "Sharun", colors["Sharun"]),
        ("Srihari (Dataset 3)", "Srihari", colors["Srihari"])
    ]:
        sub = [r for r in rows if key in r["dataset"]]
        yt = [r["ground_truth"] for r in sub]
        sc = [r["fraud_score"] for r in sub]
        fpr, tpr, _ = roc_curve(yt, sc)
        roc_auc = auc(fpr, tpr)
        ax2.plot(fpr, tpr, color=col, lw=2.0, label=f"{key} (AUC = {roc_auc:.3f})")
        
    fpr_all, tpr_all, _ = roc_curve(y_true_all, scores_all)
    auc_all = auc(fpr_all, tpr_all)
    ax2.plot(fpr_all, tpr_all, color=colors["Combined"], lw=2.5, linestyle="--", label=f"Combined Master (AUC = {auc_all:.3f})")
    ax2.plot([0, 1], [0, 1], color="#94a3b8", lw=1.2, linestyle=":", label="Random Chance")
    
    ax2.set_xlim([-0.02, 1.02])
    ax2.set_ylim([-0.02, 1.05])
    ax2.set_xlabel("False Positive Rate (FPR)", fontweight="bold")
    ax2.set_ylabel("True Positive Rate (Recall)", fontweight="bold")
    ax2.set_title("Master ROC Curves (300 Documents)", pad=10)
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#e2e8f0", fontsize=9)
    
    # --- PANEL 3: Precision-Recall Curves ---
    ax3 = fig.add_subplot(gs[0, 2])
    prec_all, rec_all, _ = precision_recall_curve(y_true_all, scores_all)
    pr_auc = auc(rec_all, prec_all)
    ax3.plot(rec_all, prec_all, color="#8b5cf6", lw=2.5, label=f"PR Curve (AUC = {pr_auc:.3f})")
    ax3.fill_between(rec_all, prec_all, color="#8b5cf6", alpha=0.15)
    ax3.axhline(y=0.5, color="#94a3b8", linestyle=":", label="Baseline (50% Prevalence)")
    ax3.set_xlim([-0.02, 1.02])
    ax3.set_ylim([0.48, 1.03])
    ax3.set_xlabel("Recall (Sensitivity)", fontweight="bold")
    ax3.set_ylabel("Precision (Positive Predictive Value)", fontweight="bold")
    ax3.set_title("Precision-Recall Trajectory", pad=10)
    ax3.grid(True, linestyle=":", alpha=0.6)
    ax3.legend(loc="lower left", frameon=True, facecolor="white", edgecolor="#e2e8f0", fontsize=9)
    
    # --- PANEL 4: Threshold Sensitivity Analysis ---
    ax4 = fig.add_subplot(gs[1, 0])
    thresholds = np.linspace(0, 100, 201)
    accs, recs, precs, f1s = [], [], [], []
    for t in thresholds:
        yp = (scores_all >= t).astype(int)
        tp = int(np.sum((y_true_all == 1) & (yp == 1)))
        fp = int(np.sum((y_true_all == 0) & (yp == 1)))
        tn = int(np.sum((y_true_all == 0) & (yp == 0)))
        fn = int(np.sum((y_true_all == 1) & (yp == 0)))
        ac = (tp + tn) / len(y_true_all)
        pr = tp / (tp + fp) if (tp + fp) > 0 else 0
        rc = tp / (tp + fn) if (tp + fn) > 0 else 0
        f = (2 * pr * rc) / (pr + rc) if (pr + rc) > 0 else 0
        accs.append(ac)
        precs.append(pr)
        recs.append(rc)
        f1s.append(f)
        
    ax4.plot(thresholds, accs, color="#10b981", lw=2.0, label="Accuracy")
    ax4.plot(thresholds, f1s, color="#8b5cf6", lw=2.0, label="F1-Score")
    ax4.plot(thresholds, recs, color="#0284c7", lw=1.8, linestyle="--", label="Recall")
    ax4.axvline(x=15.0, color="#f59e0b", linestyle=":", lw=1.8, label="Review Gate (T=15)")
    ax4.axvline(x=60.0, color="#ef4444", linestyle="--", lw=1.8, label="Rejection Cutoff (T=60)")
    ax4.set_xlim([0, 100])
    ax4.set_ylim([0.45, 1.02])
    ax4.set_xlabel("Decision Threshold (T)", fontweight="bold")
    ax4.set_ylabel("Metric Value", fontweight="bold")
    ax4.set_title("Operational Threshold Sensitivity", pad=10)
    ax4.grid(True, linestyle=":", alpha=0.6)
    ax4.legend(loc="lower left", frameon=True, facecolor="white", edgecolor="#e2e8f0", fontsize=8.5)
    
    # --- PANEL 5: Bimodal Score Distribution ---
    ax5 = fig.add_subplot(gs[1, 1])
    auth_scores = [r["fraud_score"] for r in rows if r["ground_truth"] == 0]
    forged_scores = [r["fraud_score"] for r in rows if r["ground_truth"] == 1]
    
    sns.kdeplot(auth_scores, ax=ax5, fill=True, color="#0284c7", alpha=0.4, lw=2.0, label=f"Authentic / Genuine (N={len(auth_scores)})")
    sns.kdeplot(forged_scores, ax=ax5, fill=True, color="#ef4444", alpha=0.4, lw=2.0, label=f"Forged / Fraudulent (N={len(forged_scores)})")
    ax5.axvline(x=60.0, color="#dc2626", linestyle="--", lw=1.8, label="HTTP 422 Block (T=60)")
    ax5.axvline(x=15.0, color="#f59e0b", linestyle=":", lw=1.8, label="Review Gate (T=15)")
    ax5.set_xlim([-5, 105])
    ax5.set_xlabel("Composite Fraud Score (S)", fontweight="bold")
    ax5.set_ylabel("Probability Density", fontweight="bold")
    ax5.set_title("Bimodal Fraud Score Distribution", pad=10)
    ax5.grid(True, linestyle=":", alpha=0.6)
    ax5.legend(loc="upper center", frameon=True, facecolor="white", edgecolor="#e2e8f0", fontsize=8.5)
    
    # --- PANEL 6: Per-Attack Class Detection Rates ---
    ax6 = fig.add_subplot(gs[1, 2])
    cats = sorted(list(set(r["category"] for r in rows if r["ground_truth"] == 1)))
    
    # Shorten category names for clean display
    labels = []
    rates = []
    counts = []
    for c in cats:
        items = [r for r in rows if r["category"] == c]
        blocked = sum(1 for r in items if r["fraud_score"] >= 60.0)
        rate = blocked / len(items) * 100
        short_name = (
            c.replace("Sharun ", "").replace("Srihari ", "")
            .replace("Transcript", "Trans.")
            .replace("Impossible CGPA (>10.0)", "CGPA > 10")
            .replace("Altered CGPA", "Altered CGPA")
            .replace("Fake USN Identity", "Fake USN (Review)")
            .replace("Raster Image Splice", "Image Splice")
            .replace("Grade Discordance", "Grade Disc.")
            .replace("Fictitious Institution", "Fict. Inst. (Review)")
            .replace("Compound Forgery", "Compound")
        )
        labels.append(f"{short_name}\n(N={len(items)})")
        rates.append(rate)
        counts.append(len(items))
        
    bar_colors = ["#10b981" if r >= 99 else "#f59e0b" if r > 0 else "#64748b" for r in rates]
    bars = ax6.barh(range(len(labels)), rates, color=bar_colors, edgecolor="#0f172a", height=0.65, lw=1.0)
    ax6.set_yticks(range(len(labels)))
    ax6.set_yticklabels(labels, fontsize=8.5)
    ax6.set_xlim([0, 115])
    ax6.set_xlabel("Hard Rejection Rate (%) at T=60.0", fontweight="bold")
    ax6.set_title("Per-Attack Hard Interception Rate", pad=10)
    ax6.grid(True, axis="x", linestyle=":", alpha=0.6)
    
    for bar, rate in zip(bars, rates):
        ax6.text(
            bar.get_width() + 2, bar.get_y() + bar.get_height()/2,
            f"{rate:.0f}%" if rate > 0 else "0% (Review)",
            va="center", fontsize=8.5, fontweight="bold",
            color="#0f172a" if rate > 0 else "#b45309"
        )
        
    fig.suptitle("CertChain Multi-Corpus Forensic Evaluation Master Dashboard (N = 300 Documents)", fontsize=16, y=0.985)
    out_path = os.path.join(BASE_DIR, "fig_master_benchmark_dashboard.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[+] Saved master benchmark dashboard to: {out_path}")

if __name__ == "__main__":
    data = load_data()
    print(f"Loaded {len(data)} rows from CSV.")
    generate_matrices_figure(data)
    generate_master_dashboard(data)

