from extract import extract, clean

# For each sample: a phrase that identifies each real obligation -> expected due date
ANSWERS = {
    "contract.pdf": {
        "design report": "2027-02-15",
        "pay each invoice": None,
        "reported defects": None,
        "60 days written notice": None,
    },
    "contract2.pdf": {
        "project plan": "2027-01-10",
        "status report": None,
        "confidential": None,
        "45 days": None,
        "final system": "2027-06-30",
        "60 days before": "2027-11-01",
    },
    "split_test.pdf": {
        "monthly status report": None,
        "security audit report": "2027-04-20",
    },
    "sow.pdf": {
        "wireframes by": "2027-03-05",
        "working dashboard": "2027-04-30",
        "40 percent": None,
        "email support": None,
    },
    "rules.pdf": {
        "client data": None,
        "security breach": None,
        "setup fee": "2027-03-10",
    },
}

# Obligations that should be suggested as repeating
MONTHLY = ["status report"]

for name, expected in ANSWERS.items():
    results = extract(name)
    found, extra, wrong_dates = set(), [], []
    for r in results:
        key = next((k for k in expected if k in clean(r["quote"]) and k not in found), None)
        if key is None:
            extra.append(r["action"])
            continue
        found.add(key)
        if r["due_date"] != expected[key]:
            wrong_dates.append((key, r["due_date"]))

    print(f"\n{name}")
    print(f"  Recall:    {len(found)}/{len(expected)}")
    print(f"  Precision: {len(found)}/{len(results)}")
    print(f"  Quotes verified: {sum(r['verified'] for r in results)}/{len(results)}")
    print(f"  Missed: {sorted(set(expected) - found)}")
    print(f"  False positives: {extra}")
    print(f"  Wrong dates: {wrong_dates}")
    print(f"  Missed 'Monthly': {[r['action'] for r in results if any(m in clean(r['quote']) for m in MONTHLY) and r['frequency'] != 'Monthly']}")
