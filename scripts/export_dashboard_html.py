import json
import os

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>EvidenceRank Dashboard</title>
    <style>
        :root {
            --bg: #0f172a;
            --surface: #1e293b;
            --primary: #3b82f6;
            --text: #f8fafc;
            --text-muted: #94a3b8;
            --success: #10b981;
            --error: #ef4444;
            --border: #334155;
        }
        body {
            font-family: 'Inter', -apple-system, sans-serif;
            background-color: var(--bg);
            color: var(--text);
            margin: 0;
            padding: 20px;
            display: flex;
            height: 100vh;
            box-sizing: border-box;
            overflow: hidden;
        }
        h1, h2, h3 { margin-top: 0; }
        .sidebar {
            width: 350px;
            background: var(--surface);
            border-radius: 12px;
            padding: 20px;
            display: flex;
            flex-direction: column;
            border: 1px solid var(--border);
            overflow-y: auto;
        }
        .main-content {
            flex: 1;
            margin-left: 20px;
            background: var(--surface);
            border-radius: 12px;
            padding: 30px;
            border: 1px solid var(--border);
            overflow-y: auto;
        }
        .candidate-card {
            padding: 15px;
            border-radius: 8px;
            background: rgba(255,255,255,0.05);
            margin-bottom: 10px;
            cursor: pointer;
            transition: 0.2s;
            border: 1px solid transparent;
        }
        .candidate-card:hover {
            background: rgba(255,255,255,0.1);
        }
        .candidate-card.active {
            border-color: var(--primary);
            background: rgba(59, 130, 246, 0.1);
        }
        .cand-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .cand-name { font-weight: bold; font-size: 1.1em; }
        .cand-score { 
            background: var(--primary);
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: bold;
        }
        .cand-title { color: var(--text-muted); font-size: 0.9em; margin-top: 5px; }
        
        /* Details sections */
        .section { margin-bottom: 25px; }
        .chip {
            padding: 10px 15px;
            border-radius: 6px;
            margin-bottom: 10px;
            font-size: 0.95em;
        }
        .chip.success { background: rgba(16, 185, 129, 0.15); border-left: 4px solid var(--success); }
        .chip.error { background: rgba(239, 68, 68, 0.15); border-left: 4px solid var(--error); }
        .chip.info { background: rgba(59, 130, 246, 0.15); border-left: 4px solid var(--primary); }
        
        .bar-chart {
            display: flex;
            flex-direction: column;
            gap: 10px;
        }
        .bar-row {
            display: flex;
            align-items: center;
        }
        .bar-label {
            width: 120px;
            font-size: 0.9em;
            color: var(--text-muted);
        }
        .bar-track {
            flex: 1;
            background: rgba(255,255,255,0.05);
            height: 12px;
            border-radius: 6px;
            overflow: hidden;
            margin-right: 15px;
        }
        .bar-fill {
            height: 100%;
            background: var(--primary);
            transition: width 0.5s ease;
        }
        .bar-fill.negative {
            background: var(--error);
        }
        .bar-value {
            width: 40px;
            font-size: 0.9em;
            text-align: right;
            font-weight: bold;
        }
        
        #empty-state {
            display: flex;
            height: 100%;
            align-items: center;
            justify-content: center;
            color: var(--text-muted);
            font-size: 1.2em;
        }
    </style>
</head>
<body>

    <div class="sidebar">
        <h2>EvidenceRank</h2>
        <p style="color: var(--text-muted); font-size: 0.9em; margin-top: -10px;">Top Candidates</p>
        <div id="candidate-list"></div>
    </div>

    <div class="main-content">
        <div id="empty-state">Select a candidate to view details</div>
        <div id="candidate-details" style="display: none;">
            <div class="cand-header" style="margin-bottom: 5px;">
                <h1 id="det-name"></h1>
                <div class="cand-score" style="font-size: 1.2em;" id="det-score"></div>
            </div>
            <div id="det-title" style="color: var(--text-muted); margin-bottom: 30px; font-size: 1.1em;"></div>

            <div class="section">
                <h3>Reasoning</h3>
                <p id="det-reasoning" style="line-height: 1.5;"></p>
            </div>

            <div class="section">
                <h3>Score Breakdown</h3>
                <div class="bar-chart" id="det-breakdown"></div>
            </div>

            <div class="section">
                <h3>Positives</h3>
                <div id="det-positives"></div>
            </div>

            <div class="section">
                <h3>Concerns</h3>
                <div id="det-concerns"></div>
            </div>

            <div class="section">
                <h3>Interview Probe</h3>
                <div class="chip info" id="det-probe"></div>
            </div>
        </div>
    </div>

    <script>
        const data = __INJECT_DATA_HERE__;
        
        const listEl = document.getElementById('candidate-list');
        const emptyState = document.getElementById('empty-state');
        const detailsEl = document.getElementById('candidate-details');
        
        function renderList() {
            listEl.innerHTML = '';
            data.forEach((cand, idx) => {
                const el = document.createElement('div');
                el.className = 'candidate-card';
                el.innerHTML = `
                    <div class="cand-header">
                        <span class="cand-name">${cand.rank}. ${cand.name}</span>
                        <span class="cand-score">${cand.score}</span>
                    </div>
                    <div class="cand-title">${cand.title}</div>
                `;
                el.onclick = () => {
                    document.querySelectorAll('.candidate-card').forEach(c => c.classList.remove('active'));
                    el.classList.add('active');
                    renderDetails(cand);
                };
                listEl.appendChild(el);
            });
            
            // Auto select first
            if (data.length > 0) {
                listEl.firstChild.click();
            }
        }
        
        function renderDetails(cand) {
            emptyState.style.display = 'none';
            detailsEl.style.display = 'block';
            
            document.getElementById('det-name').textContent = cand.name;
            document.getElementById('det-score').textContent = `Score: ${cand.score}`;
            document.getElementById('det-title').textContent = `${cand.title} • ${cand.location}`;
            document.getElementById('det-reasoning').textContent = cand.reasoning;
            document.getElementById('det-probe').textContent = cand.interview_question;
            
            // Breakdown
            const bdEl = document.getElementById('det-breakdown');
            bdEl.innerHTML = '';
            const maxVal = 60; // Approximate max for scaling
            
            for (const [key, val] of Object.entries(cand.score_breakdown)) {
                let absVal = Math.abs(val);
                let pct = Math.min((absVal / maxVal) * 100, 100);
                let isNeg = val < 0;
                
                bdEl.innerHTML += `
                    <div class="bar-row">
                        <div class="bar-label">${key.replace('_', ' ')}</div>
                        <div class="bar-track">
                            <div class="bar-fill ${isNeg ? 'negative' : ''}" style="width: ${pct}%"></div>
                        </div>
                        <div class="bar-value">${val}</div>
                    </div>
                `;
            }
            
            // Positives
            const posEl = document.getElementById('det-positives');
            posEl.innerHTML = cand.positives.length ? 
                cand.positives.map(p => `<div class="chip success">${p}</div>`).join('') :
                `<div class="chip" style="background: rgba(255,255,255,0.05)">No standout positives</div>`;
                
            // Concerns
            const conEl = document.getElementById('det-concerns');
            conEl.innerHTML = cand.concerns.length ? 
                cand.concerns.map(c => `<div class="chip error">${c}</div>`).join('') :
                `<div class="chip" style="background: rgba(255,255,255,0.05)">No major concerns</div>`;
        }
        
        if(data && data.length > 0) {
            renderList();
        } else {
            listEl.innerHTML = '<p>No data available.</p>';
        }
    </script>
</body>
</html>
"""

def main():
    try:
        with open("results/top_candidates.json", "r") as f:
            data = f.read()
    except FileNotFoundError:
        print("Error: results/top_candidates.json not found. Run rank.py first.")
        return
        
    html = HTML_TEMPLATE.replace("__INJECT_DATA_HERE__", data)
    
    with open("results/dashboard_preview.html", "w") as f:
        f.write(html)
        
    print("Static dashboard generated at results/dashboard_preview.html")

if __name__ == "__main__":
    main()
