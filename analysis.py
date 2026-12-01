
import os
import pandas as pd
import seaborn as sns
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

os.makedirs("visuals", exist_ok=True)
np.random.seed(42)
# =================================

n_records = 1200
modalities = ["X-Ray", "CT", "Ultrasound", "MRI"]
anatomical_regions = ["Chest", "Extremities", "Spine", "Abdomen", "Pelvis", "Head"]
reject_reasons = ["Positioning Error", "Patient Motion", "Exposure Error", "Artifact", "Collimation"]

data = {
    "accession_no": [f"ACC-{10000 + i}" for i in range(n_records)],
    "patient_id": np.random.randint(1000, 1850, size=n_records),
    "exam_date": pd.date_range(start="2025-01-01", periods=n_records, freq="6h"),
    "modality": np.random.choice(modalities, size=n_records, p=[0.50, 0.25, 0.15, 0.10]),
    "anatomical_region": np.random.choice(anatomical_regions, size=n_records),
    "turnaround_mins": np.round(np.random.gamma(shape=3.0, scale=12.0, size=n_records), 1),
    "is_rejected": np.random.choice([0, 1], size=n_records, p=[0.89, 0.11]),
    "reject_reason": [None] * n_records,
}

df_raw = pd.DataFrame(data)


rejected_idx = df_raw[df_raw["is_rejected"] == 1].index
df_raw.loc[rejected_idx, "reject_reason"] = np.random.choice(
    reject_reasons, size=len(rejected_idx), p=[0.40, 0.25, 0.18, 0.10, 0.07]
)


df_raw = pd.concat([df_raw, df_raw.iloc[:15]], ignore_index=True)  
df_raw.loc[5:15, "modality"] = " x-ray "  
df_raw.loc[20:25, "turnaround_mins"] = np.nan

# ==========================================
# 2. DATA CLEANSING 
# ==========================================
df_clean = df_raw.copy()


initial_count = len(df_clean)
df_clean = df_clean.drop_duplicates(subset=["accession_no"], keep="first")


df_clean["modality"] = df_clean["modality"].str.strip().str.upper()
df_clean["modality"] = df_clean["modality"].replace({"X-RAY": "X-Ray", "ULTRASOUND": "Ultrasound"})


df_clean["turnaround_mins"] = df_clean.groupby("modality")["turnaround_mins"].transform(
    lambda x: x.fillna(x.median())
)

print(f"Records before cleaning: {initial_count} | After deduplication: {len(df_clean)}")

# ==========================================
overall_reject_rate = df_clean["is_rejected"].mean() * 100
mean_tat = df_clean["turnaround_mins"].mean()
median_tat = df_clean["turnaround_mins"].median()

print(f"\n--- Departmental Quality KPIs ---")
print(f"Overall Image Reject/Repeat Rate: {overall_reject_rate:.2f}%")
print(f"Patient Turnaround Time (TAT) -> Mean: {mean_tat:.1f} mins | Median: {median_tat:.1f} mins")

# Reject rate breakdown by anatomical region
region_summary = (
    df_clean.groupby("anatomical_region")
    .agg(total_exams=("accession_no", "count"), rejected_exams=("is_rejected", "sum"))
    .assign(reject_rate_pct=lambda d: (d["rejected_exams"] / d["total_exams"]) * 100)
    .sort_values(by="reject_rate_pct", ascending=False)
)
print("\nReject Rate by Anatomical Region:\n", region_summary)


tat_accepted = df_clean[df_clean["is_rejected"] == 0]["turnaround_mins"]
tat_rejected = df_clean[df_clean["is_rejected"] == 1]["turnaround_mins"]
t_stat, p_val = stats.ttest_ind(tat_accepted, tat_rejected, equal_var=False)
print(f"\nWelch's t-test (TAT Accepted vs Rejected): t = {t_stat:.3f}, p = {p_val:.4f}")


# ==========================================
sns.set_theme(style="whitegrid")


plt.figure(figsize=(9, 5))
ax = sns.barplot(
    x=region_summary.index,
    y=region_summary["reject_rate_pct"],
    palette="Blues_d",
    hue=region_summary.index,
    legend=False,
)
plt.axhline(overall_reject_rate, color="red", linestyle="--", label=f"Dept Avg ({overall_reject_rate:.1f}%)")
plt.title("Radiology Image Reject/Repeat Rate by Anatomical Region", fontsize=13, fontweight="bold")
plt.xlabel("Anatomical Region")
plt.ylabel("Reject Rate (%)")
plt.legend()
plt.tight_layout()
plt.savefig("visuals/reject_rate_by_region.png", dpi=300)
plt.close()

# Chart 2: Breakdown of Reject Reasons
reason_counts = df_clean["reject_reason"].dropna().value_counts()
plt.figure(figsize=(8, 5))
sns.barplot(
    x=reason_counts.values,
    y=reason_counts.index,
    palette="viridis",
    hue=reason_counts.index,
    legend=False,
)
plt.title("Primary Causes of Rejected/Repeated Radiographs", fontsize=13, fontweight="bold")
plt.xlabel("Number of Rejected Examinations")
plt.ylabel("Error Category")
plt.tight_layout()
plt.savefig("visuals/reject_reasons_breakdown.png", dpi=300)
plt.close()

print("\nCharts saved successfully to 'visuals/' folder.")
