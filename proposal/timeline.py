"""
Module 7: Timeline Generator.

Produces a Gantt-style month-by-month activity plan. The number of months
is derived from the number of objectives (a simple, transparent heuristic:
more objectives => longer implementation phase), keeping within the
6-24 month range typical of DST/SERB early-career and core-research grants.
"""

STANDARD_PHASES = [
    'Literature Survey & Requirement Analysis',
    'Data Collection & Preprocessing',
    'System / Model Design',
    'Core Development / Implementation',
    'Testing & Evaluation',
    'Report Writing & Dissemination',
]


def generate_timeline(research):
    n_objectives = max(len(research.objective_list()), 1)
    total_months = max(6, min(24, 6 + 2 * (n_objectives - 1)))

    phases = list(STANDARD_PHASES)
    # If the project has many objectives, insert extra development months
    if total_months > len(phases):
        extra = total_months - len(phases)
        insert_at = phases.index('Core Development / Implementation') + 1
        for i in range(extra):
            phases.insert(insert_at + i, f'Core Development / Implementation (contd. {i + 2})')

    timeline = []
    for month, phase in enumerate(phases[:total_months], start=1):
        timeline.append({'month': month, 'activity': phase})
    return timeline
