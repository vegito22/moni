"""Quick smoke test for the categorization pipeline."""

from categorizer import categorize_transaction, rule_lookup

# --- Rule-based tests (no model needed) ---
print("=== Rule Lookup Tests ===\n")

rule_cases = [
    ("STARBUCKS #12345", "Coffee"),
    ("NETFLIX.COM", "Subscriptions"),
    ("UBER EATS 03/15", "Restaurants"),
    ("UBER TRIP ABC", "Transit"),
    ("AMAZON.COM*1A2B3C", "Shopping"),
    ("GEICO AUTOPAY", "Fees"),
    ("UNITED AIRLINES 016", "Travel"),
    ("WHOLE FOODS MKT #123", "Groceries"),
    ("COMCAST CABLE 800-934", "Utilities"),
    ("SHELL OIL 57442", "Transit"),
    ("AMAZON PRIME*2K384", "Subscriptions"),
]

passed = 0
for tx, expected in rule_cases:
    cat, conf, alt = categorize_transaction(tx)
    status = "PASS" if cat == expected and conf == 1.0 else "FAIL"
    if status == "PASS":
        passed += 1
    print(f"  [{status}] {tx:30s} -> {cat} (expected {expected})")

print(f"\nRules: {passed}/{len(rule_cases)} passed\n")

# --- Model inference test (requires trained model) ---
print("=== Model Inference Test ===\n")

model_cases = [
    ("OLIVE GARDEN #1234 CHICAGO IL", "Restaurants"),
    ("76 GAS STATION BERKELEY CA", "Transit"),
    ("AMC THEATRES #1234", "Other"),
    ("SCE EDISON ONLINE PMT", "Utilities"),
    ("ZARA USA 5TH AVE NYC", "Shopping"),
    ("BEST WESTERN PLUS", "Travel"),
    ("FARMERS INSURANCE PMT", "Fees"),
    ("WIRE TRANSFER FEE", "Fees"),
]

try:
    correct = 0
    for tx, expected in model_cases:
        cat, conf, alt = categorize_transaction(tx)
        ok = cat == expected
        correct += int(ok)
        mark = "OK" if ok else "XX"
        print(f"  [{mark}] {tx:30s} -> {cat:15s} (conf={conf:.2f}, alt={alt}, expected={expected})")
    print(f"\nModel: {correct}/{len(model_cases)} correct")
except Exception as e:
    print(f"  Skipped (model not available): {e}")
