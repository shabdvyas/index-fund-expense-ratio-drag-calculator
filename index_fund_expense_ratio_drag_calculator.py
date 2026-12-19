"""Expense-ratio drag on long-term SIP wealth."""
from dataclasses import dataclass

@dataclass
class Fund:
    name: str
    expense_ratio: float       # % per year
    tracking_difference: float = 0.0  # extra lag vs index, %

def sip_future_value(monthly, gross_return, expense_ratio, tracking_difference, years):
    net_annual = gross_return - expense_ratio - tracking_difference
    r = (1 + net_annual / 100) ** (1 / 12) - 1; value = 0.0
    for _ in range(years * 12):
        value = value * (1 + r) + monthly
    return value, net_annual

def compare(monthly, gross_return, years, funds):
    rows = []
    for fund in funds:
        value, net = sip_future_value(monthly, gross_return, fund.expense_ratio,
                                      fund.tracking_difference, years)
        rows.append((fund, value, net))
    return sorted(rows, key=lambda row: -row[1])

def drag_summary(monthly, gross_return, years, cheap, costly):
    cheap_value, _ = sip_future_value(monthly, gross_return, cheap.expense_ratio,
                                      cheap.tracking_difference, years)
    costly_value, _ = sip_future_value(monthly, gross_return, costly.expense_ratio,
                                       costly.tracking_difference, years)
    invested = monthly * years * 12
    return {"invested": invested, "cheap": cheap_value, "costly": costly_value,
            "lost": cheap_value - costly_value,
            "lost_percent": (cheap_value - costly_value) / cheap_value * 100}

def inr(x): return f"Rs {x:,.0f}"

def demo():
    funds = [Fund("Index direct (0.10%)", 0.10, 0.05),
             Fund("Index regular (0.60%)", 0.60, 0.05),
             Fund("Active fund (1.80%)", 1.80, 0.0)]
    print("=== Expense Ratio Drag Calculator ===")
    print("SIP Rs 20,000/month, gross return 12%, 25 years")
    for fund, value, net in compare(20000, 12, 25, funds):
        print(f"{fund.name}: net return {net:.2f}% -> {inr(value)}")
    summary = drag_summary(20000, 12, 25, funds[0], funds[2])
    print(f"Invested {inr(summary['invested'])}; cost drag vs active fund "
          f"{inr(summary['lost'])} ({summary['lost_percent']:.1f}% of final wealth)")
    print("- Expense ratio is charged daily in NAV; small gaps compound for decades.")
    print("- Compare tracking difference too, not expense ratio alone.")

if __name__ == "__main__":
    demo()


# ---------------------------------------------------------------------------
# Practical checklist and reporting helpers
# ---------------------------------------------------------------------------
CHECKLIST = [
    "Prefer direct plans for index funds",
    "Check tracking difference over 3 years",
    "Do not churn funds for tiny cost gaps",
    "Review asset allocation yearly",
    "Costs matter most over long horizons",
]

def print_checklist():
    """Print the practical checklist for this tool."""
    print("\nPractical checklist:")
    for index, item in enumerate(CHECKLIST, start=1):
        print(f"  {index}. {item}")

def checklist_progress(done_indexes):
    """Return completion percentage for checklist items marked done."""
    if not CHECKLIST:
        return 100.0
    done = {i for i in done_indexes if 1 <= i <= len(CHECKLIST)}
    return len(done) / len(CHECKLIST) * 100

def validate_positive(label, value):
    """Shared validation helper for future extensions of this tool."""
    if value is None or value <= 0:
        raise ValueError(f"{label} must be positive")
    return value

if __name__ == "__main__":
    print_checklist()
    print(f"Checklist progress (first 2 done): {checklist_progress([1, 2]):.0f}%")
