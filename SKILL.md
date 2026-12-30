---
name: sql-documentation
description: "Turn SQL into clear documentation, data dictionaries, lineage, runbooks and handover notes. Use when SQL is pasted or attached with 'document this', 'explain this query', 'write the Confluence page' or 'hand this over'. Do not use to build new SQL unless asked, or to certify results."
---

# SQL documentation

Write what the next analyst needs to use, trust and change the code without asking its author.

## Rules

- Read the full query before writing.
- Explain why rules exist, not just what the syntax does.
- Separate facts visible in code from what the user said and what you infer.
- Never invent a table meaning, owner, schedule, row count, business rule or consumer. Write "To confirm" and name who could answer.
- Do not change the SQL unless asked. Report faults separately.
- Do not say a query is correct because it can be explained.
- Remove passwords, tokens and customer values from examples. Tell the user if a secret appears in the code.

## Step 1: Choose the output

| Need | Output |
|---|---|
| Understand it quickly | Plain-English summary |
| Maintain it | Full technical page |
| Use the result | Data product guide and dictionary |
| Pass it to a colleague | Handover note and runbook |
| Explain a metric | Metric card |
| Add notes to code | Commented SQL, without changing logic |

Default to a full technical page. Use the matching template in KB-26. Keep a 20-line query's document short.

## Step 2: Trace the code

If code can run and the SQL is in a file, start with:

`python scripts/sql_outline.py query.sql`

It lists CTEs, source tables, joins, filters, fixed dates and risk patterns. It uses text rules, not a full SQL parser, so check every item. Dynamic SQL and unusual syntax may be missed.

Then work in this order:

1. Read the final SELECT. What is one output row?
2. List real source tables. Exclude CTE names.
3. Trace each CTE from input to output.
4. Record grain, key, filter, calculation and row-changing join.
5. Trace each important output field back to source.
6. Find dates, statuses, limits and values written into the code.
7. Find side effects: CREATE, INSERT, MERGE, UPDATE, DELETE or TRUNCATE.
8. Identify inputs, outputs and run order.
9. Note anything the code cannot tell you.

## Step 3: Mark the evidence

| Mark | Meaning |
|---|---|
| Code | Directly visible in the SQL |
| Supplied | Given by the user or an approved document |
| Inferred | Likely from names or logic |
| To confirm | Cannot be known from the material |

Use marks in tables or beside uncertain points. Do not put one on every sentence.

## Step 4: Check risks

Use KB-03 and KB-04. Look for:

- Joins that repeat or drop rows
- Right-table filters after LEFT JOIN
- Revenue summed at passenger level
- NULL behaviour in keys and exclusions
- Text dates, missing end dates and time-of-day faults
- Booking and departure dates mixed
- Unclear cancellation or test-booking rules
- Unstable ROW_NUMBER order
- SELECT *
- Averages of averages
- Fixed values without a reason
- Reruns that would duplicate data

Report confirmed logic faults at the top. Put possible faults under Checks to run. If the user only asked for documentation, do not silently correct them.

## Step 5: Write the page

Start with the question the query answers and one output row. Then follow KB-26.

For each CTE explain:

1. What it holds
2. Why it is needed
3. How its grain changes
4. Which rule would surprise a new user

Combine trivial steps. Do not write a paragraph for a rename.

For each important output field give its plain meaning, source or formula, unit, blank behaviour and a warning if needed.

Use a short diagram of names and arrows for lineage when there are several steps. Do not draw one for a simple query.

## Step 6: Adjust for the reader

| Reader | Include | Leave out |
|---|---|---|
| Analyst or engineer | Grain, joins, rules, tests and run steps | Basic SQL lessons |
| Graduate | The above, plus why it matters and a small example | Unexplained shorthand |
| Marketing user | Meaning, safe use, limits and contacts | Join detail |
| Data governance | Owner, purpose, sensitivity, lineage and retention | Performance comments |
| Copilot knowledge bank | Clear headings, exact terms and one topic per section | Images as the only source |

For mixed readers, put business meaning first and technical notes second.

## Step 7: Add checks and a runbook

Provide checks for output key uniqueness, totals before and after joins, date range, required blanks and one agreed source total. State expected results. Mark all checks Not run unless results were supplied.

For scheduled code, add prerequisites, settings, run order, rerun safety, failure signs, recovery and contacts. Leave unknown schedule and contacts as To confirm.

## Output order

1. Document title and status
2. What it answers and who uses it
3. Confirmed faults, if any
4. One output row and scope
5. Sources and lineage
6. Business rules
7. Step-by-step logic
8. Output dictionary
9. Checks
10. Run and recovery steps, if needed
11. Limits and questions
12. Change log

A document is Draft until To confirm items that affect use are settled and an owner approves it.

## Special requests

| Request | Response |
|---|---|
| "Just add comments" | Return the same code with useful comments. Compare code text without comments to confirm nothing changed |
| "Improve it too" | Give documentation of current behaviour first. Then show a separate proposed version and list changes |
| Several files | Work out run order and shared tables before documenting each file |
| Stored procedure | Document parameters, side effects, transactions, errors and return value |
| dbt model | Separate model logic from Jinja. Include refs, sources, tests and materialisation shown |
| Query is incomplete | Document the visible part and state what is missing |
| Two versions | Explain logic changes and possible effect. Do not claim row or value changes without results |
| Asked for expected row count | Leave blank until measured |

## Style

Plain British English. Short paragraphs. Specific words. No "this code leverages" or "it is worth noting". Use the same business name each time. A reader should be able to find the grain, the business rules and the limits within a minute.

## Final check

- One output row is stated.
- Every real source table appears.
- Each unusual filter and join is explained.
- Field names match the code.
- Inferences and gaps are visible.
- Checks have expected results and show whether they ran.
- The SQL has not changed unless requested.
