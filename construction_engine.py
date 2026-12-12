"""Construction cost and indicative material quantity estimator."""
from config import DEFAULT_CONSTRUCTION_RATES

def estimate_construction(covered_area_sqft, floors, standard, rates=None, contingency_pct=7.0):
    if covered_area_sqft <= 0 or floors < 1:
        raise ValueError("Covered area and floors must be positive.")
    rates = rates or DEFAULT_CONSTRUCTION_RATES
    if standard not in rates:
        raise ValueError("Unknown construction standard.")
    turnkey_rate = float(rates[standard])
    grey_rate = float(rates.get("Grey Structure", 3000))
    grey = covered_area_sqft * grey_rate
    total = covered_area_sqft * turnkey_rate
    contingency = total * contingency_pct / 100
    total_with_contingency = total + contingency

    # High-level thumb-rule quantities; verify with structural drawings/BOQ.
    area = float(covered_area_sqft)
    return {
        "covered_area_sqft": area, "grey_cost_pkr": grey,
        "finishing_and_services_pkr": max(total-grey, 0),
        "base_cost_pkr": total, "contingency_pkr": contingency,
        "total_cost_pkr": total_with_contingency,
        "cement_bags_est": round(area * 0.40),
        "steel_kg_est": round(area * 3.5),
        "bricks_est": round(area * 8.0),
        "sand_cft_est": round(area * 1.2),
        "crush_cft_est": round(area * 0.9),
        "disclaimer": "Indicative planning quantities only; not an engineer-approved BOQ."
    }

def recommend_budget(budget_lakh, plot_marla, floors, standard, rates=None):
    rates = rates or DEFAULT_CONSTRUCTION_RATES
    # Planning assumption: approximate covered area per floor = 65% plot area.
    plot_area = float(plot_marla) * 225
    max_area = plot_area * 0.65 * int(floors)
    rate = float(rates.get(standard, rates["A-Class Turnkey"]))
    budget_pkr = float(budget_lakh) * 100_000
    affordable_area = budget_pkr / rate
    recommended_area = min(max_area, affordable_area)
    return {"budget_pkr": budget_pkr, "max_design_area_sqft": max_area,
            "affordable_area_sqft": affordable_area, "recommended_area_sqft": recommended_area,
            "fits_requested_design": affordable_area >= max_area,
            "estimated_cost_pkr": recommended_area * rate}
