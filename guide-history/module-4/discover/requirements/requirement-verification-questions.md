# Requirements Verification Questions — Module 4

## Question 1: Date comparison boundary behavior
When checking the 30-day deadline (FIN-003), if today is 2026-12-09:
- An expense dated 2026-11-09 is exactly 30 days old
- An expense dated 2026-11-08 is 31 days old

Should the age calculation be **inclusive** of both dates (counting both the expense date and today)?

**A.** Yes, count both dates: 30 days old passes, 31 days old fails (recommended)  
**B.** No, count only the days between: use a different calculation  
**C.** Use business days instead of calendar days  
**D.** Other (please describe)

**Why I recommend A:** The rule card says "max_age_days: 30 calendar_days", and the test `test_thirty_days_old_passes()` confirms that an expense from 2026-11-09 (exactly 30 days before 2026-12-09) should pass. This means we calculate age as `(today - expense_date).days` and check `age <= 30`.

[Answer]:A


## Question 2: Empty or missing grade handling
If an employee's grade is an empty string `""` or not in the meal_limit dictionary (e.g., grade "4" or "unknown"):

**A.** Send to manager_review with decided_by="" (recommended)  
**B.** Refuse the claim with a specific rule_id  
**C.** Use a default meal limit  
**D.** Other (please describe)

**Why I recommend A:** The docstring says "anything not clearly fine goes to 'manager_review', never to 'approved': for example a claim over the limit, or a grade with no limit on the rule card." The test `test_no_known_limit_for_the_grade_goes_to_the_manager()` confirms this with grade="".

[Answer]:A


## Question 3: Vendor normalization for duplicate detection
To compare vendors "Cafe  Aroma" and "CAFE AROMA" (ignoring capitals and extra spaces):

**A.** Convert to uppercase and collapse all whitespace to single spaces: `" ".join(vendor.upper().split())` (recommended)  
**B.** Convert to lowercase and remove all whitespace: `vendor.lower().replace(" ", "")`  
**C.** Use a fuzzy matching algorithm  
**D.** Other (please describe)

**Why I recommend A:** The docstring says vendors match "ignoring capitals and extra spaces", and the test shows `"Cafe  Aroma "` (with trailing space and double space) matching `"CAFE AROMA"`. Using `.upper().split()` then joining handles both leading/trailing spaces and multiple internal spaces.

[Answer]:A


## Question 4: Order of rule checks when multiple rules fail
If a claim is both a duplicate (FIN-008) and past the deadline (FIN-003):

**A.** Return FIN-008 (duplicate check wins) (recommended)  
**B.** Return FIN-003 (deadline check wins)  
**C.** Return both rule IDs  
**D.** Other (please describe)

**Why I recommend A:** The docstring says the rules are checked "in this order: FIN-001, FIN-003, FIN-008" and to return "refused with decided_by 'FIN-008' if a duplicate, else 'FIN-003' if past the deadline". The test `test_a_duplicate_wins_over_the_deadline()` explicitly confirms FIN-008 takes precedence.

[Answer]:A


## Question 5: Check structure for the returned dictionary
Each check in the "checks" list should include:

**A.** `{"rule_id": str, "name": str, "checked": str, "passed": bool}` (recommended)  
**B.** Only `{"rule_id": str, "passed": bool}`  
**C.** Additional fields like "details" or "reason"  
**D.** Other (please describe)

**Why I recommend A:** The docstring specifies "Each check is `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`". The test `test_each_check_says_what_was_compared()` verifies that every check has a non-empty `checked` field and a boolean `passed` field.

[Answer]:A


## Question 6: What happens after all three rules pass
When FIN-001 (meal limit), FIN-003 (deadline), and FIN-008 (no duplicate) all pass:

**A.** Return decision="approved" with decided_by="AUTO-001" (recommended)  
**B.** Return decision="approved" with decided_by="" (empty string)  
**C.** Still send to manager_review as a safety measure  
**D.** Other (please describe)

**Why I recommend A:** The docstring says "approved with decided_by 'AUTO-001' only if all three rules pass", and the test `test_a_claim_that_passes_all_three_rules_is_approved()` confirms this exact behavior.

[Answer]:A


---

## Assumptions

Based on the code I've read and the tests, I'm making these assumptions:

1. **Function is pure:** `decide_claim()` has no side effects. It doesn't read files, make API calls, or access the database. All inputs arrive as function arguments.

2. **Date format:** The `expense_date` in the claim dictionary is a string in "YYYY-MM-DD" format (e.g., "2026-12-07"), which I'll parse to a `datetime.date` object for comparison.

3. **Earlier claims structure:** Each item in `earlier_claims` is a dictionary with at least `{"vendor": str, "expense_date": str}`. The expense_date is also in "YYYY-MM-DD" format.

4. **Rule execution order matters:** Even though we return all three checks in the result, the decision logic follows the priority: duplicates refuse first (FIN-008), then deadline (FIN-003), then meal limit (FIN-001) determines approval vs. manager_review.

5. **Performance expectation:** The duplicate check should use a set built once from `earlier_claims`, making each lookup O(1) rather than O(n), which matters if an employee has hundreds of past claims.

6. **String fields may have extra whitespace:** Based on the normalization examples, I should handle vendor names that may have leading/trailing spaces or multiple consecutive spaces.

7. **Amount is already a number:** The claim dictionary has `amount` as a float or int, not a string that needs parsing.
