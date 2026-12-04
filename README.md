# Remote Work Trends, Employee Experience and Productivity Dashboard

AnalystLab Africa Experience Lab, Batch F | Data Analytics Internship | Week 7
Prepared by Safrah Omisanya | Track: Data Analytics

## Project purpose
A five-page Power BI dashboard built from two separate remote-working surveys: 2020 (1,507 respondents) and 2021 (1,512 respondents). It shows remote-work participation and preferences, self-reported productivity, experience, barriers, time use and employer policies. It is meant for an HR or workplace-strategy analyst who has to advise leaders on remote and hybrid policy.

## Dashboard pages
1. Overview
2. Preferences
3. Productivity and Experience
4. Barriers
5. Employer Policies and Hybrid Work

Every page can be filtered by survey year, gender, age group and Metro or Regional. The slicers are synced across pages.

## Key findings
- The average preferred share of time working remotely after COVID-19 is about half: 51.1% (2020) and 51.7% (2021).
- In 2021, 60.9% worked part remote and part at the workplace. They worked 34.3% of their time this way and preferred 39.0%, while employers that require attendance ask for 52.2%.
- 58.7% of respondents report being more productive when working remotely (53.5% in 2020, 63.9% in 2021). This is self-reported, not measured output.
- Collaboration and isolation are the barriers that stand out. Isolation is the only 2021 barrier that more people say worsened (30.7%) than improved (23.3%).
- 72.9% say their employer updated its remote-work policy, 68.5% say the policy suits them, and 13.1% are unsure whether attendance is required.

## Folder contents
| Item | Purpose |
|---|---|
| `Week7_Remote_Work_Dashboard.pbix` | The Power BI report (https://drive.google.com/file/d/1YDhOqtVL5NwMtmMs8xOTIed1l5gHno4I/view?usp=sharing) |
| `Week7_Remote_Work_Prep.ipynb` and `prepare_data.py` | Python data preparation: inspection, cleaning, reshaping into 10 tables |
| `clean_data/` | The 10 prepared tables used by Power BI (coded demographic bands, no names or birth years) |
| `docs/Week7_Executive_Summary.docx` | Findings and recommendations |
| `docs/Week7_Data_Quality_Assessment.docx` | Inspection of both files and how issues were treated |
| `docs/Week7_KPI_Definition_Sheet.docx` | Every measure, its denominator and value |
| `docs/Week7_Validation_Evidence.docx` | Independent checks |
| `screenshots/` | Dashboard pages and year-filter tests |
| `theme/` and `icons/` | Power BI theme file, icons and logo (my own design) |

The raw survey files are not uploaded, to protect respondent privacy. The .pbix file is shared by link instead of being stored in the repository.

## Method in short
1. Read both files with pandas (utf-8-sig) and inspected size, missing values, duplicates and wording differences.
2. Built a respondent key from the year and Response ID, because Response ID repeats across files.
3. Reshaped the wide survey into long tables, one per topic.
4. Loaded the 10 tables into Power BI as a star model: `respondents` at the centre, one-to-many single-direction relationships to nine fact tables.
5. Wrote DAX measures for each KPI and built the five pages.
6. Checked every headline number against a separate pandas calculation.

## Setup
1. Install Python 3.12 or later and run `pip install notebook pandas`.
2. Put `2020_rws.csv` and `2021_rws.csv` in a `data/` folder next to the notebook.
3. Run `Week7_Remote_Work_Prep.ipynb` (or `python prepare_data.py`). It writes the 10 tables into `clean_data/`.
4. Open the .pbix in Power BI Desktop. If the data sources move, use Transform data > Data source settings to point to your `clean_data` folder.

## Assumptions and limitations
- The two files are separate samples. Response ID is not an identifier across years, and I make no claim that the same employees changed.
- Productivity is self-reported and perceived. Nothing here shows that remote work causes a productivity change.
- Share-of-time answers given as bands are coded to a midpoint ('Less than 10%' = 5, 'I would prefer not to...' = 0), so averages are approximate.
- Blank answers caused by skip logic are removed from denominators. They are not counted as 0 or No.
- Only the after COVID-19 preferred share is trended across years. Other questions differ in wording or reference period and are shown separately.
- Metro and Regional results are not nationally representative.

## Work plan
| Stage | What I did | Output |
|---|---|---|
| 1. Understand | Read the brief, defined the problem, user and success criteria | Problem statement |
| 2. Inspect | Checked size, missing values, duplicates, wording and reference periods | Data-quality assessment |
| 3. Prepare | Cleaned and reshaped the data in Python | 10 clean tables |
| 4. Model | Built the star model and DAX measures | Data model |
| 5. Build | Built five pages, filters, theme and navigation | Dashboard |
| 6. Validate | Compared headline numbers with pandas, tested year filters | Validation evidence |
| 7. Report | Wrote the summary, KPI sheet, README and recorded the presentation | Final submission |

## Tools and attribution
Python 3 with pandas and Jupyter, Power BI Desktop (DAX), Microsoft Word, GitHub, and Windows Snipping Tool for screenshots. The survey data was supplied by AnalystLab Africa for this assignment. I used Claude (Anthropic's AI assistant) as a walkthrough partner for planning, step-by-step guidance and drafting. I ran, checked and understood the analysis and the dashboard myself, and I am responsible for the final content. The icons and logo were designed for this project.
