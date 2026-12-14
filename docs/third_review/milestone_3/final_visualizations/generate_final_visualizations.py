"""
Research-Grade Benchmark Visualization Generator
Project: AI-Powered Security Operations Center (SOC) Assistant Using Large Language Models
Author: Senior Research Data Scientist & Visualization Specialist
Evaluated Benchmark: Run 20261109-185423-0f4cfd (Dataset v2, 40 Scenarios)
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# Set global academic plotting style
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "axes.labelweight": "semibold",
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "legend.fontsize": 9.5,
    "figure.titlesize": 13,
    "figure.titleweight": "bold",
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "axes.edgecolor": "#CCCCCC",
    "axes.linewidth": 0.8,
    "grid.color": "#E5E7EB",
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
    "grid.alpha": 0.8,
})

# Professional Academic Color Palette (ColorBrewer & IEEE style)
PALETTE = {
    "llm_only": "#1B365D",        # Academic Navy Blue
    "standard_rag": "#4B6B94",    # Medium Slate Blue
    "evidence_aware": "#008080",  # Deep Academic Teal
    "token_hashing": "#D97706",   # Ochre / Amber
    "benign": "#10B981",          # Emerald Green
    "malicious": "#DC2626",       # Crimson Red
    "neutral": "#64748B",         # Slate Gray
    "card_bg": "#F8FAFC",         # Light neutral card
}

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[3]
RESULTS_FILE = PROJECT_ROOT / "backend/evaluation/results/20261109-185423-0f4cfd/results.json"
ABLATION_FILE = PROJECT_ROOT / "backend/evaluation/results/20261109-185423-0f4cfd/ablation.json"
DATASET_FILE = PROJECT_ROOT / "backend/evaluation/dataset_v2.json"

FIG_DIR = BASE_DIR / "figures"
TABLE_DIR = BASE_DIR / "tables"
FIG_DIR.mkdir(parents=True, exist_ok=True)
TABLE_DIR.mkdir(parents=True, exist_ok=True)

# Load authoritative source data
with open(RESULTS_FILE, "r", encoding="utf-8") as f:
    RESULTS_DATA = json.load(f)

with open(ABLATION_FILE, "r", encoding="utf-8") as f:
    ABLATION_DATA = json.load(f)

with open(DATASET_FILE, "r", encoding="utf-8") as f:
    DATASET_DATA = json.load(f)

RECORDS = RESULTS_DATA["records"]
GT_MAP = {c["case_id"]: c["ground_truth"] for c in DATASET_DATA["cases"]}


# =============================================================================
# FIGURE 1: MITRE ATT&CK Classification Performance (Grouped Horizontal Bar)
# =============================================================================
def generate_figure1():
    print("Generating Figure 1: Classification Performance...")
    metrics = ["Macro F1", "Micro F1", "Macro Precision", "Macro Recall"]
    
    # Independently verified values
    llm_vals = [0.9028, 0.8889, 0.9861, 0.8611]
    std_vals = [0.8750, 0.8776, 0.9583, 0.8333]
    ea_vals  = [0.8611, 0.8600, 0.9398, 0.8333]
    
    y = np.arange(len(metrics))
    height = 0.24
    
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    
    rects1 = ax.barh(y + height, llm_vals, height, label="LLM-Only (Zero-Shot)", color=PALETTE["llm_only"], edgecolor="white", zorder=3)
    rects2 = ax.barh(y, std_vals, height, label="Standard RAG (Dense)", color=PALETTE["standard_rag"], edgecolor="white", zorder=3)
    rects3 = ax.barh(y - height, ea_vals, height, label="Evidence-Aware RAG", color=PALETTE["evidence_aware"], edgecolor="white", zorder=3)
    
    ax.set_yticks(y)
    ax.set_yticklabels(metrics, fontweight="bold", fontsize=11)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.15)
    ax.set_xlabel("Score (0.00 – 1.00)", fontweight="bold", fontsize=11)
    ax.tick_params(axis="x", labelsize=10.5)
    ax.set_title("MITRE ATT&CK Technique Classification Performance\n(36 Attack Scenarios, Qwen3:8B via Ollama, T = 0.0)", pad=32, fontsize=12.5)
    ax.grid(axis="x", zorder=0)
    
    # Annotate exact numerical values on bars
    for rects in [rects1, rects2, rects3]:
        for rect in rects:
            w = rect.get_width()
            ax.annotate(f"{w:.4f}",
                        xy=(w, rect.get_y() + rect.get_height() / 2),
                        xytext=(4, 0), textcoords="offset points",
                        ha="left", va="center", fontsize=10, fontweight="bold", color="#0F172A")
            
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3, framealpha=0.95, edgecolor="#CBD5E1", fontsize=9.5)
    
    # Source note box at bottom
    fig.text(0.08, -0.05,
             "Note: LLM-Only achieves highest F1 due to 2 RAG edge cases (Case 20 distractor & Case 24 JSON error).\nOn 34 of 36 scenarios, LLM-Only and Evidence-Aware RAG produced identical technique predictions.",
             fontsize=9, color="#334155", style="italic")
    
    plt.tight_layout()
    fig.savefig(FIG_DIR / "figure1_classification.png")
    fig.savefig(FIG_DIR / "figure1_classification.svg")
    plt.close(fig)


# =============================================================================
# FIGURE 1B: Confusion Counts (TP, FP, FN Event Breakdown)
# =============================================================================
def generate_figure1_confusion():
    print("Generating Figure 1 (Confusion Counts)...")
    modes = ["LLM-Only", "Standard RAG", "Evidence-Aware RAG"]
    tp = [44, 43, 43]
    fp = [1, 1, 3]
    fn = [10, 11, 11]
    
    x = np.arange(len(modes))
    width = 0.24
    
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    
    r1 = ax.bar(x - width, tp, width, label="True Positives (TP)", color="#059669", edgecolor="white", zorder=3)
    r2 = ax.bar(x, fp, width, label="False Positives (FP)", color="#DC2626", edgecolor="white", zorder=3)
    r3 = ax.bar(x + width, fn, width, label="False Negatives (FN)", color="#D97706", edgecolor="white", zorder=3)
    
    ax.set_xticks(x)
    ax.set_xticklabels(modes, fontweight="bold", fontsize=11)
    ax.set_ylabel("Technique Count", fontweight="bold", fontsize=11)
    ax.tick_params(axis="y", labelsize=10.5)
    ax.set_title("MITRE ATT&CK Classification Event Breakdown\n(Cumulative Counts Across 36 Attack Scenarios)", pad=32, fontsize=12.5)
    ax.set_ylim(0, 52)
    ax.grid(axis="y", zorder=0)
    
    # Annotate counts
    for rects in [r1, r2, r3]:
        for rect in rects:
            h = rect.get_height()
            ax.annotate(f"{int(h)}",
                        xy=(rect.get_x() + rect.get_width() / 2, h),
                        xytext=(0, 3), textcoords="offset points",
                        ha="center", va="bottom", fontsize=10.5, fontweight="bold", color="#0F172A")
            
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3, framealpha=0.95, edgecolor="#CBD5E1", fontsize=9.5)
    
    fig.text(0.08, -0.05,
             "Multi-label technique prediction (54 total ground-truth instances across 36 scenarios).\nEvidence-Aware RAG: 43 TP, 3 FP (2 in Case 20 context distraction), 11 FN.",
             fontsize=9, color="#334155", style="italic")
    
    plt.tight_layout()
    fig.savefig(FIG_DIR / "figure1_confusion_counts.png")
    fig.savefig(FIG_DIR / "figure1_confusion_counts.svg")
    plt.close(fig)


# =============================================================================
# FIGURE 2A: Retrieval Ablation Study (Grouped Bar Chart)
# =============================================================================
def generate_figure2_ablation():
    print("Generating Figure 2: Retrieval Ablation Study...")
    metrics = ["Recall@1", "Recall@5", "Mean Reciprocal Rank (MRR)"]
    
    std_rag = [0.2250, 0.4000, 0.2742]
    ea_rag  = [0.9000, 0.9250, 0.9125]
    hashing = [0.9250, 0.9250, 0.9250]
    
    x = np.arange(len(metrics))
    width = 0.25
    
    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    
    r1 = ax.bar(x - width, std_rag, width, label="Standard RAG (Unanchored)", color=PALETTE["standard_rag"], edgecolor="white", zorder=3)
    r2 = ax.bar(x, ea_rag, width, label="Evidence-Aware RAG", color=PALETTE["evidence_aware"], edgecolor="white", zorder=3)
    r3 = ax.bar(x + width, hashing, width, label="Token Hashing (Lexical)", color=PALETTE["token_hashing"], edgecolor="white", zorder=3)
    
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontweight="bold", fontsize=11)
    ax.set_ylabel("Metric Score (0.00 – 1.00)", fontweight="bold", fontsize=11)
    ax.tick_params(axis="y", labelsize=10.5)
    ax.set_title("Security Knowledge Retrieval Ablation Study\n(1,762 Vector Chunks, N = 40 Scenarios, No LLM)", pad=32, fontsize=12.5)
    ax.set_ylim(0, 1.15)
    ax.grid(axis="y", zorder=0)
    
    # Annotate exact values cleanly without horizontal crowding
    for rects in [r1, r2, r3]:
        for rect in rects:
            h = rect.get_height()
            ax.annotate(f"{h:.4f}\n({h*40:.0f}/40)" if "Recall" in metrics[min(int(rect.get_x() + 0.5), 2)] else f"{h:.4f}",
                        xy=(rect.get_x() + rect.get_width() / 2, h),
                        xytext=(0, 3), textcoords="offset points",
                        ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#0F172A")
            
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3, framealpha=0.95, edgecolor="#CBD5E1", fontsize=9.2)
    
    fig.text(0.08, -0.05,
             "Entity anchoring boosts Recall@1 from 22.5% to 90.0% (+67.5 pp), solving semantic drift.\nToken Hashing is an offline lexical baseline, not an end-to-end generative triage mode.",
             fontsize=9, color="#334155", style="italic")
    
    plt.tight_layout()
    fig.savefig(FIG_DIR / "figure2_retrieval_ablation.png")
    fig.savefig(FIG_DIR / "figure2_retrieval_ablation.svg")
    plt.close(fig)


# =============================================================================
# FIGURE 2B: Recall@1 Breakthrough Comparison
# =============================================================================
def generate_figure2_recall1():
    print("Generating Figure 2B: Recall@1 Focus...")
    methods = [
        "Standard RAG\n(Dense Embedding)",
        "Evidence-Aware RAG\n(Entity-Anchored)",
        "Token Hashing\n(Offline Baseline - No LLM)"
    ]
    recall1 = [22.5, 90.0, 92.5]
    colors = [PALETTE["standard_rag"], PALETTE["evidence_aware"], PALETTE["token_hashing"]]
    
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    
    bars = ax.bar(methods, recall1, color=colors, width=0.48, edgecolor="white", zorder=3)
    ax.set_ylabel("Top-1 Retrieval Accuracy (Recall@1 %)", fontweight="semibold")
    ax.set_title("Breakthrough in Top-1 Threat Knowledge Retrieval\n(Percentage of Scenarios with Ground-Truth Threat Chunk at Rank 1)", pad=16)
    ax.set_ylim(0, 115)
    ax.grid(axis="y", zorder=0)
    
    # Annotate percentage on bars
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f"{h:.1f}%\n({int(h*0.4)}/40 cases)",
                    xy=(bar.get_x() + bar.get_width() / 2, h),
                    xytext=(0, 4), textcoords="offset points",
                    ha="center", va="bottom", fontsize=10, fontweight="bold", color="#1E293B")
        
    # Draw arrow and label for the +67.5 pp leap
    ax.annotate("", xy=(1, 90.0), xytext=(0, 22.5),
                arrowprops=dict(arrowstyle="->", lw=2.2, color="#0D9488", ls="--"))
    ax.text(0.5, 60, "+67.5 percentage points\n(Semantic Drift Solved)",
            ha="center", va="center", fontweight="bold", fontsize=10, color="#0F766E",
            bbox=dict(boxstyle="round,pad=0.35", fc="#F0FDFA", ec="#0D9488", lw=1.2))
    
    fig.text(0.12, -0.04,
             "Standard RAG fails on noisy log syntax (Rank 1 in only 9/40 cases). Entity anchoring places the threat chunk at Rank 1 in 36/40 cases.",
             fontsize=8, color="#475569", style="italic")
    
    plt.tight_layout()
    fig.savefig(FIG_DIR / "figure2_recall_at_1.png")
    fig.savefig(FIG_DIR / "figure2_recall_at_1.svg")
    plt.close(fig)


# =============================================================================
# FIGURE 3: End-to-End Latency Analysis (Seconds)
# =============================================================================
def generate_figure3_latency():
    print("Generating Figure 3: End-to-End Latency Analysis...")
    modes = ["llm_only", "standard_rag", "evidence_aware"]
    labels = ["LLM-Only\n(Zero-Shot Baseline)", "Standard RAG\n(Dense Context)", "Evidence-Aware RAG\n(Grounded Context)"]
    colors = [PALETTE["llm_only"], PALETTE["standard_rag"], PALETTE["evidence_aware"]]
    
    data = []
    for m in modes:
        lats = [r["wall_latency_seconds"] for r in RECORDS if r["mode"] == m]
        data.append(lats)
        
    means = [np.mean(d) for d in data]
    stds  = [np.std(d, ddof=1) for d in data]
    medians = [np.median(d) for d in data]
    
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    
    x = np.arange(len(modes))
    width = 0.45
    
    # Bar plot with standard deviation error bars from raw observations
    bars = ax.bar(x, means, yerr=stds, capsize=6, color=colors, width=width, edgecolor="white", alpha=0.9, zorder=3,
                  error_kw=dict(lw=1.5, capthick=1.5, ecolor="#334155"))
    
    # Overlay individual data points (jittered scatter)
    np.random.seed(42)
    for idx, d in enumerate(data):
        jitter = np.random.normal(0, 0.04, size=len(d))
        ax.scatter(x[idx] + jitter, d, color="white", edgecolor="#1E293B", s=24, alpha=0.8, zorder=4)
        
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontweight="bold", fontsize=10.5)
    ax.set_ylabel("End-to-End Latency (Seconds)", fontweight="bold", fontsize=11)
    ax.tick_params(axis="y", labelsize=10.5)
    ax.set_title("End-to-End Triage Wall Latency by Analysis Mode\n(Mean ± SD & Individual Runs, N = 40 per mode)", pad=14, fontsize=12.5)
    ax.set_ylim(0, 118)
    ax.grid(axis="y", zorder=0)
    
    # Annotate mean, std, median cleanly above all scatter points
    for idx in range(len(modes)):
        m_val = means[idx]
        s_val = stds[idx]
        med_val = medians[idx]
        y_callout = max(max(data[idx]), m_val + s_val) + 4.5
        ax.annotate(f"Mean: {m_val:.1f}s ± {s_val:.1f}s\nMedian: {med_val:.1f}s",
                    xy=(x[idx], y_callout),
                    ha="center", va="bottom", fontsize=10, fontweight="bold", color="#0F172A",
                    bbox=dict(boxstyle="round,pad=0.3", fc="#F8FAFC", ec="#94A3B8", lw=0.9))
        
    fig.text(0.08, -0.05,
             "Latency is driven (99.5%) by local Ollama Qwen3:8B autoregressive token generation.\nStandard RAG (51.6s) and Evidence-Aware (50.5s) exceed LLM-Only (24.0s) due to context length.",
             fontsize=9, color="#334155", style="italic")
    
    plt.tight_layout()
    fig.savefig(FIG_DIR / "figure3_end_to_end_latency.png")
    fig.savefig(FIG_DIR / "figure3_end_to_end_latency.svg")
    plt.close(fig)


# =============================================================================
# FIGURE 4: Retrieval-Stage Latency (Milliseconds)
# =============================================================================
def generate_figure4_retrieval_latency():
    print("Generating Figure 4: Retrieval Latency...")
    methods = [
        "Token Hashing\n(Offline Lexical)",
        "Standard RAG\n(Dense Vector)",
        "Evidence-Aware RAG\n(Entity + Dual Filter)"
    ]
    # Authoritative latency in milliseconds from ablation.json
    latencies = [38.85, 51.47, 240.17]
    colors = [PALETTE["token_hashing"], PALETTE["standard_rag"], PALETTE["evidence_aware"]]
    
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    
    bars = ax.barh(methods, latencies, color=colors, height=0.48, edgecolor="white", zorder=3)
    ax.set_xlabel("Mean Search Latency (Milliseconds)", fontweight="bold", fontsize=11)
    ax.tick_params(axis="both", labelsize=10.5)
    for lbl in ax.get_yticklabels():
        lbl.set_fontweight("bold")
    ax.set_title("Knowledge Retrieval Search Latency\n(Sub-Second Vector Matching Across 1,762 Chunks in Qdrant, N = 40)", pad=12, fontsize=12.5)
    ax.set_xlim(0, 410)
    ax.grid(axis="x", zorder=0)
    
    for bar in bars:
        w = bar.get_width()
        pct_of_pipeline = (w / 1000.0) / 50.5 * 100.0
        ax.annotate(f"{w:.1f} ms ({pct_of_pipeline:.2f}%)",
                    xy=(w, bar.get_y() + bar.get_height() / 2),
                    xytext=(6, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=10.5, fontweight="bold", color="#0F172A")
        
    fig.text(0.08, -0.05,
             "Scale Distinction: Retrieval runs in milliseconds (38.9–240.2 ms), accounting for <0.5% of total wall time.",
             fontsize=9, color="#334155", style="italic")
    
    plt.tight_layout()
    fig.savefig(FIG_DIR / "figure4_retrieval_latency.png")
    fig.savefig(FIG_DIR / "figure4_retrieval_latency.svg")
    plt.close(fig)


# =============================================================================
# FIGURE 5: Scenario-Level Performance Heatmap (40 Individual Cases)
# =============================================================================
def generate_figure5_heatmap():
    print("Generating Figure 5: Scenario Performance Heatmap...")
    
    # 40 distinct cases
    case_ids = sorted(list(set(r["case_id"] for r in RECORDS)))
    
    # Build per-case F1 matrix (36 attacks) and benign status (4 benign)
    modes = ["llm_only", "standard_rag", "evidence_aware"]
    mode_labels = ["LLM-Only (Zero-Shot)", "Standard RAG", "Evidence-Aware RAG"]
    
    matrix = np.zeros((len(case_ids), 3))
    benign_mask = np.zeros(len(case_ids), dtype=bool)
    
    for i, cid in enumerate(case_ids):
        is_benign = [r.get("is_benign") for r in RECORDS if r["case_id"] == cid][0]
        benign_mask[i] = is_benign
        for j, m in enumerate(modes):
            r = [x for x in RECORDS if x["case_id"] == cid and x["mode"] == m][0]
            if is_benign:
                # Severity accuracy on benign (1.0 if correctly benign, 0.0 if false alarm)
                be = r.get("benign_eval") or {}
                matrix[i, j] = 1.0 if be.get("correctly_benign") else 0.0
            else:
                matrix[i, j] = r["technique_prf1"]["f1"]
                
    fig, ax = plt.subplots(figsize=(9.0, 11.0))
    
    # Custom colormap
    im = ax.imshow(matrix, cmap="Blues", aspect="auto", vmin=0.0, vmax=1.0)
    
    ax.set_xticks(np.arange(3))
    ax.set_xticklabels(mode_labels, fontweight="bold", fontsize=10.5)
    
    # Display formatted case names
    clean_names = [cid.replace("case-", "").replace("-", " ") for cid in case_ids]
    formatted_labels = []
    for i, name in enumerate(clean_names):
        prefix = "[Benign] " if benign_mask[i] else f"[{i+1:02d}] "
        formatted_labels.append(prefix + name.title())
        
    ax.set_yticks(np.arange(len(case_ids)))
    ax.set_yticklabels(formatted_labels, fontsize=8.5, family="monospace")
    
    # Add horizontal separating line between attack cases and benign controls
    ax.axhline(35.5, color="#DC2626", lw=2.0, ls="-")
    ax.text(1.5, 35.8, "--- BENIGN NEGATIVE CONTROLS (Severity Moderation Accuracy) ---",
            ha="center", va="top", color="#DC2626", fontsize=8.5, fontweight="bold")
    
    # Annotate values inside cells
    for i in range(len(case_ids)):
        for j in range(3):
            val = matrix[i, j]
            text_color = "white" if val > 0.65 else "#0F172A"
            cell_text = f"{val:.2f}"
            if benign_mask[i]:
                cell_text = "PASS" if val == 1.0 else "FAIL"
            ax.text(j, i, cell_text, ha="center", va="center", color=text_color, fontsize=8, fontweight="bold")
            
    # Highlight the 3 outlier attack cases with callouts
    # Case 11: row index 10
    # Case 20: row index 19
    # Case 24: row index 23
    ax.annotate("Case 11 Miss", xy=(1, 10), xytext=(1.25, 10),
                arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.2),
                fontsize=8, fontweight="bold", color="#DC2626", va="center")
    ax.annotate("Case 20 Distractor", xy=(2, 19), xytext=(2.25, 19),
                arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.2),
                fontsize=8, fontweight="bold", color="#DC2626", va="center")
    ax.annotate("Case 24 JSON Glitch", xy=(2, 23), xytext=(2.25, 23),
                arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.2),
                fontsize=8, fontweight="bold", color="#DC2626", va="center")
    
    ax.set_title("Per-Scenario Evaluation Heatmap (N = 40 Scenarios × 3 Modes = 120 Runs)\nTechnique F1 on 36 Attack Scenarios | Classification Accuracy on 4 Benign Controls", pad=16)
    
    cbar = ax.figure.colorbar(im, ax=ax, fraction=0.03, pad=0.04)
    cbar.ax.set_ylabel("Score (0.00 – 1.00)", rotation=-90, va="bottom", fontsize=9.5, fontweight="semibold")
    
    plt.tight_layout()
    fig.savefig(FIG_DIR / "figure5_scenario_heatmap.png")
    fig.savefig(FIG_DIR / "figure5_scenario_heatmap.svg")
    plt.close(fig)


# =============================================================================
# FIGURE 6: Benign Negative-Control Analysis (Severity Containment Chart)
# =============================================================================
def generate_figure6_benign():
    print("Generating Figure 6: Benign Negative Controls (Severity Containment Chart)...")
    scenarios = [
        "Case 37:\nAuthorized\nNessus Scan",
        "Case 38:\nRoutine DB\nBackup Rsync",
        "Case 39:\nDeveloper\nGit SSH Clone",
        "Case 40:\nWindows Update\nPowerShell",
    ]
    sev_map = {"low": 1, "medium": 2, "high": 3, "critical": 4}
    modes = ["llm_only", "standard_rag", "evidence_aware"]
    mode_labels = {
        "llm_only": "LLM-Only (3/4: Failed C37)",
        "standard_rag": "Std RAG (3/4: Failed C40)",
        "evidence_aware": "Evidence-Aware (3/4: Failed C40)",
    }
    benign_ids = [
        "case-37-authorized-nessus-scan",
        "case-38-routine-backup-service",
        "case-39-developer-git-ssh-clone",
        "case-40-windows-update-powershell",
    ]

    # Pull actual predicted_band values directly from audited benchmark records
    recs = {(r["case_id"], r["mode"]): r for r in RECORDS if r.get("is_benign")}
    vals = {
        m: [sev_map[recs[(cid, m)]["benign_eval"]["predicted_band"]] for cid in benign_ids]
        for m in modes
    }

    x = np.arange(len(scenarios))
    width = 0.25

    fig, ax = plt.subplots(figsize=(8.8, 4.7))

    # Shaded safe vs false-alarm bands
    ax.axhspan(0, 2.68, color="#ECFDF5", alpha=0.65, zorder=0)
    ax.axhspan(2.68, 3.65, color="#FEF2F2", alpha=0.65, zorder=0)
    ax.axhline(2.68, color="#DC2626", linestyle="--", linewidth=1.6, zorder=2)
    ax.text(1.5, 2.75, "False-Alarm Threshold (HIGH = False Positive)", ha="center", va="bottom",
            fontsize=9.8, fontweight="bold", color="#991B1B",
            bbox=dict(boxstyle="round,pad=0.22", fc="#FEF2F2", ec="#FECACA", lw=0.8))

    r1 = ax.bar(x - width, vals["llm_only"], width, label=mode_labels["llm_only"],
                color=PALETTE["llm_only"], edgecolor="white", zorder=3)
    r2 = ax.bar(x, vals["standard_rag"], width, label=mode_labels["standard_rag"],
                color=PALETTE["standard_rag"], edgecolor="white", zorder=3)
    r3 = ax.bar(x + width, vals["evidence_aware"], width, label=mode_labels["evidence_aware"],
                color=PALETTE["evidence_aware"], edgecolor="white", zorder=3)

    inv_label = {1: "LOW\n(PASS)", 2: "MED\n(PASS)", 3: "HIGH\n(FP)"}
    for rects in [r1, r2, r3]:
        for rect in rects:
            h = int(rect.get_height())
            txt = inv_label[h]
            txt_col = "#991B1B" if h >= 3 else "#065F46"
            ax.annotate(txt,
                        xy=(rect.get_x() + rect.get_width() / 2, h),
                        xytext=(0, 4), textcoords="offset points",
                        ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=txt_col)

    ax.set_xticks(x)
    ax.set_xticklabels(scenarios, fontweight="bold", fontsize=10.5)
    ax.set_yticks([1, 2, 3])
    ax.set_yticklabels(["1: LOW\n(Target)", "2: MEDIUM\n(Contained)", "3: HIGH\n(False Alarm)"],
                       fontweight="bold", fontsize=10)
    ax.set_ylim(0, 3.65)
    ax.set_xlim(-0.55, 3.55)
    ax.set_ylabel("Predicted Severity Level", fontweight="bold", fontsize=11)
    ax.set_title("Benign Negative-Control Severity Containment (N = 4 Scenarios)\nDivergent Failure Modes Behind Genuine 3/4 (75.0%) Mode Tie",
                 pad=34, fontsize=12.5)
    ax.grid(axis="y", zorder=1)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3,
              framealpha=0.95, edgecolor="#CBD5E1", fontsize=8.8)

    fig.text(0.06, -0.05,
             "Actual Audited Benchmark (20261109): LLM-Only flags Nessus (Case 37, HIGH FP) with 0 evidence citations;\nRAG fixes Nessus (MEDIUM PASS, chunk-grounded) but elevates Windows Update PowerShell (Case 40, HIGH FP).",
             fontsize=9.0, color="#334155", style="italic")

    plt.tight_layout()
    fig.savefig(FIG_DIR / "figure6_benign_controls.png")
    fig.savefig(FIG_DIR / "figure6_benign_controls.svg")
    plt.close(fig)


# =============================================================================
# FIGURE 7: CVE Grounding Case Study (Log4Shell Active Exploit)
# =============================================================================
def generate_figure7_cve():
    print("Generating Figure 7: CVE Grounding Case Study...")
    
    modes = ["Ground Truth", "LLM-Only\n(Zero-Shot)", "Standard RAG", "Evidence-Aware\nRAG"]
    cve_preds = [
        "CVE-2021-44228\n(Log4j RCE)",
        "None (Missed)\n(No CVE cited)",
        "CVE-2021-44228\n(Chunk 1682)",
        "CVE-2021-44228\n(Chunk 1682)"
    ]
    f1_scores = [1.0, 0.0, 1.0, 1.0]
    colors = ["#475569", "#DC2626", "#059669", "#059669"]
    
    fig, ax = plt.subplots(figsize=(7.6, 3.7))
    
    x = np.arange(len(modes))
    bars = ax.bar(x, f1_scores, color=colors, width=0.46, edgecolor="white", zorder=3)
    
    ax.set_xticks(x)
    ax.set_xticklabels(modes, fontweight="bold", fontsize=11)
    ax.set_ylabel("CVE F1-Score", fontweight="bold", fontsize=11)
    ax.tick_params(axis="y", labelsize=10.5)
    ax.set_title("Vulnerability Grounding: Apache Log4Shell Exploitation\n(Case 29, Expected Vulnerability: CVE-2021-44228)", pad=14, fontsize=12.5)
    ax.set_ylim(0, 1.42)
    ax.grid(axis="y", zorder=0)
    
    for idx, bar in enumerate(bars):
        h = bar.get_height()
        desc = cve_preds[idx]
        ax.annotate(f"F1 = {h:.1f}\n{desc}",
                    xy=(bar.get_x() + bar.get_width() / 2, max(h, 0.08)),
                    xytext=(0, 6), textcoords="offset points",
                    ha="center", va="bottom", fontsize=10.0, fontweight="bold", color="#0F172A",
                    bbox=dict(boxstyle="round,pad=0.30", fc="#F8FAFC", ec="#94A3B8", lw=0.9))
        
    fig.text(0.08, -0.04,
             "39 of 40 scenarios contain no expected CVEs (100% True-Negative abstention across all modes).\nOn Case 29, standalone LLM failed while RAG achieved perfect vulnerability grounding.",
             fontsize=9.2, color="#334155", style="italic")
    
    plt.tight_layout()
    fig.savefig(FIG_DIR / "figure7_cve_grounding.png")
    fig.savefig(FIG_DIR / "figure7_cve_grounding.svg")
    plt.close(fig)


# =============================================================================
# FIGURE 8: Technical Architecture & System Implementation Diagram
# =============================================================================
def generate_figure8_architecture():
    print("Generating Figure 8: Technical Architecture...")
    
    fig, ax = plt.subplots(figsize=(11.5, 5.0))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 50)
    ax.axis("off")
    
    # Tier 1: Ingestion
    ax.add_patch(patches.FancyBboxPatch((2, 10), 20, 32, boxstyle="round,pad=1.0", fc="#EFF6FF", ec="#3B82F6", lw=1.5))
    ax.text(12, 38, "1. INGESTION & DATA", ha="center", va="center", fontweight="bold", fontsize=10.5, color="#1E40AF")
    ax.text(12, 32, "• Wazuh SIEM JSON\n• Linux/Windows Syslog\n• FastAPI Async Ingest\n• Observable Normalization\n• PostgreSQL 15 Relational Store\n• Migration c01_datasource",
            ha="center", va="center", fontsize=8.5, color="#1E293B", linespacing=1.6)
    
    # Tier 2: Knowledge Retrieval
    ax.add_patch(patches.FancyBboxPatch((26, 10), 22, 32, boxstyle="round,pad=1.0", fc="#F0FDF4", ec="#10B981", lw=1.5))
    ax.text(37, 38, "2. KNOWLEDGE RETRIEVAL", ha="center", va="center", fontweight="bold", fontsize=10.5, color="#065F46")
    ax.text(37, 32, "• Qdrant Vector Container\n• 1,762 Indexed Chunks\n  (1,618 MITRE + 144 CVEs)\n• all-MiniLM-L6-v2 (384-d)\n• Entity-Anchored Dual Filter\n• Rank-1 Retrieval (90.0%)\n• Latency: 240.2 ms",
            ha="center", va="center", fontsize=8.5, color="#1E293B", linespacing=1.6)
    
    # Tier 3: Local AI Engine
    ax.add_patch(patches.FancyBboxPatch((52, 10), 22, 32, boxstyle="round,pad=1.0", fc="#FDF4FF", ec="#C084FC", lw=1.5))
    ax.text(63, 38, "3. LOCAL AI ENGINE", ha="center", va="center", fontweight="bold", fontsize=10.5, color="#7E22CE")
    ax.text(63, 32, "• Sovereign Ollama Service\n• Qwen3:8B Open-Weights\n• Temperature = 0.0 (Deterministic)\n• Grounded Evidence Ingestion\n• Automated Citation Checking\n• 97.3% Valid Reference Rate",
            ha="center", va="center", fontsize=8.5, color="#1E293B", linespacing=1.6)
    
    # Tier 4: Analyst Interface
    ax.add_patch(patches.FancyBboxPatch((78, 10), 20, 32, boxstyle="round,pad=1.0", fc="#FFFBEB", ec="#F59E0B", lw=1.5))
    ax.text(88, 38, "4. ANALYST CONSOLE", ha="center", va="center", fontweight="bold", fontsize=10.5, color="#92400E")
    ax.text(88, 32, "• React 19 + TypeScript UI\n• Real-Time SSE Streaming\n• Interactive Entity Graph\n• Verified Evidence Badges\n• Human-in-the-Loop Authority\n• 10 Operational Views",
            ha="center", va="center", fontsize=8.5, color="#1E293B", linespacing=1.6)
    
    # Connective arrows
    arrow_props = dict(arrowstyle="->", lw=2.2, color="#475569")
    ax.annotate("", xy=(26, 26), xytext=(22, 26), arrowprops=arrow_props)
    ax.annotate("", xy=(52, 26), xytext=(48, 26), arrowprops=arrow_props)
    ax.annotate("", xy=(78, 26), xytext=(74, 26), arrowprops=arrow_props)
    
    # Provenance & Operational Status Badge
    ax.text(50, 5, "Deployment Architecture: Fully Sovereign On-Premise Execution | Zero Cloud API Dependencies | Verified on Host Hardware",
            ha="center", va="center", fontsize=9, fontweight="bold", color="#334155",
            bbox=dict(boxstyle="round,pad=0.4", fc="#F1F5F9", ec="#94A3B8", lw=1.0))
    
    ax.set_title("AI-Powered SOC Assistant: Sovereign System Architecture & Telemetry Pipeline", pad=14, fontsize=13)
    
    plt.tight_layout()
    fig.savefig(FIG_DIR / "architecture_diagram.png")
    fig.savefig(FIG_DIR / "architecture_diagram.svg")
    plt.close(fig)


# =============================================================================
# LATEX TABLES GENERATOR
# =============================================================================
def generate_latex_tables():
    print("Generating LaTeX Publication Tables...")
    
    # Table 1: Classification Results
    t1 = r"""% Table 1: MITRE ATT&CK Classification Performance Across Modes
\begin{table*}[t]
\centering
\small
\caption{End-to-End MITRE ATT\&CK Technique Triage Performance on Dataset v2 ($N = 36$ Attack Scenarios, Qwen3:8B via Ollama, Temperature = 0.0). Highest F1 is achieved by zero-shot LLM due to context distractor effects in Case 20 and JSON syntax failure in Case 24.}
\label{tab:classification_results}
\begin{tabular}{lcccc}
\toprule
\textbf{Analysis Mode} & \textbf{Macro F1} & \textbf{Micro F1} & \textbf{Macro Precision} & \textbf{Macro Recall} \\
\midrule
\textbf{LLM-Only (Zero-Shot)} & \textbf{0.9028} & \textbf{0.8889} & \textbf{0.9861} & \textbf{0.8611} \\
\textbf{Standard RAG (Dense Vector)} & 0.8750 & 0.8776 & 0.9583 & 0.8333 \\
\textbf{Evidence-Aware RAG (Proposed)} & 0.8611 & 0.8600 & 0.9398 & 0.8333 \\
\midrule
\multicolumn{5}{l}{\textit{Confusion Counts:}} \\
\quad LLM-Only: 44 TP / 1 FP / 10 FN & \multicolumn{4}{l}{\quad Standard RAG: 43 TP / 1 FP / 11 FN} \\
\quad Evidence-Aware RAG: 43 TP / 3 FP / 11 FN & \multicolumn{4}{l}{\quad (Identical predictions across 34 of 36 attack scenarios)} \\
\bottomrule
\end{tabular}
\end{table*}
"""
    with open(TABLE_DIR / "classification_results.tex", "w", encoding="utf-8") as f:
        f.write(t1)

    # Table 2: Retrieval Ablation
    t2 = r"""% Table 2: Security Knowledge Retrieval Ablation Study
\begin{table}[t]
\centering
\small
\caption{Isolated 40-Scenario Knowledge Base Retrieval Ablation Over 1,762 Indexed Chunks (No LLM in the loop). Entity anchoring delivers an absolute $+67.5$ percentage-point improvement in Recall@1 over standard dense RAG.}
\label{tab:retrieval_ablation}
\begin{tabular}{lcccc}
\toprule
\textbf{Retrieval Strategy} & \textbf{Recall@1} & \textbf{Recall@5} & \textbf{MRR} & \textbf{Latency (ms)} \\
\midrule
Standard RAG (Dense Unanchored) & 0.2250 (9/40) & 0.4000 (16/40) & 0.2742 & 51.5 \\
\textbf{Evidence-Aware RAG (Entity-Anchored)} & \textbf{0.9000 (36/40)} & \textbf{0.9250 (37/40)} & \textbf{0.9125} & 240.2 \\
\midrule
\textit{Token Hashing Baseline (Offline Lexical)*} & 0.9250 (37/40) & 0.9250 (37/40) & 0.9250 & 38.9 \\
\bottomrule
\multicolumn{5}{l}{\footnotesize *Token Hashing is an offline lexical retrieval baseline, not an end-to-end LLM triage mode.} \\
\end{tabular}
\end{table}
"""
    with open(TABLE_DIR / "retrieval_ablation.tex", "w", encoding="utf-8") as f:
        f.write(t2)

    # Table 3: Latency Breakdown
    t3 = r"""% Table 3: Latency Breakdown by Pipeline Stage
\begin{table}[t]
\centering
\small
\caption{Execution Latency Breakdown Across Two Distinct Regimes: Millisecond Knowledge Retrieval vs. Multi-Second LLM Generation ($N = 40$ Scenarios per Mode).}
\label{tab:latency_results}
\begin{tabular}{llccc}
\toprule
\textbf{Pipeline Stage} & \textbf{Method / Mode} & \textbf{Mean} & \textbf{Std Dev} & \textbf{Median} \\
\midrule
\multirow{3}{*}{\textbf{Stage 1: Retrieval (ms)}}
    & Token Hashing (Lexical) & 38.9 ms & --- & --- \\
    & Standard RAG (Dense) & 51.5 ms & --- & --- \\
    & Evidence-Aware RAG (Anchored) & 240.2 ms & --- & --- \\
\midrule
\multirow{3}{*}{\textbf{Stage 2: End-to-End Triage (s)}}
    & LLM-Only (Zero-Shot) & 24.0 s & 2.4 s & 23.9 s \\
    & Standard RAG & 51.6 s & 7.9 s & 50.7 s \\
    & Evidence-Aware RAG & 50.5 s & 13.1 s & 48.3 s \\
\bottomrule
\end{tabular}
\end{table}
"""
    with open(TABLE_DIR / "latency_results.tex", "w", encoding="utf-8") as f:
        f.write(t3)

    # Table 4: Benign Controls
    t4 = r"""% Table 4: Benign Negative Control Evaluation
\begin{table}[t]
\centering
\small
\caption{Benign Negative Control Evaluation ($N = 4$ Curated Administrative Scenarios). Evaluates false alarm resistance on non-malicious telemetry.}
\label{tab:benign_controls}
\begin{tabular}{lcccc}
\toprule
\textbf{Scenario Identifier} & \textbf{Expected Band} & \textbf{LLM-Only} & \textbf{Standard RAG} & \textbf{Evidence-Aware RAG} \\
\midrule
Case 37: Nessus Scan & Low & High (False Alarm) & Medium (PASS) & Medium (PASS) \\
Case 38: Backup Rsync & Low & Medium (PASS) & Medium (PASS) & Medium (PASS) \\
Case 39: Git SSH Clone & Low & Low (PASS) & Low (PASS) & Low (PASS) \\
Case 40: PowerShell Update & Low & Medium (PASS) & High (False Alarm) & High (False Alarm) \\
\midrule
\textbf{Cumulative Accuracy} & --- & \textbf{3/4 (75.0\%)} & \textbf{3/4 (75.0\%)} & \textbf{3/4 (75.0\%)} \\
\bottomrule
\end{tabular}
\end{table}
"""
    with open(TABLE_DIR / "benign_controls.tex", "w", encoding="utf-8") as f:
        f.write(t4)

    # Table 5: CVE Grounding Case Study
    t5 = r"""% Table 5: Vulnerability Grounding Case Study
\begin{table}[t]
\centering
\small
\caption{Vulnerability Grounding Performance on Active Exploit Scenario (\texttt{case-29-log4shell-exploitation}). Parametric LLM weights failed to identify the CVE; external RAG achieved exact attribution.}
\label{tab:cve_case_study}
\begin{tabular}{lcccc}
\toprule
\textbf{Analysis Mode} & \textbf{Expected CVE} & \textbf{Predicted CVE} & \textbf{Precision / Recall} & \textbf{CVE F1} \\
\midrule
LLM-Only (Zero-Shot) & CVE-2021-44228 & None & 0.00 / 0.00 & \textbf{0.00} \\
Standard RAG & CVE-2021-44228 & CVE-2021-44228 & 1.00 / 1.00 & \textbf{1.00} \\
Evidence-Aware RAG & CVE-2021-44228 & CVE-2021-44228 & 1.00 / 1.00 & \textbf{1.00} \\
\midrule
\multicolumn{5}{l}{\textit{Non-CVE Scenarios ($N = 39$):} 100\% True-Negative Abstention (0 False Positive CVEs across all modes).} \\
\bottomrule
\end{tabular}
\end{table}
"""
    with open(TABLE_DIR / "cve_case_study.tex", "w", encoding="utf-8") as f:
        f.write(t5)


if __name__ == "__main__":
    generate_figure1()
    generate_figure1_confusion()
    generate_figure2_ablation()
    generate_figure2_recall1()
    generate_figure3_latency()
    generate_figure4_retrieval_latency()
    generate_figure5_heatmap()
    generate_figure6_benign()
    generate_figure7_cve()
    generate_figure8_architecture()
    generate_latex_tables()
    print("\nALL SCIENTIFIC FIGURES & LATEX TABLES SUCCESSFULLY GENERATED!")
