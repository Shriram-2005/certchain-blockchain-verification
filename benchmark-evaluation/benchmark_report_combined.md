# CertChain Multi-Dataset Forensic Benchmark Report

**Total Corpus:** 300 Documents (150 Authentic/Genuine, 150 Forged/Fraudulent across 3 partitions).  
**Datasets Evaluated:** 
1. **Shriram Dataset (Dataset 1):** 100 documents (`authentic/` & `forged/`)
2. **Sharun Dataset (Dataset 2):** 100 documents (`genuine/` & `fraud/` 001–050)
3. **Srihari Dataset (Dataset 3):** 100 documents (`genuine/` & `fraud/` 051–100)  
**Execution Date:** 2026-11-24 09:22:42  
**Total Pipeline Runtime:** 124.07 s (413.6 ms/doc)

---

## 1. Overall Performance Across All 3 Partitions (300 Documents)

### A. Operational Hard Rejection Cutoff ($T = 60.0$, HTTP 422 Block)
*Scores $\ge 60.0$ trigger an unconditional HTTP 422 block, preventing on-chain registration.*

| Corpus Subset | Sample Size (N) | Accuracy | Precision | Recall (TPR) | Specificity (TNR) | False Alarm Rate (FPR) | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Dataset 1: Shriram (`authentic` & `forged`)** | 100 | 90.00% | 100.00% | 80.00% | 100.00% | 0.00% | 88.89% | 1.0000 |
| **Dataset 2: Sharun (`genuine` & `fraud` 001–050)** | 100 | 89.00% | 100.00% | 78.00% | 100.00% | 0.00% | 87.64% | 1.0000 |
| **Dataset 3: Srihari (`genuine` & `fraud` 051–100)** | 100 | 89.00% | 100.00% | 78.00% | 100.00% | 0.00% | 87.64% | 1.0000 |
| **COMBINED MASTER CORPUS (All 300)** | **300** | **89.33%** | **100.00%** | **78.67%** | **100.00%** | **0.00%** | **88.06%** | **0.9795** |

#### Combined Confusion Matrix ($T = 60.0$, 300 Documents)
- **True Positives (TP):** 118 / 150 (Forged/Fraudulent documents rejected with HTTP 422)
- **False Positives (FP):** 0 / 150 (**0.00% False Alarms** — zero legitimate credentials falsely blocked)
- **True Negatives (TN):** 150 / 150 (**100.00% Specificity** — every authentic document cleared)
- **False Negatives (FN):** 32 / 150 (Subtle forgeries routed to administrative review queue)

---

### B. Administrative Review Interception Gate ($T = 15.0$)
*Scores $\ge 15.0$ are intercepted from automated issuance.*

| Corpus Subset | N | Interception Accuracy | Precision | Interception Recall | Specificity | False Alarm Rate | F1-Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Dataset 1: Shriram** | 100 | 100.00% | 100.00% | 100.00% | 100.00% | 0.00% | 100.00% |
| **Dataset 2: Sharun** | 100 | 89.00% | 100.00% | 78.00% | 100.00% | 0.00% | 87.64% |
| **Dataset 3: Srihari** | 100 | 89.00% | 100.00% | 78.00% | 100.00% | 0.00% | 87.64% |
| **COMBINED MASTER CORPUS** | **300** | **92.67%** | **100.00%** | **85.33%** | **100.00%** | **0.00%** | **92.09%** |

---

## 2. Per-Category Breakdown (All Categories Across 300 Files)

| Category | Dataset Source | Count | Mean ELA | Mean OCR | Mean $S_{\text{fraud}}$ | Blocked ($\ge 60$) | Review / Cleared |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Authentic Credential** | Shriram (Dataset 1) | 50 | 5.69 | 0.95 | 7.03 | 0 | 50 |
| **Compound Forgery** | Shriram (Dataset 1) | 10 | 52.98 | 0.95 | 80.0 | 10 | 0 |
| **Fictitious Institution** | Shriram (Dataset 1) | 10 | 5.72 | 0.95 | 17.87 | 0 | 10 |
| **Grade Discordance** | Shriram (Dataset 1) | 15 | 5.68 | 0.475 | 88.15 | 15 | 0 |
| **Raster Image Splice** | Shriram (Dataset 1) | 15 | 53.02 | 0.95 | 66.33 | 15 | 0 |
| **Sharun Altered CGPA** | Sharun (Dataset 2) | 23 | 2.23 | 0.427 | 81.1 | 23 | 0 |
| **Sharun Fake USN Identity** | Sharun (Dataset 2) | 11 | 2.23 | 0.95 | 11.1 | 0 | 11 |
| **Sharun Genuine Transcript** | Sharun (Dataset 2) | 50 | 2.23 | 0.95 | 1.1 | 0 | 50 |
| **Sharun Impossible CGPA (>10.0)** | Sharun (Dataset 2) | 16 | 2.23 | 0.427 | 91.1 | 16 | 0 |
| **Srihari Altered CGPA** | Srihari (Dataset 3) | 29 | 2.23 | 0.427 | 81.1 | 29 | 0 |
| **Srihari Fake USN Identity** | Srihari (Dataset 3) | 11 | 2.23 | 0.95 | 11.1 | 0 | 11 |
| **Srihari Genuine Transcript** | Srihari (Dataset 3) | 50 | 2.23 | 0.95 | 1.1 | 0 | 50 |
| **Srihari Impossible CGPA (>10.0)** | Srihari (Dataset 3) | 10 | 2.23 | 0.427 | 91.1 | 10 | 0 |

---

## 3. LaTeX Master Table for Research Paper

```latex
\begin{table}[htbp]
\centering
\caption{Multi-Corpus Empirical Forensic Evaluation (300 Documents Across 3 Partitions)}
\label{tab:ai_master_300}
\renewcommand{\arraystretch}{1.10}
\resizebox{0.98\columnwidth}{!}{%
\begin{tabular}{@{}lrrrrrr@{}}
\toprule
\textbf{Corpus Partition} &
\textbf{Samples} &
\textbf{Accuracy} &
\textbf{Precision} &
\textbf{Recall} &
\textbf{F1-Score} &
\textbf{ROC-AUC} \\
\midrule
Dataset 1: Shriram (Authentic / Forged)  & 100 & 90.0\% & 100.0\% & 80.0\% & 88.9\% & 1.000 \\
Dataset 2: Sharun (Genuine / Fraud)      & 100 & 89.0\% & 100.0\% & 78.0\% & 87.6\% & 1.000 \\
Dataset 3: Srihari (Genuine / Fraud)     & 100 & 89.0\% & 100.0\% & 78.0\% & 87.6\% & 1.000 \\
\midrule
\textbf{Combined Master Corpus}          & \textbf{300} & \textbf{89.3\%} & \textbf{100.0\%} & \textbf{78.7\%} & \textbf{88.1\%} & \textbf{0.979} \\
\bottomrule
\end{tabular}%
}
\end{table}
```

---

## 4. Exported Benchmark Visualizations

1. **Dedicated Confusion Matrices (2x2 Grid):** `fig_confusion_matrices.png`  
   - Master Confusion Matrix ($N=300$)
   - Dataset 1: Shriram ($N=100$)
   - Dataset 2: Sharun ($N=100$)
   - Dataset 3: Srihari ($N=100$)
   - Features complete cell semantics: True Negatives, False Alarms (0.0%), Review Queue, and Blocked (HTTP 422) with counts and percentages.

2. **Comprehensive Evaluation Master Dashboard (6-Panel):** `fig_master_benchmark_dashboard.png`  
   - Panel 1: Master Confusion Matrix
   - Panel 2: Multi-Corpus ROC Curves (Shriram, Sharun, Srihari, Combined)
   - Panel 3: Precision-Recall Trajectory
   - Panel 4: Operational Threshold Sensitivity ($T \in [0, 100]$)
   - Panel 5: Bimodal Score Probability Density Distribution
   - Panel 6: Per-Attack Class Hard Interception Rates

3. **Master ROC & Threshold Sensitivity:** `fig_roc_master_300.png`

