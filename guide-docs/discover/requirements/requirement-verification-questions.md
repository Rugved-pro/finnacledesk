# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook into rules, should a rule's text include:
- **A. Only the paragraph(s) under its heading, stopping before the next heading** (Recommended)
- B. Everything from its heading to the next heading, including blank lines
- C. Everything including the heading line itself
- D. Other (please describe)

**Why A:** The docstring says "from the end of its heading to the start of the next heading", so the heading itself is not part of the text. Blank lines are just formatting.

[Answer]:

---

## Question 2: Score calculation edge cases
What should the score be if Chroma returns a negative distance (which shouldn't happen with cosine, but just in case)?
- **A. Clamp the score to 0.0 (never negative)** (Recommended)
- B. Keep it negative
- C. Raise an error
- D. Other (please describe)

**Why A:** The requirement says "kept between 0 and 1", and negative similarity doesn't make sense to show the user.

[Answer]:A

---

## Question 3: Rule ID matching in replies
When checking which rule IDs the reply mentions, should we match:
- **A. Only the exact pattern [A-Z]+-\d{3} with word boundaries (e.g., FIN-001)** (Recommended)
- B. The pattern anywhere, even inside other text
- C. Case-insensitive (fin-001 counts as FIN-001)
- D. Other (please describe)

**Why A:** The handbook uses a strict format, and word boundaries prevent false matches like "FIN-0011" being read as "FIN-001".

[Answer]:A

---

## Question 4: Order of rule IDs in found_rule_ids()
When the reply mentions the same rule ID multiple times, should we:
- **A. Return it once, at the position of its first mention** (Recommended)
- B. Return it multiple times
- C. Return it once, at the position of its last mention
- D. Other (please describe)

**Why A:** The requirement says "in the order the reply first names them", which implies deduplication using the first occurrence.

[Answer]:A

---

## Question 5: Passage limit
If the search finds fewer than TOP_K (5) rules in the index, should we:
- **A. Return however many exist (could be 0 to 4)** (Recommended)
- B. Pad with empty passages to always return 5
- C. Raise an error
- D. Other (please describe)

**Why A:** TOP_K is a maximum, and the test says "up to" TOP_K. With 12 rules total, we'll always get 5, but the function should work correctly even with smaller collections.

[Answer]:A

---

## Assumptions

1. **The handbook format is stable**: Each rule starts with `### **[ID] [Title]**` and runs until the next `###` heading. The given `RULE_ID_PATTERN` already matches this format after `clean_markdown()` processes it.

2. **Chroma returns results in distance order**: The collection's `.query()` method returns passages sorted by cosine distance, smallest (closest) first, so we don't need to re-sort.

3. **Empty rules are not expected**: The handbook has content under every heading. If a rule had no text, we'd still include it with an empty string for `text`.

4. **The index must be built before searching**: If `chroma_data/` doesn't exist, `open_collection()` will raise an error. This is already handled by the given code.

5. **One passage per rule**: Each rule gets exactly one entry in Chroma, using its full_content (the ID, title and text combined). We don't split long rules into smaller chunks.

6. **Rule IDs in metadata are correct**: When we store a rule in Chroma with ID "FIN-001", we trust that the metadata's `rule_id` field is accurate for filtering in `found_rule_ids()`.
