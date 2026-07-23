"""
Visualization & Charts Module (proposal/charts.py).

Uses Matplotlib to generate visual charts for:
1. Budget Allocation (Pie Chart / Bar Chart)
2. Gantt-Style Project Timeline Chart

Returns PNG image bytes that can be embedded into ReportLab PDF reports
or rendered directly on web pages as data URIs / HTTP image endpoints.
"""

import io
import matplotlib
matplotlib.use('Agg')  # Non-interactive background renderer
import matplotlib.pyplot as plt
import matplotlib.dates as mdates


def generate_budget_chart_bytes(budget_list) -> bytes:
    """Generates a pie chart of budget allocation by category."""
    if not budget_list:
        return b''

    category_totals = {}
    for item in budget_list:
        cat = item.get('category', 'Misc')
        cost = item.get('cost', 0)
        category_totals[cat] = category_totals.get(cat, 0) + cost

    labels = list(category_totals.keys())
    costs = list(category_totals.values())

    fig, ax = plt.subplots(figsize=(6, 4), dpi=150)
    fig.patch.set_facecolor('#ffffff')

    colors_palette = ['#1a3c6e', '#2563eb', '#7c3aed', '#059669', '#d97706', '#dc2626', '#4b5563']
    wedges, texts, autotexts = ax.pie(
        costs,
        labels=labels,
        autopct='%1.1f%%',
        startangle=140,
        colors=colors_palette[:len(labels)],
        textprops=dict(color="#1f2937", fontsize=9)
    )

    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_weight('bold')
        autotext.set_fontsize(8)

    ax.set_title('Budget Distribution by Category', fontsize=12, fontweight='bold', pad=12, color='#1a3c6e')
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight', dpi=150)
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def generate_gantt_chart_bytes(timeline_list) -> bytes:
    """Generates a Gantt chart visualization of the project schedule."""
    if not timeline_list:
        return b''

    fig, ax = plt.subplots(figsize=(7, 3.5), dpi=150)
    fig.patch.set_facecolor('#ffffff')

    activities = [t['activity'] for t in timeline_list]
    months = [t['month'] for t in timeline_list]

    # Plot each phase as a horizontal bar block
    y_pos = range(len(activities))
    durations = [1] * len(activities)  # Each phase active for its designated month
    start_months = [m - 1 for m in months]

    colors_list = ['#2563eb', '#3b82f6', '#60a5fa', '#7c3aed', '#8b5cf6', '#10b981', '#059669']

    ax.barh(
        y_pos,
        durations,
        left=start_months,
        height=0.5,
        align='center',
        color=[colors_list[i % len(colors_list)] for i in range(len(activities))],
        edgecolor='#1d4ed8',
        alpha=0.85
    )

    ax.set_yticks(y_pos)
    ax.set_yticklabels(activities, fontsize=8, fontweight='medium', color='#1f2937')
    ax.invert_yaxis()  # top-down view

    ax.set_xlabel('Project Duration (Months)', fontsize=9, fontweight='bold', color='#1a3c6e')
    ax.set_title('Project Execution Timeline (Gantt Schedule)', fontsize=11, fontweight='bold', pad=10, color='#1a3c6e')
    ax.set_xticks(range(0, max(months) + 1))
    ax.grid(axis='x', linestyle='--', alpha=0.5)

    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight', dpi=150)
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()
