---
name: sql-to-saga-streamlit
description: "Turns any SQL that reads data into a working Streamlit app that looks and works like the Saga travel website - search panel with holiday-type tabs, '90 found' result cards, sunset banner, navy and aqua, Excel downloads. Builds search and results pages, reports, media planners, monthly forecasts, marketing mix model apps and budget optimisers from tested templates, with a knowledge bank on the site's patterns, SQL, wording, charts and release. Use whenever the user shares SQL (Snowflake by default) and wants an app, dashboard, finder, planner, optimiser, simulator or something stakeholders can click through, asks for 'the Saga look', 'like our website', 'the optimiser look' or 'the same format', or says things like 'put a front end on this query'. Also use to restyle an existing Streamlit app to match, or to fix an error in one."
---

# SQL to Saga Streamlit app

Input: a SQL file. Output: a folder that runs with `streamlit run streamlit_app.py` and looks and works like the Saga travel website and the Travel Media Optimiser.

The screens are built and tested, so an app is made by changing its SQL, settings and sample data. Spend the effort on whether the numbers are right and what the page says. Leave `streamlit_app.py` alone unless the user asks for something the settings can't do: hand edits there are where apps break, and they stop the next app from matching.

`scripts/app_files.py` and `scripts/sql_reader.py` are packed data. The other scripts use them. Never open them.

## 1. Choose the template

| The user wants to | They have | Template |
|---|---|---|
| Look things up one at a time: campaigns, tours, sailings, hotels, web pages. The closest to the public website | A query with 10 or more named things | `results` |
| See what happened, compare, share figures | Any query | `report` |
| Decide how to split spend between channels | Spend and a result, by month and channel | `planner` |
| Forecast a year month by month, with phones or conversion rates in the way | A spend plan and last year's funnel | `forecast` |
| Find out what each channel really adds | Two years or more of weekly results, spend, price and promotions | `mmm` |
| Use response curves that already exist, such as an Excel optimiser | Curves by channel | `optimiser` |

`results`, `report` and `planner` are built straight from the query. "Like our website" means `results` if the query names enough individual things. With fewer than 10, build `report`, which shares the colours, banner and panel, and say why. For the last three read `references/models.md`, because they need more than one query and some modelling choices.

If the user asks for a planner or "the optimiser" but the SQL only has results, say that spend by month and channel is missing and ask for it. Don't invent spend to fill the screens: the plan would be fiction. Build the report meanwhile if it helps.

## 2. Build it

```bash
python scripts/make_app.py query.sql my-app
```

This reads the query, chooses `report` or `planner` unless told otherwise, and writes the SQL, settings and sample data. The user's query isn't rewritten: it goes inside a wrapper that picks the columns the app needs and groups by month. Temp tables and `SET` variables are folded in. Options: `--kind results|report|planner`, `--item campaign_name` for the column with one card per value, `--result bookings` to choose what a plan is built on, `--columns a,b,c` for `SELECT *`.

It guesses from names and expressions, so read what it prints and check it against the SQL:

- **Date, Filters, Adds up, Rates.** Is each column in the right list? A number with an unusual name can land in Filters. Fix `queries/*.sql` and `settings.py` together, since names must match.
- **FIX FIRST: POSSIBLE DOUBLE COUNTING.** Take it as true until you have shown it isn't. A join that repeats rows inflates every total, and an app makes a wrong number look official. Group each table before joining, and tell the user how far out the original was if you can.
- **LEFT OUT.** Averages, distinct people, running totals and IDs don't survive filtering. If one matters, change the inner query to return its two parts, add it to `MEASURES` with `add` and `over`, and tell the user what you changed. Personal data stays out unless they say the app needs it.
- **NOTE** and **TO DO.** Settle each one, or tell the user it's open.

If it prints "Not built", the reason follows. For SQL it can't read, use `new_app.py report my-app` and write the query by hand. Statements that change data are never run or wrapped.

Ask the user only when the answer changes the build and the SQL doesn't show it, such as whether revenue or bookings should drive a plan. Otherwise choose, and say what you chose.

## 3. Finish the words

Read the page for the template first: `references/KB-36-Search-and-Results-Page.md`, `references/report.md` or `references/planner.md`.

- **`settings.py`**: clear every "TO DO" and "Say here". How results are credited to channels, and what counts as a booking, decide what the figures mean. If the SQL doesn't show it, ask, or write that it isn't confirmed.
- **`QUESTION`** is the page heading. Replace the automatic one with a question a person would ask, such as "Which campaigns get people to book?".
- **`demo_data.py`** holds invented figures. Make them plausible for this subject. Never put real figures in it, because it travels with the app.
- Never build SQL with f-strings, because a value could then run as SQL. Use `:name` binds, with values in `PARAMS`.

## 4. Check it

```bash
python scripts/check_app.py my-app
```

Nothing can be installed here and Streamlit isn't available, so this checks the files, the settings, the SQL column names and the sums, and lists anything still to fill in. **It doesn't run the page.** Say so in the handover, and ask the user to run `python test_app.py` and look at every tab on a laptop, or in Snowflake. If they send screenshots, look for headings that don't match the chart, cut-off labels and leftover wording. Work out one headline figure separately from the sample data and compare.

The tests check the sums hold together. They can't tell whether the SQL counts the right thing, so give the user one or two totals to compare with a report they already trust.

## 5. Deliver

Send the app folder as a zip, without `__pycache__` or `secrets.toml`. Include the `.streamlit` folder. In the message, say:

- How to run it on sample data and live. Both are in the app's `README.md`.
- What you changed in the SQL, and anything that can't be totalled.
- For anything that plans or forecasts: which channels have assumed curves, and that it shows credit, not proof of cause.
- That the page hasn't been run and the SQL hasn't been run on Snowflake.

For connecting or hosting, read `references/snowflake.md`. Real figures don't belong on public GitHub or Streamlit Community Cloud.

## Knowledge bank

Read the one the job needs, not all of them.

| When | Read in `references/` |
|---|---|
| Matching the website, or adding a new part to a page | `KB-35-Saga-Website-Patterns.md`, `design.md` |
| Building or changing a results page | `KB-36-Search-and-Results-Page.md` |
| Writing or fixing the SQL | `KB-37-SQL-Patterns-for-Travel-Apps.md` |
| What a figure means, or whether it is agreed | `KB-01-Metric-Definitions.md` |
| Which tables and naming rules | `KB-02-Data-Sources-and-SQL-Conventions.md` |
| Figures look odd | `KB-03-Known-Data-Issues.md`, `KB-04-Checking-Standards.md` |
| Campaigns, and how bookings are credited | `KB-22-Campaign-Metrics-and-Crediting.md` |
| Past decisions | `KB-10-Decisions-Lessons-and-Examples.md` |
| Headings, labels and claims | `KB-38-Words-on-the-Page.md` |
| Adding or changing a chart | `KB-39-Choosing-Charts.md` |
| Before sharing | `KB-40-Checks-and-Release.md`, `snowflake.md` |
| An error or a wrong figure | `KB-41-Errors-and-Fixes.md` |
| An example of the whole job | `KB-42-Worked-Examples.md` |

Entries marked Confirm aren't settled. Say so, and never present one as fact. If knowledge and the user disagree, go with the user and say what differs.

## House rules

- The financial year runs February to January. "Last year" in a planner is the latest 12 finished months.
- Compare the same months a year earlier. Unfinished months are left out, because half a month looks like a collapse.
- FTB, STB and RPT are first-time, second-time and repeat bookers. Spell them out using `NAMES`.
- £ and UK formats, plain British English, no filler.
- The app should feel like the site to a colleague, not pass for it. No offers, prices to book, sign-up or log-in forms, and no photos, awards or wave artwork copied from the site.
- Don't draw or imitate the Saga logo. If the user saves the official file as `logo.svg` or `logo.png` in the app folder, the header uses it.
- To restyle an existing Streamlit app, start an app with `new_app.py report`, copy its `look.py`, `style.css`, `figtree.woff2` and `.streamlit` folder across, rebuild its page with the blocks in `references/design.md`, and leave its calculations as they are.
