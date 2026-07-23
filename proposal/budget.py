"""
Module 6: Budget Generator.

Rule-based estimator that scales standard DST/SERB budget-head amounts
based on project domain and duration. This mirrors how PIs draft an
indicative budget before submission — categories are fixed by typical
government grant heads, and amounts are heuristically scaled by domain
(e.g. hardware-heavy IoT projects vs. compute-heavy AI projects) and by the
number of objectives (proxy for project scope/complexity).
"""

BASE_ITEMS = [
    {'item': 'Laptop / Workstation', 'category': 'Equipment', 'base_cost': 70000},
    {'item': 'Cloud Computing / GPU Credits', 'category': 'Equipment', 'base_cost': 25000},
    {'item': 'Software Licenses / API Subscriptions', 'category': 'Software', 'base_cost': 10000},
    {'item': 'Dataset Acquisition', 'category': 'Data', 'base_cost': 5000},
    {'item': 'Internet & Connectivity', 'category': 'Contingency', 'base_cost': 8000},
    {'item': 'Conference / Travel for Dissemination', 'category': 'Travel', 'base_cost': 30000},
    {'item': 'Human Resources (Project Fellow, per year)', 'category': 'Human Resources', 'base_cost': 240000},
    {'item': 'Contingency (Miscellaneous)', 'category': 'Miscellaneous', 'base_cost': 15000},
]

DOMAIN_MULTIPLIERS = {
    'iot': {'Equipment': 1.6, 'Data': 1.0},
    'hardware': {'Equipment': 1.8},
    'agriculture': {'Equipment': 1.3, 'Data': 1.2},
    'healthcare': {'Data': 1.5, 'Software': 1.2},
    'ai': {'Equipment': 1.2, 'Software': 1.3},
    'nlp': {'Software': 1.3},
    'cybersecurity': {'Software': 1.4},
}


def generate_budget(research):
    """
    Returns a list of {item, category, cost} dicts and a total.
    Amounts are in INR, as per DST/SERB proposal convention.
    """
    domain_lower = research.domain.lower()
    n_objectives = max(len(research.objective_list()), 1)
    scope_factor = 1 + 0.1 * (n_objectives - 1)  # more objectives -> slightly larger budget

    active_multipliers = {}
    for key, mult_map in DOMAIN_MULTIPLIERS.items():
        if key in domain_lower:
            for cat, m in mult_map.items():
                active_multipliers[cat] = max(active_multipliers.get(cat, 1.0), m)

    budget = []
    for entry in BASE_ITEMS:
        multiplier = active_multipliers.get(entry['category'], 1.0) * scope_factor
        cost = round(entry['base_cost'] * multiplier, -2)  # round to nearest 100
        budget.append({
            'item': entry['item'],
            'category': entry['category'],
            'cost': int(cost),
        })
    return budget


def budget_total(budget_list):
    return sum(item['cost'] for item in budget_list)
