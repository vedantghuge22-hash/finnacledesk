"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Helper function to normalize vendor names
    def normalize_vendor(vendor: str) -> str:
        return " ".join(vendor.split()).upper()
    
    # Step 2: Build set of (normalized_vendor, date) from earlier claims for O(1) duplicate lookup
    earlier_set = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    # Step 3: Parse claim's expense_date to datetime.date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 4: Normalize the claim's vendor
    normalized_vendor = normalize_vendor(claim["vendor"])
    
    # Step 5: Initialize checks list
    checks = []
    
    # Step 6: FIN-001 meal limit check
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit",
            "checked": f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}".replace(".00", ""),
            "passed": fin001_passed
        })
    else:
        # No limit known for this grade - fails the check
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit",
            "checked": f"grade {grade or '(unknown)'} has no limit in the rule card",
            "passed": False
        })
    
    # Step 7: FIN-003 deadline check
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    checks.append({
        "rule_id": "FIN-003",
        "name": "Deadline",
        "checked": f"{age_days} days old, limit {max_age_days} days",
        "passed": fin003_passed
    })
    
    # Step 8: FIN-008 duplicate check
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    checks.append({
        "rule_id": "FIN-008",
        "name": "Duplicate",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']}" + (" matches an earlier claim" if is_duplicate else " is not a duplicate"),
        "passed": not is_duplicate
    })
    
    # Step 9: Determine decision and decided_by based on check results
    # Priority: FIN-008 (duplicate) > FIN-003 (deadline) > any failure > all pass
    if is_duplicate:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif all(c["passed"] for c in checks):
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # Some check failed (like meal limit or unknown grade)
        decision = "manager_review"
        decided_by = ""
    
    # Step 10: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
