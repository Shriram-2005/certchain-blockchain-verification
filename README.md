# CertChain: Dual-Layer Forensic & Blockchain Certificate Verification System

**CertChain** is a full-stack academic and government credential generation and validation platform that pairs **pre-issuance AI document forensics** with **immutable Ethereum smart-contract anchoring**. Every uploaded document is screened for tampering *before* any blockchain transaction is broadcast, eliminating the garbage-in, garbage-out vulnerability of conventional blockchain registries.

---

## 🎯 The Problem

1. **Rampant Forgery:** Modern image and PDF editors make altering grades, recipient names, or institutions trivial.
2. **Garbage-In, Garbage-Out on Ledgers:** Conventional blockchain credentialing systems anchor hashes without inspecting the source document—permanently immortalizing forgeries if an edited scan is submitted.
3. **Slow, Costly Verification:** Manual registrar checks take 2–5 working days and often incur per-query fees, while centralized databases remain vulnerable to insider tampering and single points of failure.

---

## 💡 The CertChain Solution

CertChain enforces a **Dual-Layer Security Pipeline**:

1. **Layer 1 — Pre-Issuance Forensic Gate (`ai-service/`):**
   Every submission is scored across four independent signals on a `0–100` scale:
   - **Error Level Analysis ($S_{\text{ELA}} \le 65$):** Detects localized JPEG re-compression anomalies across rendered PDF pages (150 DPI via PyMuPDF) and raster scans using OpenCV and NumPy.
   - **Semantic & Institutional NLP ($S_{\text{NLP}} \le 35$):** Validates institution accreditation (`known_institutions.json`), graduation year bounds, and degree-to-institution consistency using fuzzy matching (`difflib`) and regex rules.
   - **OCR Token Concordance ($S_{\text{OCR}} \le 25$):** Extracts native PDF text (PyMuPDF) or scanned text (Tesseract OCR) and measures word overlap against submitted form metadata.
   - **Numeric Grade Mismatch ($S_{\text{grade}} \in \{0, 55\}$):** Verifies that the claimed CGPA/grade is present in the extracted document numbers.
   - **Decision Gate:** Submissions scoring **$S_{\text{fraud}} \ge 60.0$** (`REJECT`) are unconditionally blocked with **HTTP 422** and consume **0 gas**. Scores `< 15.0` are labeled `APPROVE`, and `15.0–59.9` are flagged `REVIEW`.

2. **Layer 2 — On-Chain Anchoring & Zero-Gas Public Verification (`blockchain/` & `certchain/`):**
   - Computes `H_cert = Keccak-256(UTF8(JSON(M)))` over canonical credential metadata.
   - Anchors the record on Ethereum Sepolia via `CertificateRegistry.sol` with role-based `onlyIssuer` access control, a three-state lifecycle (`ACTIVE`, `REVOKED`, `SUSPENDED`), and an append-only on-chain `AuditLog`.
   - Generates a two-page A4 landscape PDF (`pdf-lib`) with an embedded QR code (`qrcode`) and Source Document Exhibit A, uploads it to Supabase Storage, and emails it to the candidate via Nodemailer (Gmail SMTP) with Resend fallback.
   - Public verifiers query `/verify` or `GET /api/verify?certId=...` using a wallet-free, read-only `eth_call` (`0 gas`).

---

## 🏗️ Repository Structure & Tech Stack

```text
Prototype/
├── ai-service/               # Python Flask 3.0 forensic microservice (port 5000)
│   ├── app.py                # Composite fraud scorer & /validate endpoint
│   ├── ela.py                # Error Level Analysis (OpenCV, NumPy, PyMuPDF)
│   ├── ocr.py                # Text extraction & CGPA regex (PyMuPDF, Tesseract)
│   ├── nlp_check.py          # Institution & degree consistency checks
│   └── known_institutions.json
├── blockchain/               # Solidity 0.8.20 + Hardhat smart contract & benchmarks
│   ├── contracts/CertificateRegistry.sol
│   ├── scripts/              # Deploy, Sepolia verification, gas & latency benchmarks
│   └── test/                 # Hardhat unit tests
├── certchain/                # Next.js 16 (App Router), React 19, Tailwind CSS v4
│   ├── app/api/certificates/ # Single-request forensic gate + Sepolia mint + PDF + Email
│   ├── app/api/verify/       # Public zero-gas verification endpoint
│   ├── app/issuer/           # Authenticated issuer dashboard & issuance form
│   ├── app/verify/           # Public QR/ID verification portal
│   └── lib/                  # ethers.js v6, pdf-lib, Supabase, Nodemailer/Resend
└── benchmark-evaluation/     # 300-document multi-corpus forensic evaluation suite
    ├── data/                 # authentic/, forged/, genuine/, fraud/ (300 documents)
    ├── evaluate_all.py       # Full benchmark runner across Shriram, Sharun & Srihari sets
    ├── generate_matrix_plots.py # Confusion matrices & 6-panel master dashboard
    ├── fig_confusion_matrices.png
    ├── fig_master_benchmark_dashboard.png
    └── benchmark_report_combined.md
```

---

## 📊 Empirical Evaluation Results

### 1. Multi-Corpus Forensic Benchmark (300 Documents)
Evaluated across three balanced 100-document partitions (**Shriram**: 50 authentic / 50 forged across 4 attack vectors; **Sharun**: 50 genuine / 50 fraud `001–050`; **Srihari**: 50 genuine / 50 fraud `051–100`):

| Corpus Partition | Samples ($N$) | Accuracy | Precision | Recall (TPR) | Specificity (TNR) | FPR | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Dataset 1: Shriram** ($T = 60.0$) | 100 | 90.00% | 100.00% | 80.00% | 100.00% | 0.00% | 88.89% | 1.0000 |
| **Dataset 2: Sharun** ($T = 60.0$) | 100 | 89.00% | 100.00% | 78.00% | 100.00% | 0.00% | 87.64% | 1.0000 |
| **Dataset 3: Srihari** ($T = 60.0$) | 100 | 89.00% | 100.00% | 78.00% | 100.00% | 0.00% | 87.64% | 1.0000 |
| **Combined Master** ($T = 60.0$) | **300** | **89.33%** | **100.00%** | **78.67%** | **100.00%** | **0.00%** | **88.06%** | **0.9795** |
| **Review Gate** ($T = 15.0$) | **300** | **92.67%** | **100.00%** | **85.33%** | **100.00%** | **0.00%** | **92.09%** | — |

### 2. Smart Contract Deployment, Gas & Latency (Ethereum Sepolia)
- **Deployed Contract:** [`0xfbE80a8e42a9c141f615A82EFf3c1403Ce4f5E95`](https://sepolia.etherscan.io/address/0xfbE80a8e42a9c141f615A82EFf3c1403Ce4f5E95) (Sepolia Testnet, Solidity `0.8.20`, optimizer `200` runs)
- **Web-Form Issuance Gas:** `1,476,727` – `1,476,919` gas on Sepolia (`438,602` gas on local Hardhat)
- **Public Verification (`getCertificate`):** **0 gas** (`eth_call` in **0.21 s** direct RPC; **1.52 s** median end-to-end via `/api/verify`)
- **Keccak-256 Avalanche Effect:** Single-character metadata mutations flipped **126**, **132**, and **129** of 256 bits (**49.2%–51.5%** divergence)

---

## 🚀 How to Run Locally

### Prerequisites
- **Node.js** v20+
- **Python** 3.10+
- **Tesseract-OCR** installed and available on `PATH`
- **Supabase** project (PostgreSQL + Storage bucket `certificates`)
- **Alchemy** Sepolia RPC key & funded Sepolia issuer key (or local Hardhat node)

### Step 1: Start the Local Blockchain (Optional for Local Dev)
```bash
cd blockchain
npm install
npx hardhat node
```

### Step 2: Start the AI Forensic Microservice
```bash
cd ai-service
pip install -r requirements.txt
python app.py
```
*Runs on `http://localhost:5000` (`AI_SERVICE_URL`).*

### Step 3: Start the Next.js Web Application
```bash
cd certchain
npm install
# Configure .env.local with Supabase, Alchemy, ISSUER_PRIVATE_KEY, AI_SERVICE_URL, and SMTP/Resend keys
npm run dev
```
*Application runs at `http://localhost:3000`.*

### Step 4: Run the 300-Document Forensic Benchmark (Optional)
```bash
python benchmark-evaluation/evaluate_all.py
python benchmark-evaluation/generate_matrix_plots.py
```

---

## 👥 Team & Guidance

- **Project Guide:** Ms. Chinmayi G.V, Assistant Professor, PSCS, Presidency University
- **Shri Ram A U** (`20231CSE0602`)
- **Srihari H** (`20231CSE0653`)
- **Sharun Karthik K** (`20231CSE0734`)

*Presidency School of Computer Science and Engineering, Presidency University, Bengaluru*
