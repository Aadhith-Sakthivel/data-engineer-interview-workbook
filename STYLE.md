# Series Style Sheet

Applies to both volumes and to all repository code.

## Question formats
- **Standard:** heading `Question N · Title` (+ `[CLARIFY]` if applicable); `Difficulty: … Topic: …`; problem;
  `Think First`; `Answer`; `Worked Solution`; `Why This Works`; `Common Mistake`;
  `Production Scenario` (optional); `Interview Takeaway` (one line + one "Likely follow-up").
- **Rapid-fire:** `Question N · Title`; question; **Answer.** (≤ ~130 words); **Remember:** one line.
- **Behavioral:** evaluating; STAR framework; generic example (labeled); "Make it yours".

## Labels
- Difficulty: `Easy`, `Medium`, `Hard`. Rapid-fire questions are Easy unless marked.
- `Dialect note` for engine-specific behavior. Name only engines verified by execution or vendor docs.
- Cross-references: "Chapter N" within a volume; "Vol. 2, Chapter N" across volumes.

## Terminology
- data-quality check (not "DQ check" in prose); lakehouse (lower case); Spark SQL (the SQL
  dialect) vs PySpark (the Python API); `NULL` in code font when it means the SQL value.
- US English spelling.

## Code
- ANSI SQL by default; every printed query must exist in `vol*/chNN/` and pass `verify/`.
- Max 64 characters per line in anything printed.
- Print a result once; describe broken-query output in prose unless the output is the lesson.

## Scenarios
- Generic enterprise patterns only. No employer, client, project or dataset details.
- Never state or imply the author personally experienced a scenario.
