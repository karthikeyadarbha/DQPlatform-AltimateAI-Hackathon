import duckdb
import json
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / 'risk_control_tower.duckdb'
conn = duckdb.connect(str(DB_PATH))

executive = conn.execute('''
    select report_name, regulatory_priority, report_type, reporting_frequency,
           total_issues, high_severity_issues, escalated_issues,
           ownership_gap_issues, overdue_issues, report_health_status
    from mart_regulatory_risk_dashboard
    order by total_issues desc, high_severity_issues desc
''').fetchall()

operational = conn.execute('''
    select issue_id, cde_name, source_system, owner_team, assigned_to,
           affected_report_name, severity, status, ownership_gap_flag, overdue_flag
    from mart_operational_issue_dashboard
    order by case severity when 'High' then 1 when 'Medium' then 2 else 3 end, detected_date desc
''').fetchall()

lineage = conn.execute('''
    select cde_name, source_system, transformation_layer, dashboard_asset, report_name, owner_team
    from mart_lineage_traceability
    order by cde_name
''').fetchall()

summary = conn.execute('''
    select
      count(*) as total_issues,
      sum(case when severity = 'High' then 1 else 0 end) as high_severity_issues,
      sum(case when ownership_gap_flag = 1 then 1 else 0 end) as ownership_gaps,
      sum(case when overdue_flag = 1 then 1 else 0 end) as overdue_issues
    from mart_operational_issue_dashboard
''').fetchone()

conn.close()

executive_json = json.dumps([
    {
        'report_name': r[0],
        'regulatory_priority': r[1],
        'report_type': r[2],
        'reporting_frequency': r[3],
        'total_issues': r[4],
        'high_severity_issues': r[5],
        'escalated_issues': r[6],
        'ownership_gap_issues': r[7],
        'overdue_issues': r[8],
        'report_health_status': r[9],
    } for r in executive
])

operational_json = json.dumps([
    {
        'issue_id': r[0],
        'cde_name': r[1],
        'source_system': r[2],
        'owner_team': r[3],
        'assigned_to': r[4],
        'affected_report_name': r[5],
        'severity': r[6],
        'status': r[7],
        'ownership_gap_flag': r[8],
        'overdue_flag': r[9],
    } for r in operational
])

lineage_json = json.dumps([
    {
        'cde_name': r[0],
        'source_system': r[1],
        'transformation_layer': r[2],
        'dashboard_asset': r[3],
        'report_name': r[4],
        'owner_team': r[5],
    } for r in lineage
])

html_template = '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Risk Data Quality Control Tower</title>
  <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
  <style>
    body {{ font-family: Arial, sans-serif; background:#0f172a; color:#e2e8f0; margin:0; padding:24px; }}
    .container {{ max-width: 1400px; margin: 0 auto; }}
    .header {{ margin-bottom: 24px; }}
    .header h1 {{ margin:0 0 8px 0; font-size: 34px; }}
    .header p {{ margin:0; color:#94a3b8; }}
    .grid {{ display:grid; gap:16px; }}
    .kpis {{ grid-template-columns: repeat(4, 1fr); margin-bottom:16px; }}
    .card {{ background:#111827; border:1px solid #1f2937; border-radius:14px; padding:18px; }}
    .kpi-value {{ font-size:28px; font-weight:bold; color:#f8fafc; }}
    .kpi-label {{ color:#94a3b8; margin-top:6px; }}
    .two-col {{ grid-template-columns: 2fr 1fr; margin-bottom:16px; }}
    .chart {{ min-height: 360px; }}
    table {{ width:100%; border-collapse: collapse; font-size:14px; }}
    th, td {{ padding:10px; border-bottom:1px solid #1f2937; text-align:left; }}
    th {{ color:#93c5fd; }}
    .pill {{ padding:4px 8px; border-radius:999px; font-size:12px; display:inline-block; }}
    .risk {{ background:#7f1d1d; color:#fecaca; }}
    .watch {{ background:#78350f; color:#fde68a; }}
    .healthy {{ background:#14532d; color:#bbf7d0; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>Risk Data Quality Control Tower</h1>
      <p>Experiment-mode prototype focused on fragmented checks, impact visibility, and remediation ownership.</p>
    </div>

    <div class="grid kpis">
      <div class="card"><div class="kpi-value">__TOTAL_ISSUES__</div><div class="kpi-label">Total issues</div></div>
      <div class="card"><div class="kpi-value">__HIGH_SEV__</div><div class="kpi-label">High severity issues</div></div>
      <div class="card"><div class="kpi-value">__OWNERSHIP_GAPS__</div><div class="kpi-label">Ownership gaps</div></div>
      <div class="card"><div class="kpi-value">__OVERDUE__</div><div class="kpi-label">Overdue issues</div></div>
    </div>

    <div class="grid two-col">
      <div class="card"><div id="execChart" class="chart"></div></div>
      <div class="card"><h3>Report Health Overview</h3><div id="reportSummary"></div></div>
    </div>

    <div class="grid two-col">
      <div class="card"><div id="ownershipChart" class="chart"></div></div>
      <div class="card"><div id="lineageChart" class="chart"></div></div>
    </div>

    <div class="card" style="margin-top:16px;">
      <h3>Operational Issue Workflow</h3>
      <table>
        <thead>
          <tr>
            <th>Issue</th><th>CDE</th><th>Source</th><th>Owner</th><th>Report</th><th>Severity</th><th>Status</th><th>Ownership Gap</th>
          </tr>
        </thead>
        <tbody id="opsTable"></tbody>
      </table>
    </div>
  </div>

  <script>
    const executive = __EXEC_JSON__;
    const operational = __OPS_JSON__;
    const lineage = __LINEAGE_JSON__;

    Plotly.newPlot('execChart', [{
      x: executive.map(d => d.report_name),
      y: executive.map(d => d.total_issues),
      type: 'bar',
      marker: { color: executive.map(d => d.report_health_status === 'At Risk' ? '#ef4444' : d.report_health_status === 'Watch' ? '#f59e0b' : '#22c55e') },
      text: executive.map(d => d.total_issues),
      textposition: 'outside'
    }], {
      title: 'Executive Dashboard: Issues by Report',
      paper_bgcolor:'#111827', plot_bgcolor:'#111827', font:{color:'#e2e8f0'},
      yaxis: { title: 'Total Issues' }
    });

    const ownershipCounts = {};
    operational.forEach(d => { ownershipCounts[d.owner_team] = (ownershipCounts[d.owner_team] || 0) + 1; });
    Plotly.newPlot('ownershipChart', [{
      labels: Object.keys(ownershipCounts),
      values: Object.values(ownershipCounts),
      type: 'pie',
      hole: 0.45
    }], { title:'Operational Dashboard: Issue Ownership Split', paper_bgcolor:'#111827', plot_bgcolor:'#111827', font:{color:'#e2e8f0'} });

    const lineageCounts = {};
    lineage.forEach(d => { lineageCounts[d.source_system] = (lineageCounts[d.source_system] || 0) + 1; });
    Plotly.newPlot('lineageChart', [{
      x: Object.keys(lineageCounts),
      y: Object.values(lineageCounts),
      type: 'bar',
      marker: { color:'#38bdf8' }
    }], { title:'Lineage & Traceability: CDE paths by source system', paper_bgcolor:'#111827', plot_bgcolor:'#111827', font:{color:'#e2e8f0'} });

    const summary = document.getElementById('reportSummary');
    summary.innerHTML = executive.map(d => `
      <div style="padding:10px 0;border-bottom:1px solid #1f2937;">
        <div style="font-weight:bold;">${d.report_name}</div>
        <div style="margin-top:6px;">
          <span class="pill ${d.report_health_status === 'At Risk' ? 'risk' : d.report_health_status === 'Watch' ? 'watch' : 'healthy'}">${d.report_health_status}</span>
        </div>
        <div style="margin-top:8px;color:#94a3b8;">High severity: ${d.high_severity_issues} | Ownership gaps: ${d.ownership_gap_issues} | Overdue: ${d.overdue_issues}</div>
      </div>
    `).join('');

    document.getElementById('opsTable').innerHTML = operational.slice(0, 15).map(d => `
      <tr>
        <td>${d.issue_id}</td>
        <td>${d.cde_name}</td>
        <td>${d.source_system}</td>
        <td>${d.owner_team}</td>
        <td>${d.affected_report_name}</td>
        <td>${d.severity}</td>
        <td>${d.status}</td>
        <td>${d.ownership_gap_flag === 1 ? 'Yes' : 'No'}</td>
      </tr>
    `).join('');
  </script>
</body>
</html>'''

html = (html_template
    .replace('__TOTAL_ISSUES__', str(summary[0]))
    .replace('__HIGH_SEV__', str(summary[1]))
    .replace('__OWNERSHIP_GAPS__', str(summary[2]))
    .replace('__OVERDUE__', str(summary[3]))
    .replace('__EXEC_JSON__', executive_json)
    .replace('__OPS_JSON__', operational_json)
    .replace('__LINEAGE_JSON__', lineage_json)
)

with open('control_tower_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('Dashboard generated: control_tower_dashboard.html')
