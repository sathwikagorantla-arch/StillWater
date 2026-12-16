# 🌊 Stillwater — Data Reliability Monitor

### ✨ Make your data trustworthy, one check at a time.

Stillwater is a data reliability monitoring application that helps you understand, validate, and monitor the quality of your datasets. Upload your data, uncover hidden issues, track changes, and get a clear picture of how reliable your data really is.

Built with 🐍 Python, 🎈 Streamlit, and 🐼 Pandas.

🚀 **Live Demo:** [🌊 Explore Stillwater](https://stillwater.streamlit.app/)

---

## 💎 What makes Stillwater special?

- 📊 **Data Health Score** — Get an overall reliability score out of 100 to understand your dataset's health at a glance.
- 🔍 **Quality Checks** — Detect missing values, duplicates, invalid entries, and inconsistent data.
- 📉 **Outlier Detection** — Identify unusual numerical values that may affect your analysis.
- 🧩 **Schema Drift Detection** — Discover columns that have been added or removed between uploads.
- 🔄 **Data Change Monitoring** — Track row count variations and changes across validation runs.
- ⚙️ **Custom Validation Rules** — Define required fields, unique columns, value ranges, and allowed categories.
- 🚨 **Issue Management** — Review detected problems, acknowledge issues, and export reports as CSV.
- 📈 **Run History** — Compare previous validation runs and monitor changes in data health.
- 💾 **Backup & Restore** — Preserve and restore your monitoring history using JSON files.
- 🧪 **Sample Dataset** — Explore Stillwater using built-in sample data.

---

## ⚡ How it works

Stillwater follows a simple workflow to turn raw datasets into meaningful quality insights.

1. 📂 **Upload** — Import your CSV or TSV dataset.
2. 🛠️ **Validate** — Run automated checks to identify data quality issues.
3. 🔎 **Analyze** — Examine missing values, duplicates, outliers, and inconsistencies.
4. 📊 **Measure** — Generate an overall data health score.
5. 🔄 **Monitor** — Compare uploads to identify schema changes and data variations.
6. 📥 **Review & Export** — Explore detected issues and download reports.

---

## 🗂️ Project Structure

```text
Stillwater/
│
├── app.py                  # 🎨 Streamlit user interface
├── core.py                 # ⚙️ Data validation logic
├── requirements.txt        # 📦 Project dependencies
│
├── .streamlit/
│   └── config.toml         # 🎨 Theme configuration
│
└── .gitignore              # 🔒 Ignored files
```

---

## 🖥️ Run Locally

Want to explore Stillwater on your own machine? Get started in a few steps!

**1. Clone the repository**

```bash
git clone https://github.com/YOUR-USERNAME/stillwater.git
```

**2. Navigate to the project directory**

```bash
cd stillwater
```

**3. Create and activate a virtual environment**

```bash
python -m venv .venv
.venv\Scripts\activate
```

For Mac/Linux:

```bash
source .venv/bin/activate
```

**4. Install the dependencies**

```bash
pip install -r requirements.txt
```

**5. Launch Stillwater**

```bash
streamlit run app.py
```

🎉 That's it! Open the local URL displayed in your terminal and start monitoring your data.

---

## 🧰 Tech Stack

| Technology | Purpose |
|---|---|
| 🐍 Python | Core programming language |
| 🎈 Streamlit | Interactive web application |
| 🐼 Pandas | Data processing and analysis |

---

## ⚠️ Limitations

- 📄 Currently supports CSV and TSV file formats.
- 🔄 Monitoring history is session-based and can be lost when a session resets. Use Backup & Restore to preserve it.
- 🗄️ No database integration or persistent multi-user storage yet.
- 📅 Data freshness checks require a configured date column.
- 🔐 Avoid uploading sensitive datasets to a public deployment.

---

## 🌱 What's the idea behind Stillwater?

Data is everywhere, but not all data is reliable.

Stillwater aims to make data quality monitoring simpler by turning hidden data issues into clear, actionable insights — helping users build confidence in the datasets they work with.

---

### 🌊 Stillwater

**Less uncertainty. More reliable data.**

*Built with curiosity, Python, and a passion for building useful things.* 💙
