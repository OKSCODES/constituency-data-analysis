# Meghalaya Constituency Data Analysis

## Project Structure

```text
constituency-data-analysis
│
├── data
├── notebooks
├── src
├── charts
├── dashboard
├── reports
└── README.md
```

## Assignment Sections

### Section 1 – Data Audit

* Summary Statistics
* Data Quality Assessment
* Derived Variables:

  * Fund_Utilization_Score
  * Development_Index

### Section 2 – Analytical Deep-Dive

* Q1 Regional Disparities
* Q2 Scheme Delivery Gaps
* Q3 Fund Utilisation Analysis
* Q4 Additional Finding

### Section 3 – Constituency Profile Generator

* Search by Constituency Name
* Search by Constituency ID
* Benchmarking against State and Regional Averages
* Optional Report Export

### Section 4 – Interactive Dashboard (Bonus)

* Region Filter
* District Filter
* Constituency Selection
* Top 5 and Bottom 5 Analysis
* Development Index Visualization
* Fund Utilization Score Visualization

---

## System Requirements

Verify Python installation:

```bash
python --version
```

Expected:

```text
Python 3.12+ (or later)
```

---

## Required Libraries

Install required libraries:

```bash
pip install pandas numpy matplotlib seaborn jupyter streamlit openpyxl
```

---

## Running the Notebook

Open a terminal and run:

```bash
py -m notebook
```

Browser opens:

```text
http://localhost:8888/tree
```

Open:

```text
notebooks/assignment_analysis.ipynb
```

---

## Running the Dashboard

Open a terminal from the project root:

```bash
python -m streamlit run dashboard/app.py
```

Browser opens:

```text
http://localhost:8501
```

---

## Running the Profile Generator

Generate a profile by constituency name:

```bash
python src/profile_generator.py --constituency "Jowai"
```

Generate a profile by constituency ID:

```bash
python src/profile_generator.py --id MH029
```

Export profile to a text file:

```bash
python src/profile_generator.py --id MH029 --output reports/sample_profile.txt
```

---

## Outputs

Generated charts are available in:

```text
charts/
```

Generated constituency profiles are available in:

```text
reports/
```

Dashboard screenshot is available in:

```text
dashboard/dashboard_screenshot/dashboard1.png...
```

---

## Author

Osea Kordor Sitkhain

MLRF Data Fellow Assignment Submission
