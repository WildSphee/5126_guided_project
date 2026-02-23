

# Project Technical Requirements & Execution Context

**Project:** BT5126 Guided Team Project
**Term:** Spring 2026
**Due:** March 9, 23:59

---


Guided Team Project
BT5126 Hands-on with Business Analytics
Term: Spring 2026
due March 9, 23:59
Submission of the write-up, source code, and data via Canvas before the due date.
Introduction
You are tasked to explain the high salary of NBA basketball players.
What factors determine their high salaries and how much should a team pay for a
new player given the player’s record?
Each team will hand in one copy of submission. The task will be to provide analytics for
professional basketball team owners using data from basketball-reference.com. There will be
three parts to this project: firstly web-scrape data, then prepare and describe the data set, and
finally analyze data as well as interpret and justify your analysis.
The learning objective is to give you a hands-on experience with various methods, and start
to analyze results for interested parties. Secondly, the project will ask you to address vague
questions that you may face in industry. It will be your job to be creative, deal with large and
messy data, and work towards the answer with coherence between your data and narrative.
Total 100 points for three parts which account for 15% of your final grade. There are no
absolutely right or wrong answers, particularly for your model building that is subject to open
interpretation. The project is graded based on consistency between the technical details and
your interpretation/justification.
Deliverables
A report with a maximum of 20 pages double-spaced paper, inclusive of graphs and figures, but
not inclusive of source code, should be submitted via Canvas. Succinct writing is preferred. The
write-up should contain student’s names, and ID numbers on the title page. You must provide
all source code, and data (.csv) in a single zip file named, GP GROUPXX.zip where XX is your
two digit group number such as 01 or 12.
Part A: Web Scraping (30 points)
Using the provided (Python scrapy) examples mentioned in the lecture and tutorial sessions,
you are up to grab information about all active NBA basketball players, and teams from
basketball-reference.com.
We have an agreement with the website to grab the data, but with some restrictions. You
must be “nice” to the site; that is, to grab data without any two consecutive requests. To do so,
1
in settings.py of any scrapy project, put DOWNLOAD DELAY = 3 and turns on ROBOTSTXT OBEY
= True to prevent any IP blocking.
You might want to save the parsed results/items into a comma-separated-value (.csv) file for
Part B and C. It is recommended that you find a computer that will not be physically moved
so that you can run long tasks. You could use different ways to scrape the website, even though
scrapy is recommended as well as: Python 3.x, BeautifulSoup 4, R/RStudio, and a text editor
for coding and write-up.
Details
Your objective is to grab information all NBA players who were active during the 2014/2015
season to the 2023/2024 season. We define “the most current season” as the 2024/2025 season
since data may not be complete for more recent seasons. Note that you could grab other related
data outside this time window from the site.
Your task is broken down accordingly. Please include your response and approach to these
tasks in your report. These tasks should be considered as the minimum. Feel free to be creative
and go beyond it, and justify your reasoning.
1. Identify one or more starting URL to crawl and explain your scraper’s workflow. (2 points)
2. Identify the links to follow using either BeautifulSoup 4, or CSS/XPath and provide
your code to do so. (3 points)
1. On each player’s page, you should at least parse the following information: (10 points)
a. Basic player’s profile information such as name, position, height/weight, team, birthday
(age), recruiting rank, draft team, experience, etc.
b. Player’s performance statistics.
c. Player’s salaries.
1. On each team (franchises) page, at least parse the following information: (10 points)
a. Basic team information (top panel on the page) including name, location, seasons
played, record, playoff appearance, championship, etc.
b. Team seasonal statistics.
1. Other information. What other raw data from the site might be helpful to build analytics
for team owners? Please include your method, code, data and reasoning. (5 points)
Part B: Data Preparation and Description (20 points)
In this second part, load your parsed data into your favorite statistical package (R or Python),
describe and explore the data.
Details
1. Put all the relevant data variables into one dataframe. Explain how you clean your dataset
and transform your data variable if any and provide a data dictionary for all your variables.
(3 points)
1. For the most current season in the dataset, (4 points)
2
a. how many active players are there?
b. how many players in each position?
c. what is the average age, weight, experience, salary of the players in the season?
d. what is average career salary of the players?
1. More descriptive statistics on salaries: (5 points)
a. how many players were active in each season? What is the average salary of those
players by seasons? How about variance of salary by seasons?
b. who are the top 10% best paid players in the most current season? Which teams did
these players play for?
c. who are the bottom 10% paid players in the most current season? Which teams did
these players play for?
d. who are the middle 50% by salary in the most current season? Which teams did they
play for?
e. over the career (10-season in our data) of the players who are active in the most current
season, how much money was paid on average by season?
1. Team-player statistics: (3 points)
a. what is the average team salary by seasons?
b. what is the average age of the players of each team by seasons? Average and variance
of experience for players in each team by seasons?
c. provide the information in b. in a “cross-tabulation” format, i.e., teams are on rows
and seasons are on columns, and statistics are cell values.
1. What other data from the website can you use to explain salary? Produce a table of
summary statistics for key variables you shall use in your analysis in the following Part C.
Summary statistics should include at least sample average, standard deviation, min/max.
(5 points)
Part C: Data Analytics (50 points)
In this section, you need to perform data analytics techniques on the prepared data set, with
either R or Python, and justify/interpret the model. You should have a basic understanding of
basketball such as how the game is played, the role of each position, and basic information on
how players are recruited, “drafted,” for each team.
Answer the following questions.
Details
1. Clustering. Which players are similar? (10 points)
a. Apply “k-means” algorithm.
b. With k-mean clustering, what attributes about the players do you use, as to justify the
players’ salaries?
c. How many clusters k do you choose and why?
d. Do you get different results with different (random) initialization of centers? Can you
find parameters, i.e. k and attributes, that yield “stable” clustering?
3
e. How do you interpret the clusters to your boss? What do each cluster mean (in terms
of the attributes)?
1. Linear Regression. What factors predict a player’s salary in the most current season?
(10 points)
a. Using salary as the dependent variable, what variables do you include as the indepen-
dent variables?
b. Why do you choose the model you specified? Do you have any “theory” or rely on your
observations?
c. How do you interpret the results, particularly your key variable of interest?
d. Which predictors are statistically significant?
e. If you are the team coach, what do you tell players from your analysis? For instance,
each field goal contributes to your salary $X amount, so everyone should shoot as often?
How does does your analysis contribute to the team’s overall revenue model?
f. Do you believe the results?
1. Model Justification. Is the result valid? (10 points)
a. Do you think your coefficients in regression are fair, overestimated or underestimated?
(hint: check the conditional mean-zero error assumption from the residual plot and
what is the implication of the residual average shown in the plot?)
b. Do you worry about heteroskedasticity? How can you detect and fix it if any?
c. Do you worry about multicollinearity among your predictors? How can you quickly
tell direction/strength of correlations among your variables?
d. If there is strong evidence for multicollinearity, which method do you choose to alleviate
it and why?
1. Panel Analysis. What predicts the players’ salaries in the past 10 seasons? (10 points)
a. Which time-varying variables matter to explain player’s salary?
b. Which are time-invariant predictors in your data set? Do you worry about any fixed
effect αi that might correlated with your predictors? If yes, provide examples of such
fixed effects.
c. Which model of panel analysis do you choose, “fixed-effect” or random effect models
and why?
d. Based on your results, what do you recommend to the team owner? How much should
team pay existing players?
1. Interpretation. How to make sense of your results? Describe the analysis and you are
not required to execute the analysis (if you wish, you can). (10 points)
a. Do you think your result could be interpreted in a causal relationship? Why or why
not?
b. Winning a game is a team effort, but solely that of a single player. If the objective is
to win, how can your prediction include cooperation amongst members?
c. New athletes are drafted using a system where teams are randomly set an order (eg.
1st for LA Lakers, 2nd for Chicago Bulls, and so on), and get to place a contract with
the player in that order. Players then can choose to accept or reject the offer. Which
variables do you think matter for a successful draft for the player? Describe what kind
of data you need to answer such question and how.
4

---above is the homework instruction

below is more detailed breakdown and technical requirements
---



## 1. Objectives

### Primary Goal

Implement an end-to-end analytics pipeline that:

* Web-scrapes NBA data from basketball-reference.com
* Prepares and explores the dataset
* Performs analytics to explain NBA player salaries
* Produces a structured Jupyter notebook derived from the guided instructions

All implementation must strictly follow **DT5126 SkyDriver Project Instruction.pdf**. 

---

### Business Question

The project must answer:

> What factors determine the high salaries of NBA players and how much should a team pay for a new player given the player’s record? 

---

### Project Parts

The work must cover three major components:

* Part A — Web Scraping
* Part B — Data Preparation & Description
* Part C — Data Analytics

Total weight: **100 points (15% of final grade)**. 

---

## 2. Implementation Source of Truth

All notebook steps, code, and outputs must be derived from:

* **DT5126 SkyDriver Project Instruction.pdf**

The notebook must mirror the logical flow of:

1. Data acquisition
2. Data preparation
3. Analytics and interpretation

---

## 3. Environment & Tooling Constraints

### Python Environment

* Pre-existing virtual environment: `venv`
* Must **NOT** allow Poetry to create its own environment
* All packages must install into the active `venv`

**Mandatory configuration**

```bash
poetry config virtualenvs.create false
```

---

### Package Management

* Dependency manager: **Poetry**
* Source of truth: `pyproject.toml`
* Lock file: `poetry.lock`
* Installation pattern:

```bash
poetry add <package>
poetry install
```

---

### Version Control Requirements

* Tool: Git
* Commit frequently with atomic commits
* Only your authorship (no co-authors)
* Push regularly to remote

---

## 4. Repository Structure

```text
project-root/
├── .gitignore
├── pyproject.toml
├── poetry.lock
├── README.md
├── notebooks/
│   └── guided_project.ipynb
├── src/
│   └── skydriver/
├── data/
│   ├── raw/
│   └── processed/
└── venv/   # pre-existing, ignored
```

---

## 5. Deliverables Requirements

Per the project brief:

* Report (≤ 20 pages, double-spaced)
* Source code
* Data (.csv)
* Single zip submission named:

```text
GP GROUPXX.zip
```

Include:

* student names
* ID numbers on title page

as specified in the instructions. 

---

# 6. Technical Mapping to Project Parts

Below is the **engineering interpretation** of Parts A–C that your notebook must implement.

---

# Part A — Web Scraping (30 pts)

## A.1 Scraping Constraints (MANDATORY)

Your scraper must:

* Respect robots.txt
* Avoid consecutive rapid requests
* Include:

```python
DOWNLOAD_DELAY = 3
ROBOTSTXT_OBEY = True
```

to prevent IP blocking. 

---

## A.2 Data Coverage Requirements

You must collect data for:

* All NBA players active between
  **2014/2015 → 2023/2024 seasons**
* Treat **2024/2025** as the most current season. 

---

## A.3 Required Player Data

From each player page, parse at minimum:

### Profile

* Name
* Position
* Height / Weight
* Team
* Birthday / Age
* Recruiting rank
* Draft team
* Experience

### Performance statistics

### Salary history

(These are explicitly required.) 

---

## A.4 Required Team Data

From each franchise page:

### Basic team info

* Name
* Location
* Seasons played
* Record
* Playoff appearances
* Championships

### Team seasonal statistics

as required in the brief. 

---

## A.5 Output Requirement

Scraped data should be saved to **CSV files** for downstream use in Parts B and C. 

---

# Part B — Data Preparation & Description (20 pts)

The notebook must implement the following analytical steps.

---

## B.1 Unified Dataset

You must:

* Combine relevant variables into **one dataframe**
* Perform data cleaning and transformations
* Provide a **data dictionary**

---

## B.2 Current Season Descriptives

For the most current season, compute:

* Number of active players
* Player count by position
* Average:

  * age
  * weight
  * experience
  * salary
* Average career salary

---

## B.3 Salary Distribution Analysis

Required outputs include:

* Active players by season
* Average and variance of salary by season
* Top 10% earners (and teams)
* Bottom 10% earners (and teams)
* Middle 50% earners
* Average seasonal pay over the 10-season career window

---

## B.4 Team–Player Statistics

Must compute:

* Average team salary by season
* Average team age by season
* Experience mean and variance by team and season
* Cross-tab format (teams as rows, seasons as columns)

---

## B.5 Additional Predictors

You must identify **additional variables** from the site that help explain salary and produce summary statistics (mean, std, min, max).

---

# Part C — Data Analytics (50 pts)

---

## C.1 Clustering — k-means

Notebook must:

* Apply k-means
* Justify selected attributes
* Select and justify k
* Test stability under different initializations
* Provide business interpretation of clusters

---

## C.2 Linear Regression

Model:

* Dependent variable: salary (current season)

Must include:

* Variable selection rationale
* Interpretation of coefficients
* Statistical significance
* Business implications for players and teams
* Critical assessment of model credibility

---

## C.3 Model Diagnostics

Must address:

* Conditional mean-zero assumption (residual plot)
* Heteroskedasticity detection and remedies
* Multicollinearity diagnostics
* Method to mitigate multicollinearity if present

---

## C.4 Panel Analysis (10-season panel)

Must:

* Identify time-varying predictors
* Identify time-invariant predictors
* Consider fixed effects αᵢ
* Choose between:

  * fixed effects
  * random effects
* Provide salary recommendations to team owners

---

## C.5 Interpretation Section

You must discuss:

* Whether results are causal
* How to incorporate team cooperation effects
* What variables matter for successful draft decisions
* What additional data would be required

---

# 7. Jupyter Notebook Requirements

**Notebook path**

```text
notebooks/guided_project.ipynb
```

The notebook must:

* Follow Parts A → B → C sequentially
* Separate each major task into its own section
* Include explanatory markdown
* Run top-to-bottom without manual fixes
* Produce all required tables and figures

---

# 8. .gitignore Requirements

Minimum contents:

```gitignore
# Python
__pycache__/
*.pyc
*.pyo
*.pyd

# Virtual env
venv/
.env

# Jupyter
.ipynb_checkpoints/

# OS
.DS_Store

# Poetry
poetry.toml
```

---

---

## ✅ Status

Your technical guide is now fully aligned with the official project brief.

---

### Next high-leverage step (recommended)

If you want maximum speed, say:

> “Generate the step-by-step notebook scaffold”

and I will produce:

* exact notebook section layout
* required package list
* scraping architecture
* commit checkpoints

ready for you to execute.
