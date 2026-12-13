# Requirements: Module 4 — Claim Decision Rules

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or requires manager review. The function applies three finance rules in code—FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate detection)—so the decision cannot be influenced by text on a receipt that tries to give the AI instructions.

## Functional Requirements

### FR-1: Meal limit check (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The rule card defines limits: grade 1 → ₹1,500, grade 2 → ₹2,000, grade 3 → ₹2,500. A claim at the exact limit passes; one rupee over goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes()` confirms ₹2,500 for grade 3 is approved. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()` confirms ₹2,501 goes to manager review with `decided_by=""` and check FIN-001 showing `passed: False`.

### FR-2: Unknown grade handling
If the employee's grade is empty or not in the meal_limit dictionary, the claim goes to manager review with `decided_by=""`, never to approval.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager()` with `grade=""` returns `decision="manager_review"`.

### FR-3: Age deadline (FIN-003)
An expense is refused if it is more than 30 calendar days old. Age is calculated as `(today - expense_date).days`. 30 days old passes, 31 days old is refused with `decided_by="FIN-003"`.

**Test:** `test_thirty_days_old_passes()` with expense_date 2026-11-09 and today 2026-12-09 is approved. `test_thirty_one_days_old_is_refused_by_fin_003()` with 2026-11-08 returns `decision="refused"` and `decided_by="FIN-003"`.

### FR-4: Duplicate detection (FIN-008)
A claim is refused if an earlier claim from the same employee has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma " equals "CAFE AROMA". Normalize vendors with `" ".join(vendor.upper().split())` and build a set of (normalized_vendor, date) pairs from `earlier_claims` once at the start, so each duplicate check is a single lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008()` confirms `"Cafe  Aroma "` on 2026-12-07 matches earlier claim `"CAFE AROMA"` on the same date, returning `decision="refused"` and `decided_by="FIN-008"`. `test_same_vendor_on_another_day_is_not_a_duplicate()` confirms the same vendor on a different date is not a duplicate.

### FR-5: Rule priority
If a claim fails multiple rules, the decision follows this priority: FIN-008 (duplicate) wins over FIN-003 (deadline) wins over FIN-001 (meal limit). A duplicate that is also late returns `decided_by="FIN-008"`.

**Test:** `test_a_duplicate_wins_over_the_deadline()` confirms a claim that is both a duplicate and 38 days old returns `decided_by="FIN-008"`.

### FR-6: Approval requires all three rules to pass
A claim is `decision="approved"` with `decided_by="AUTO-001"` only if FIN-001, FIN-003, and FIN-008 all pass. Otherwise it goes to manager review (if over the limit or no known limit) or is refused (if duplicate or late).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved()` confirms `decision="approved"` and `decided_by="AUTO-001"` with all checks showing `passed: True`.

### FR-7: Check details
Return a list of three checks, one per rule, in order FIN-001, FIN-003, FIN-008. Each check is `{"rule_id": str, "name": str, "checked": str, "passed": bool}`, where `checked` describes what was compared (e.g., "₹2,600 against the grade 3 limit of ₹2,500").

**Test:** `test_each_check_says_what_was_compared()` confirms every check has a non-empty `checked` field and a boolean `passed` field.

## Guardrails: What the system must never do

### G-1: Never call external systems from decide_claim()
The function must be pure: no AI calls, no file reads, no database queries, no clock access. Everything it needs arrives as arguments. This makes the function easy to test and impossible to fool with text on a receipt.

**How enforced:** All inputs (claim, rules, earlier_claims, today) are function arguments. The function uses only standard library datetime for date arithmetic. No imports of requests, database libraries, or AI SDKs.

### G-2: Never approve a claim that is not clearly fine
Anything uncertain or over the limit goes to `decision="manager_review"`, never to `"approved"`. For example, a grade with no limit on the rule card, or a claim one rupee over the limit.

**How enforced:** The function checks if the grade exists in `rules["meal_limit"]` before comparing the amount. If the grade is missing or the amount exceeds the limit, return `decision="manager_review"` with `decided_by=""`.

### G-3: Never compare dates as text
Dates must be parsed to `datetime.date` objects and compared using date arithmetic, not string comparison, because "2026-02-05" < "2026-11-20" alphabetically but we need the actual number of days between them.

**How enforced:** Parse `claim["expense_date"]` with `date.fromisoformat()`. Calculate age as `(today - expense_date).days` and compare as an integer.

### G-4: Never do a linear search for duplicates
If an employee has hundreds of past claims, checking each one individually for every new claim is O(n). Build a set of (vendor, date) pairs once at the start, making each duplicate check O(1).

**How enforced:** At the start of `decide_claim()`, create a set from `earlier_claims` with normalized vendors. Check if `(normalized_vendor, expense_date)` is in the set.

## Testing plan

All tests are in the locked file `tests/test_module4.py`. We pass them without changing them:

1. **Meal limit boundaries:** `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`.

2. **Unknown grade:** `test_no_known_limit_for_the_grade_goes_to_the_manager()`.

3. **Age deadline:** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`.

4. **Duplicate detection:** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`.

5. **Rule priority:** `test_a_duplicate_wins_over_the_deadline()`.

6. **All rules pass:** `test_a_claim_that_passes_all_three_rules_is_approved()`.

7. **Check details:** `test_each_check_says_what_was_compared()`.

After passing `uv run pytest tests/test_module4.py`, we also run `uv run pytest` to confirm earlier modules' tests still pass, and `uv run check.py` to confirm every line passes the project's quality checks.
