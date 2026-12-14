# Decisions

## 1. A first draft I rejected
The first draft (written with Claude Code) de-duplicated ad spend with `SELECT DISTINCT`, trusting the note that the rows are exact duplicates. They aren't: the re-run rows carry ~0.4% more spend, so DISTINCT kept both. I replaced it with "first-loaded row per key": `src/fizz/views.sql` line 78, and the independent check at `evals/sql/golden_raw.sql` line 8. UK September CAC drops from £43.42 to £41.96.

## 2. Something wrong in the notes or data
> Hi Growth Analytics, data-notes.md says the 8 Sep UK ad-spend duplicates are exact. The re-run rows have ~0.4% higher spend and one extra impression, so DISTINCT leaves both in (UK September spend overstated by £1,529). Which load is right? Could you remove the other at source and update the note? Also: 12 US orders (7–30 Sep) are tagged GBP but priced at USD list prices.

## 3. The answer I wouldn't send as it stands
Q9, the budget move. Neither market hit 3.0, so the premise fails. Average ROAS can't say what a moved pound would return, and missing US Meta spend (14–16 Sep) flatters US ROAS. It needs marginal-return analysis first.
