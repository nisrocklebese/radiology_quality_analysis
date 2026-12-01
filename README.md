# Radiology Quality Assurance & Reject-Rate Analytics (Python)

#Project Overview
This project demonstrates end-to-end data cleansing, descriptive reporting, and statistical analysis applied to diagnostic imaging operations. Using a **100% synthetic (POPIA-compliant) dataset** modelled on Radiology Information System (RIS) and PACS modality logs, the analysis evaluates **image reject/repeat rates** and **patient turnaround times (TAT)** to support radiation dose reduction and workflow efficiency.

# Methodology & Workflow
1. **Data Cleansing & Reconciliation:** Identified and removed duplicate accession records, standardised inconsistent modality labels (simulating DICOM header reconciliation), and imputed missing turnaround timestamps using modality-specific medians.
2. **Exploratory & Descriptive Analysis:** Calculated departmental KPIs including overall reject rates, mean/median patient turnaround times, and examination volumes across anatomical regions.
3. **Statistical Testing:** Conducted a Welch's two-sample t-test comparing turnaround times between accepted and rejected examinations.
4. **Visualisation:** Generated summary charts highlighting high-reject anatomical areas and primary error categories.

# How to Run
```bash
pip install -r requirements.txt
python analysis.py
```
