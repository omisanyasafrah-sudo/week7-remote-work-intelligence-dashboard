#!/usr/bin/env python
# coding: utf-8

# In[2]:


import pandas as pd

a = pd.read_csv("data/2020_rws.csv", encoding="utf-8-sig")
b = pd.read_csv("data/2021_rws.csv", encoding="utf-8-sig")

print("2020:", a.shape, "| duplicate IDs:", a["Response ID"].duplicated().sum())
print("2021:", b.shape, "| duplicate IDs:", b["Response ID"].duplicated().sum())
print("Identical column names:", set(a.columns) & set(b.columns))


# In[3]:


for df in (a, b):
    df.columns = [" ".join(c.split()) for c in df.columns]
    for c in df.columns:
        if df[c].dtype == object or str(df[c].dtype).startswith("str"):
            df[c] = df[c].str.strip()
print("done")


# In[4]:


ind = "Which of the following best describes your industry?"
fix = {"Arts and Recreation Services": "Arts and Recreation",
       "Accommodation and Food Services": "Accommodation and Food",
       "Rental, Hiring and Real Estate Services": "Rental, Hiring and Real Estate",
       "Professional, Scientific and Technical Services": "Professional, Scientific and Technical",
       "Financial and Insurance Services": "Financial and Insurance",
       "Electricity, Gas, Water and Waste Services": "Electricity, Gas, Water and Waste",
       "Administrative and Support Services": "Administrative and Support"}
print("Matching before:", len(set(a[ind]) & set(b[ind])))
a[ind] = a[ind].replace(fix)
print("Matching after:", len(set(a[ind]) & set(b[ind])), "| differences:", set(a[ind]) ^ set(b[ind]))


# In[5]:


q = "Imagine that COVID-19 is cured or eradicated. Going forward, how much of your time would you prefer to work remotely?"
qb = [c for c in b.columns if c.startswith("Imagine that COVID-19 is cured or eradicated. Going forward")][0]
qa = [c for c in a.columns if c.startswith("Imagine that COVID-19 is cured or eradicated. Going forward")][0]
order = ["I would prefer not to work remotely","Less than 10% of my time","10%","20%","30%","40%",
         "50% - About half of my time","60%","70%","80%","90%","100% - All of my time"]
for name, df, col in (("2020", a, qa), ("2021", b, qb)):
    v = df[col].value_counts().reindex(order)
    n = df[col].notna().sum()
    print(name, "answered:", n, "| missing:", df[col].isna().sum())
    print(v.to_dict())
    print("prefer 50% or more:", v.iloc[6:].sum(), round(v.iloc[6:].sum()/n*100, 1), "% | prefer none:", v.iloc[0], round(v.iloc[0]/n*100, 1), "%")


# In[6]:


def age_group(age):
    if pd.isna(age): return "Unknown"
    for lo, hi, label in [(18,24,"18-24"),(25,34,"25-34"),(35,44,"35-44"),(45,54,"45-54"),(55,64,"55-64")]:
        if lo <= age <= hi: return label
    return "65+" if 65 <= age <= 90 else "Unknown"

def build(df, year, manage_col):
    r = pd.DataFrame(index=df.index)
    r["survey_year"] = year
    r["response_id"] = df["Response ID"]
    r["respondent_key"] = str(year) + "-" + df["Response ID"].astype(str)
    r["age_group"] = (year - df.iloc[:, 1]).map(age_group)
    r["gender"] = df["What is your gender?"].replace({"Rather not say": "Prefer not to say",
                                                      "I would rather not say": "Prefer not to say"})
    r["industry"] = df[ind]
    occ = "Which of the following best describes your current occupation?"
    r["occupation_group"] = df[occ].str.split(" - ").str[0].str.replace(r" workers$", "", regex=True)
    r["org_size"] = df["How many people are currently employed by your organisation?"].replace(
        {"I am the only employee": "Sole trader / only employee",
         "I am a sole trader/owner-operator": "Sole trader / only employee"})
    r["household"] = df["Which of the following best describes your household?"].str.replace(r"\s+", " ", regex=True)
    tenure = [c for c in df.columns if c.startswith("How long have you been in your current job?")][0]
    r["job_tenure"] = df[tenure]
    metro = [c for c in df.columns if c in ("Metro / Regional", "Metro or Regional")][0]
    r["metro_regional"] = df[metro]
    r["manages_people"] = df[manage_col]
    return r

resp = pd.concat([build(a, 2020, "Do you manage people as part of your current occupation?"),
                  build(b, 2021, "Do you manage people as part of your current job?")], ignore_index=True)
resp["manages_people"] = resp["manages_people"].fillna("Not asked")

print(resp.shape, "| duplicate keys:", resp.respondent_key.duplicated().sum())
print(resp.groupby("survey_year").size().to_dict())


# In[7]:


print(resp.groupby(["survey_year","gender"]).size().unstack(0))
print(resp.groupby(["survey_year","metro_regional"]).size().unstack(0))
print(resp.groupby(["survey_year","manages_people"]).size().unstack(0))
print(resp.groupby(["survey_year","age_group"]).size().unstack(0))
print(resp.groupby(["survey_year","occupation_group"]).size().unstack(0))


# In[8]:


import os
os.makedirs("clean_data", exist_ok=True)
resp.to_csv("clean_data/respondents.csv", index=False)
print(os.listdir("clean_data"))


# In[9]:


import numpy as np

def clean_label(x):
    if pd.isna(x): return np.nan
    x = x.strip()
    if x == "Rarely or never" or "not have preferred" in x or "prefer not" in x: return "None"
    if x.startswith("Less than 10%"): return "Less than 10%"
    return x.split(" - ")[0]

LEVELS = ["None","Less than 10%","10%","20%","30%","40%","50%","60%","70%","80%","90%","100%"]
SHARE = dict(zip(LEVELS, [0,5,10,20,30,40,50,60,70,80,90,100]))

# (column position, measure type, reference period, comparable across years?)
spec2020 = [(12,"Reported","Last year (2019-20)","No"), (19,"Preferred","Last year (2019-20)","No"),
            (20,"Reported","Last 3 months","No"),      (27,"Preferred","Last 3 months","No"),
            (28,"Preferred","After COVID-19","Yes")]
spec2021 = [(9,"Reported","Oct-Dec 2020","No"),        (10,"Preferred","Oct-Dec 2020","No"),
            (11,"Reported","This year (2021)","No"),   (12,"Preferred","This year (2021)","No"),
            (13,"Preferred","After COVID-19","Yes")]

parts = []
for df, year, spec in ((a, 2020, spec2020), (b, 2021, spec2021)):
    for i, mt, rp, cmp in spec:
        t = pd.DataFrame({"respondent_key": str(year) + "-" + df["Response ID"].astype(str),
                          "survey_year": year, "measure_type": mt, "reference_period": rp,
                          "comparable_across_years": cmp, "answer": df.iloc[:, i].map(clean_label)})
        t["answer_order"] = t["answer"].map({l: k for k, l in enumerate(LEVELS)})
        t["time_share_pct"] = t["answer"].map(SHARE)
        parts.append(t)

rt = pd.concat(parts, ignore_index=True)
print("rows before dropping blanks:", len(rt), "| blank answers:", rt.answer.isna().sum())
rt = rt.dropna(subset=["answer"])
print("rows kept:", len(rt), rt.groupby("survey_year").size().to_dict())


# In[10]:


rt.groupby(["survey_year","measure_type","reference_period"])["time_share_pct"].agg(["count","mean","median"]).round(1)


# In[11]:


rt.to_csv("clean_data/remote_time.csv", index=False)
print(os.listdir("clean_data"))


# In[12]:


import re

def prod_score(x):
    if pd.isna(x): return np.nan
    if "about same" in x: return 0
    n = int(re.search(r"(\d+)%", x).group(1))
    return n if "more productive" in x else -n

def prod_group(s):
    if pd.isna(s): return np.nan
    return "More productive" if s > 0 else ("About the same" if s == 0 else "Less productive")

parts = []
for df, year, i in ((a, 2020, 32), (b, 2021, 107)):
    t = pd.DataFrame({"respondent_key": str(year) + "-" + df["Response ID"].astype(str),
                      "survey_year": year, "productivity_answer": df.iloc[:, i].str.strip()})
    t["productivity_score_pct"] = t.productivity_answer.map(prod_score)
    t["productivity_group"] = t.productivity_score_pct.map(prod_group)
    parts.append(t)
prod = pd.concat(parts, ignore_index=True)

print(prod.shape, "| unscored:", prod.productivity_score_pct.isna().sum())
print(prod.groupby("survey_year")["productivity_score_pct"].agg(["count", "mean", "median"]).round(2))
print((prod.groupby(["survey_year", "productivity_group"]).size().unstack(0) /
       prod.groupby("survey_year").size() * 100).round(1))


# In[13]:


AGREE = {"Strongly disagree": 1, "Somewhat disagree": 2, "Neither agree nor disagree": 3,
         "Somewhat agree": 4, "Strongly agree": 5}

def stmt(c): return c.split(" - ")[-1]

def topic(s):
    if s in ("My organisation encouraged people to work remotely",
             "My organisation was well prepared for me to work remotely",
             "It was common for people in my organisation to work remotely",
             "It was easy to get permission to work remotely"): return "Organisational support"
    if s.startswith("I could easily collaborate"): return "Collaboration"
    if s.startswith("I would recommend"): return "Recommend remote working"
    if s.startswith("Working remotely reduces"): return "Career concern"
    return "Wellbeing and work-life"

last_year = [(i, "Last year (2019-20)") for i in range(13, 19)]
last_3m   = [(i, "Last 3 months") for i in range(21, 27)]
last_6m   = [(i, "Last 6 months") for i in range(25, 32)]
current   = [(i, "Current") for i in (93, 94, 95)]

parts = []
for df, year, items in ((a, 2020, last_year + last_3m), (b, 2021, last_6m + current)):
    for i, period in items:
        s = stmt(df.columns[i])
        t = pd.DataFrame({"respondent_key": str(year) + "-" + df["Response ID"].astype(str),
                          "survey_year": year, "topic": topic(s), "statement": s,
                          "reference_period": period, "answer": df.iloc[:, i].str.strip()})
        t["score_1_to_5"] = t.answer.map(AGREE)
        parts.append(t)

exp = pd.concat(parts, ignore_index=True)
print("rows:", len(exp), "| blank answers:", exp.answer.isna().sum())
exp = exp.dropna(subset=["answer"])
print("kept:", len(exp), exp.groupby("survey_year").size().to_dict())

g = exp.groupby(["survey_year", "reference_period", "statement"])["score_1_to_5"]
result = pd.DataFrame({"n": g.size(), "agree_pct": g.apply(lambda s: round((s >= 4).mean() * 100, 1)),
                       "mean": g.mean().round(2)})
result


# In[14]:


prod.to_csv("clean_data/productivity.csv", index=False)
exp.to_csv("clean_data/experience_statements.csv", index=False)
print(sorted(os.listdir("clean_data")))


# In[15]:


def barrier_rows(df, year, cols, scenario):
    out = []
    for k, i in enumerate(cols):
        c = df.columns[i]
        choice = "Most significant" if ("most significant" in c or "biggest" in c) else "Least significant"
        out.append(pd.DataFrame({"respondent_key": str(year) + "-" + df["Response ID"].astype(str),
                                 "survey_year": year, "scenario": scenario, "set_number": k // 2 + 1,
                                 "choice": choice, "barrier": df.iloc[:, i].str.strip()}))
    return pd.concat(out, ignore_index=True)

bar = pd.concat([barrier_rows(a, 2020, range(41, 61), "Own remote working"),
                 barrier_rows(b, 2021, range(65, 93), "Colleagues working remotely")], ignore_index=True)
print("rows:", len(bar), "| blank:", bar.barrier.isna().sum())
bar = bar.dropna(subset=["barrier"])
print("kept:", len(bar), bar.groupby("survey_year").size().to_dict(),
      bar.groupby("survey_year").respondent_key.nunique().to_dict())


# In[16]:


def net(df):
    p = df.groupby(["barrier", "choice"]).size().unstack(fill_value=0)
    p["net"] = p["Most significant"] - p["Least significant"]
    return p.sort_values("net", ascending=False)

print(net(bar[bar.survey_year == 2020]))
print(net(bar[bar.survey_year == 2021]))


# In[17]:


SC = {"Significantly worsened": -2, "Somewhat worsened": -1, "Stayed about the same": 0,
      "Somewhat improved": 1, "Significantly improved": 2}
parts = []
for i in range(49, 65):
    t = pd.DataFrame({"respondent_key": "2021-" + b["Response ID"].astype(str), "survey_year": 2021,
                      "barrier": b.columns[i].split(" - ")[-1], "answer": b.iloc[:, i].str.strip()})
    t["change_score"] = t.answer.map(SC)
    parts.append(t)
chg = pd.concat(parts, ignore_index=True)
print("rows:", len(chg), "| blank:", chg.answer.isna().sum(), "| 'Not a barrier for me':", (chg.answer == "Not a barrier for me").sum())

rel = chg.dropna(subset=["change_score"])
s = rel.groupby("barrier").agg(n=("change_score", "size"),
                               improved=("change_score", lambda x: (x > 0).sum()),
                               worsened=("change_score", lambda x: (x < 0).sum()))
s["improved_pct"] = (s.improved / s.n * 100).round(1)
s["worsened_pct"] = (s.worsened / s.n * 100).round(1)
print(len(rel))
print(s.sort_values("worsened_pct", ascending=False))

bar.to_csv("clean_data/barriers_ranked.csv", index=False)
chg.to_csv("clean_data/barrier_change_2021.csv", index=False)
print(sorted(os.listdir("clean_data")))


# In[18]:


import re
key21 = "2021-" + b["Response ID"].astype(str)

yn = {14: "Employer updated remote work policy",
      15: "Worked part remote, part at workplace (past 6 months)",
      18: "Employer requires some time at workplace",
      47: "Would accept pay cut for remote choice"}
pol = pd.concat([pd.DataFrame({"respondent_key": key21, "survey_year": 2021, "topic": t, "answer": b.iloc[:, i]})
                 for i, t in yn.items()], ignore_index=True)
print(len(pol), pol.answer.isna().sum())
print(pol.groupby("topic").answer.value_counts().unstack(fill_value=0))

def pct(x):
    if x.startswith("Less than"): return 5
    if "not" in x.lower(): return 0
    return int(re.match(r"(\d+)%", x).group(1))

sh = {16: "Hybrid time actually worked", 17: "Hybrid time preferred", 19: "Time employer requires at workplace"}
hy = pd.concat([pd.DataFrame({"respondent_key": key21, "measure": t, "answer": b.iloc[:, i]})
                for i, t in sh.items()], ignore_index=True)
print(len(hy), hy.answer.isna().sum())
hy = hy.dropna(subset=["answer"])
hy["share_pct"] = hy.answer.map(pct)
print(len(hy))
print(hy.groupby("measure").share_pct.agg(["count", "mean", "median"]).round(1))


# In[19]:


SCORE = {"Strongly disagree": 1, "Somewhat disagree": 2, "Neither agree nor disagree": 3, "Somewhat agree": 4, "Strongly agree": 5,
         "Very unlikely": 1, "Somewhat unlikely": 2, "Neither unlikely or likely": 3, "Somewhat likely": 4, "Very likely": 5,
         "Strongly Negative": 1, "Somewhat Negative": 2, "Neither positive nor negative": 3, "Somewhat Positive": 4, "Strongly Positive": 5}
items = [(2021, b, 20, "Employer's policy suits me", "Employer policy", "Agree"),
         (2021, b, 21, "I choose how much I work remotely", "Employer policy", "Agree"),
         (2021, b, 22, "I choose which days I work remotely", "Employer policy", "Agree"),
         (2021, b, 23, "Manager has discretion to allow or deny", "Employer policy", "Agree"),
         (2021, b, 24, "Feeling about employer's policy", "Employer policy", "Positive"),
         (2021, b, 32, "Remote working is positive for my employer", "Employer policy", "Positive"),
         (2021, b, 34, "Employer would encourage more remote work", "After COVID-19", "Likely"),
         (2021, b, 35, "Employer would make changes to support remote work", "After COVID-19", "Likely"),
         (2021, b, 36, "I would have more choice about remote work", "After COVID-19", "Likely"),
         (2020, a, 29, "Employer would encourage more remote work", "After COVID-19", "Agree"),
         (2020, a, 30, "Employer would make changes to support remote work", "After COVID-19", "Agree"),
         (2020, a, 31, "I would have more choice about remote work", "After COVID-19", "Agree")]
per = pd.concat([pd.DataFrame({"respondent_key": str(y) + "-" + df["Response ID"].astype(str), "survey_year": y,
                               "topic_group": g, "statement": t, "scale": sc, "answer": df.iloc[:, i]})
                 for y, df, i, t, g, sc in items], ignore_index=True)
print(len(per), per.answer.isna().sum())
per["score"] = per.answer.map(SCORE)
print("unmapped:", per.answer.notna().sum() - per.score.notna().sum())
per["positive"] = per.score >= 4
res = per.groupby(["survey_year", "statement"]).agg(n=("score", "size"), positive_pct=("positive", "mean"), mean=("score", "mean"))
res["positive_pct"] = (res.positive_pct * 100).round(1)
res["mean"] = res["mean"].round(2)
print(res.to_string())


# In[20]:


acts = {"Preparing for work and commuting": "Preparing and commuting", "Working": "Working",
        "Personal and family time": "Personal and family time",
        "Caring and domestic responsibilities": "Caring and domestic", "Sleep": "Sleep"}

def hrs(df, year, cols, setting):
    out = []
    for i in cols:
        act = acts[df.columns[i].split(" - ")[-1]]
        out.append(pd.DataFrame({"respondent_key": str(year) + "-" + df["Response ID"].astype(str), "survey_year": year,
                                 "setting": setting, "activity": act,
                                 "hours": pd.to_numeric(df.iloc[:, i], errors="coerce")}))
    return pd.concat(out, ignore_index=True)

ta = pd.concat([hrs(a, 2020, range(33, 37), "Workplace day"), hrs(a, 2020, range(37, 41), "Remote day"),
                hrs(b, 2021, range(37, 42), "Workplace day"), hrs(b, 2021, range(42, 47), "Remote day")], ignore_index=True)
print(len(ta), ta.hours.isna().sum(), ta.hours.min(), ta.hours.max())
ta = ta.dropna(subset=["hours"])
bad = (ta.hours < 0) | (ta.hours > 24)
print("invalid:", bad.sum(), sorted(ta[bad].hours.tolist()))
ta = ta[~bad]
print(len(ta))
print(ta.groupby(["survey_year", "setting", "activity"]).hours.agg(["count", "mean"]).round(2))

pol.to_csv("clean_data/policy_yesno_2021.csv", index=False)
hy.to_csv("clean_data/hybrid_shares_2021.csv", index=False)
per.dropna(subset=["answer"]).to_csv("clean_data/policy_perceptions.csv", index=False)
ta.to_csv("clean_data/time_allocation.csv", index=False)
print(sorted(os.listdir("clean_data")))


# In[ ]:




