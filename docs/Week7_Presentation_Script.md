# Presentation script (about 7 minutes)

**Opening (30 sec)**
Hello, I'm Safrah Omisanya, a Data Analytics intern at AnalystLab Africa. This week's project is a Power BI dashboard on remote work, built from two surveys: 1,507 respondents from 2020 and 1,512 from 2021.

**The problem and the user (45 sec)**
After COVID-19, organisations have to decide how much remote and hybrid work to keep. My user is an HR or workplace-strategy analyst who has to brief leaders. The dashboard helps with questions like: how many days should we require at the workplace, where should we support people, and what do staff think of our policy?

**The data (60 sec)**
The two files are separate samples, not the same people. Response ID only runs from 1 in each file, so I created a respondent key from the year and the ID. I checked both files: no duplicates, 1.8% missing cells in 2020 and 18.3% in 2021, mostly because of skip logic. Blank means "not asked", so I never counted a blank as zero or No. I reshaped the data in Python into 10 clean tables.

**The model (45 sec)**
In Power BI the respondents table sits in the centre and connects one-to-many to nine fact tables. I turned off automatic relationships and wrote DAX measures for every KPI. [Show the model view.]

**Dashboard walkthrough (2.5 min)**
- Page 1, Overview: respondents by year, preferred remote share, industry and occupation. [Click 2020, then 2021.]
- Page 2, Preferences: this is the only question I trend across years. About half of time is preferred in both years: 51.1% and 51.7%.
- Page 3, Productivity and Experience: 58.7% report being more productive. This is perception, not measured output.
- Page 4, Barriers: collaboration and isolation stand out. Isolation is the only barrier that more people say worsened than improved.
- Page 5, Policies and Hybrid: 60.9% worked hybrid. Employers require 52.2% of time at the workplace, while people worked 34.3% and prefer 39.0%.

**Validation (60 sec)**
I checked ten headline numbers against a separate pandas calculation and they all matched. I tested the year filters (1,507 and 1,512), confirmed the denominators, and documented differences in wording and reference periods.

**Recommendations (60 sec)**
One: match required workplace days to the purpose of the work and let people choose days. Two: invest in collaboration and connection. Three: explain the policy clearly, because 13.1% don't know whether attendance is required. Four: measure productivity with outputs, not only perception.

**Limits and close (30 sec)**
This is survey data from two samples. I can't say remote work causes productivity changes or that the same people changed. Metro and Regional results are not nationally representative. Thank you for watching.
