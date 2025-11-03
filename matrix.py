"""
Innovation Radar - Complete Web Application
A real-time innovation tracking platform with AI-powered project classification

Requirements:
pip install flask flask-cors requests beautifulsoup4 textblob nltk

Run: python innovation_radar.py
Access: http://localhost:5000
"""

from flask import Flask, jsonify, request, render_template_string, send_file
import io
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except Exception:
    MATPLOTLIB_AVAILABLE = False
from flask_cors import CORS
import random
import re
from datetime import datetime, timedelta
from textblob import TextBlob
import json

app = Flask(__name__)
CORS(app)

# Simulated database (in production, use PostgreSQL/MongoDB)
PROJECTS_DB = {}

# NLP-based Impact & Feasibility Classifier
class InnovationClassifier:
    """AI/NLP classifier for project impact and feasibility"""
    
    IMPACT_KEYWORDS = {
        'high': ['revolutionary', 'breakthrough', 'disruptive', 'transformative', 'billion', 'market leader', 'paradigm shift'],
        'medium': ['innovative', 'improved', 'enhanced', 'competitive', 'growth', 'expansion'],
        'low': ['incremental', 'minor', 'update', 'maintenance', 'routine']
    }
    
    FEASIBILITY_KEYWORDS = {
        'high': ['proven', 'tested', 'ready', 'production', 'deployed', 'commercial', 'available'],
        'medium': ['development', 'pilot', 'prototype', 'testing', 'beta'],
        'low': ['research', 'concept', 'theoretical', 'experimental', 'exploratory']
    }
    
    @staticmethod
    def analyze_text(text):
        """Analyze text using NLP to determine sentiment and keywords"""
        blob = TextBlob(text.lower())
        sentiment = blob.sentiment.polarity
        return sentiment, text.lower()
    
    @classmethod
    def classify_impact(cls, description, investment='0'):
        """Classify project impact (0-100) based on description and investment"""
        sentiment, text = cls.analyze_text(description)
        
        score = 50  # Base score
        
        # Sentiment analysis contribution
        score += sentiment * 20
        
        # Keyword matching
        for keyword in cls.IMPACT_KEYWORDS['high']:
            if keyword in text:
                score += 10
        for keyword in cls.IMPACT_KEYWORDS['medium']:
            if keyword in text:
                score += 5
        for keyword in cls.IMPACT_KEYWORDS['low']:
            if keyword in text:
                score -= 10
        
        # Investment analysis
        investment_value = float(re.sub(r'[^\d.]', '', investment.replace('B', '000').replace('M', '')))
        if investment_value > 1000:
            score += 15
        elif investment_value > 100:
            score += 10
        
        return max(0, min(100, score))
    
    @classmethod
    def classify_feasibility(cls, description, timeline, status):
        """Classify project feasibility (0-100) based on multiple factors"""
        sentiment, text = cls.analyze_text(description)
        
        score = 50  # Base score
        
        # Status-based scoring
        status_scores = {
            'production': 90,
            'beta': 75,
            'development': 60,
            'prototype': 50,
            'research': 35,
            'concept': 20
        }
        for key, value in status_scores.items():
            if key in status.lower():
                score = value
                break
        
        # Keyword matching
        for keyword in cls.FEASIBILITY_KEYWORDS['high']:
            if keyword in text:
                score += 8
        for keyword in cls.FEASIBILITY_KEYWORDS['medium']:
            if keyword in text:
                score += 4
        for keyword in cls.FEASIBILITY_KEYWORDS['low']:
            if keyword in text:
                score -= 8
        
        # Timeline analysis
        if 'Q1' in timeline or 'Q2' in timeline:
            score += 10
        elif 'Q3' in timeline or 'Q4' in timeline:
            score += 5
        
        return max(0, min(100, score))

# Simulated API fetchers
class DataFetcher:
    """Simulates fetching data from various sources"""
    
    @staticmethod
    def fetch_company_projects(company_name):
        """Simulate fetching from news APIs, patents, press releases"""
        # In production: integrate with real APIs like NewsAPI, USPTO, company RSS feeds
        # Use a deterministic random generator seeded by company name so results differ per company
        rnd = random.Random(company_name)
        cname = company_name.strip()
        cl = cname.lower()

        # Pre-built templates for well-known companies
        templates = {
            'tesla': [
                ('Electric Semi', 'Next-gen electric semi truck with autonomous platooning for logistics', 'Automotive/EV', 'Q4 2026', '$2.0B', 'Prototype', 'https://images.unsplash.com/photo-1511910849309-1a8f7f0f5c6b?w=400'),
                ('Powerwall Grid Integration', 'Distributed energy storage and smart grid integration for residential and commercial use', 'Energy/Storage', 'Q1 2026', '$1.2B', 'Development', 'https://images.unsplash.com/photo-1509395176047-4a66953fd231?w=400'),
                ('Autopilot V5', 'Full self-driving stack with edge inference optimizations and redundancy', 'Autonomy/Software', 'Q3 2025', '$600M', 'Beta', 'https://images.unsplash.com/photo-1502877338535-766e1452684a?w=400')
            ],
            'apple': [
                ('AR Glasses', 'Augmented reality headset for immersive experiences and productivity', 'Hardware/AR', 'Q2 2026', '$1.5B', 'Development', 'https://images.unsplash.com/photo-1526178615524-6e6d7f1f1b6b?w=400'),
                ('Health Sensor Suite', 'Wearable biosensors for continuous health monitoring and alerts', 'Health/Devices', 'Q1 2026', '$800M', 'Prototype', 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400'),
                ('Privacy Cloud', 'On-device privacy-preserving cloud services for photos and messages', 'Cloud/Privacy', 'Q4 2025', '$400M', 'Beta', 'https://images.unsplash.com/photo-1498050108023-c5249f4df085?w=400')
            ],
            'google': [
                ('Large Multimodal Model', 'Next-generation generative model spanning text, image, and audio with low-latency serving', 'AI/ML', 'Q3 2025', '$3.5B', 'Development', 'https://images.unsplash.com/photo-1555949963-aa79dcee981d?w=400'),
                ('Quantum Advantage Demo', 'Demonstration of quantum algorithms for optimization problems', 'Quantum/Research', 'Q4 2028', '$500M', 'Research', 'https://images.unsplash.com/photo-1496307042754-b4aa456c4a2d?w=400'),
                ('Project Loon 2.0', 'Wide-area connectivity via high-altitude platforms', 'Connectivity', 'Q2 2027', '$1.0B', 'Prototype', 'https://images.unsplash.com/photo-1508610048659-a06c7f6b27e6?w=400')
            ],
            'microsoft': [
                ('Azure Autonomous DB', 'Self-managing cloud DB for OLTP/OLAP with built-in AI ops', 'Cloud/Database', 'Q2 2026', '$900M', 'Beta', 'https://images.unsplash.com/photo-1555066931-4365d14bab8c?w=400'),
                ('HoloLens Enterprise', 'AR for enterprise workflows and remote assistance', 'Hardware/AR', 'Q3 2025', '$350M', 'Production', 'https://images.unsplash.com/photo-1545239351-1141bd82e8a6?w=400'),
                ('Developer AI Copilot', 'Code-generation and assistant tools integrated into IDEs and CI/CD', 'AI/Developer Tools', 'Q1 2025', '$600M', 'Production', 'https://images.unsplash.com/photo-1526378721446-4f2b3dfb0e5b?w=400')
            ],
            'amazon': [
                ('Autonomous Warehouse Fleet', 'Robotic pick-and-pack with multi-robot coordination', 'Robotics/Logistics', 'Q3 2026', '$1.8B', 'Prototype', 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400'),
                ('Project Kuiper Expansion', 'Low-earth orbit broadband for underserved regions', 'Space/Connectivity', 'Q4 2027', '$2.2B', 'Development', 'https://images.unsplash.com/photo-1462331940025-496dfbfc7564?w=400'),
                ('Retail Personalization AI', 'Hyper-personalized shopping experiences with real-time recommendation systems', 'Retail/AI', 'Q1 2025', '$450M', 'Production', 'https://images.unsplash.com/photo-1523475496153-3d6cc3e4d5d9?w=400')
            ]
        }

        # find a matching template key
        chosen_templates = None
        for key in templates:
            if key in cl:
                chosen_templates = templates[key]
                break

        projects = []
        if chosen_templates:
            for tpl in chosen_templates:
                name, desc, cat, timeline, invest, status, img = tpl
                projects.append({
                    'name': f'{cname} {name}' if name and cname.lower() not in name.lower() else name,
                    'description': desc,
                    'category': cat,
                    'timeline': timeline,
                    'investment': invest,
                    'status': status,
                    'image': img,
                    'sources': [f'{cname} Press Release', f'Industry Journal', f'Patent {rnd.randint(1000,9999)}']
                })
        else:
            # Generic generation influenced by company name: choose sectors
            sectors = ['AI/Software', 'Cloud/Infrastructure', 'Energy/Infrastructure', 'Robotics/Logistics', 'Health/Devices', 'Quantum/Hardware']
            base_words = ['Platform', 'Initiative', 'Solution', 'Suite', 'Framework', 'Infrastructure']
            for i in range(6):
                sector = rnd.choice(sectors)
                word = rnd.choice(base_words)
                name = f'{cname} {sector.split("/")[0]} {word}'
                desc = f'{rnd.choice(["Innovative","Advanced","Experimental","Proven"]) } {sector.split("/")[0].lower()} {rnd.choice(["solution","platform","service"])} focusing on {rnd.choice(["scalability","performance","security","user experience"]) }.'
                timeline = f'Q{rnd.randint(1,4)} {2025 + rnd.randint(0,5)}'
                invest_amt = rnd.choice([f'${rnd.randint(10,99)}M', f'${rnd.randint(1,9)}B', f'${rnd.randint(100,999)}M'])
                status = rnd.choice(['Research', 'Prototype', 'Development', 'Beta', 'Production'])
                img = f'https://images.unsplash.com/photo-{rnd.randint(1500000000,1650000000)}?w=400'
                projects.append({
                    'name': name,
                    'description': desc,
                    'category': sector,
                    'timeline': timeline,
                    'investment': invest_amt,
                    'status': status,
                    'image': img,
                    'sources': [f'{cname} Blog', f'Industry Source', f'Patent {rnd.randint(1000,9999)}']
                })

        # Apply NLP classification
        classifier = InnovationClassifier()
        for project in projects:
            project['impact'] = classifier.classify_impact(
                project['description'], 
                project.get('investment', '0')
            )
            project['feasibility'] = classifier.classify_feasibility(
                project['description'],
                project.get('timeline', ''),
                project.get('status', '')
            )
            project['id'] = rnd.randint(10000, 99999)
            # Generate detailed metrics (use rnd for deterministic values per company)
            project['details'] = {
                'marketSize': f'${rnd.randint(5, 50)}B by {2028 + rnd.randint(0,2)}',
                'competitors': rnd.sample(['Google', 'Microsoft', 'Amazon', 'Meta', 'Apple', 'IBM'], 3),
                'keyMetrics': [
                    {'label': 'Market Penetration', 'value': f'{rnd.randint(10, 80)}%'},
                    {'label': 'ROI Projection', 'value': f'{rnd.randint(150, 400)}%'},
                    {'label': 'Time to Market', 'value': f'{rnd.randint(6, 36)} months'}
                ]
            }

        return projects


# Metrics generation and visualization data
class MetricsGenerator:
    """Generates high-level innovation metrics and timeseries for a company.
    Uses deterministic RNG seeded by company name so results are repeatable for demos.
    """
    @staticmethod
    def parse_investment(inv_str, rnd=None):
        if not inv_str:
            return 0
        s = str(inv_str).upper().replace('$', '').strip()
        try:
            if 'B' in s:
                return float(s.replace('B','')) * 1000
            if 'M' in s:
                return float(s.replace('M',''))
            return float(re.sub(r'[^\d.]','', s))
        except Exception:
            # fallback to random-ish small value
            return (rnd.random() * 50) if rnd else 10

    @classmethod
    def compute_metrics(cls, company_name, projects):
        rnd = random.Random(company_name or 'demo-metrics')
        metrics = {}

        # Idea generation: number of projects (and a small random delta for 'ideas in pipeline')
        idea_count = len(projects)
        pipeline_delta = rnd.randint(0, 10)
        metrics['ideaGeneration'] = idea_count
        metrics['ideasInPipeline'] = pipeline_delta

        # R&D investment: sum of investments (in $M); convert B -> 1000M
        total_rd = 0.0
        for p in projects:
            total_rd += cls.parse_investment(p.get('investment', ''), rnd)
        metrics['rdInvestmentM'] = round(total_rd, 1)

        # Avg time-to-market (months) from details.keyMetrics where label contains 'Time to Market'
        ttm_vals = []
        for p in projects:
            try:
                for km in p.get('details', {}).get('keyMetrics', []):
                    if 'Time to Market' in km.get('label', ''):
                        m = re.sub(r'[^0-9]', '', km.get('value',''))
                        if m:
                            ttm_vals.append(int(m))
            except Exception:
                continue
        metrics['avgTimeToMarketMonths'] = int(sum(ttm_vals)/len(ttm_vals)) if ttm_vals else rnd.randint(6,24)

        # Adoption rate - simulated deterministic percentage
        metrics['adoptionRatePct'] = rnd.randint(10, 75)

        # Avg ROI from details.keyMetrics where label contains 'ROI'
        roi_vals = []
        for p in projects:
            try:
                for km in p.get('details', {}).get('keyMetrics', []):
                    if 'ROI' in km.get('label', ''):
                        v = re.sub(r'[^0-9]', '', km.get('value',''))
                        if v:
                            roi_vals.append(int(v))
            except Exception:
                continue
        metrics['avgROI'] = int(sum(roi_vals)/len(roi_vals)) if roi_vals else rnd.randint(50, 300)

        # Build timeseries for the last 8 quarters for idea generation and rd investment
        quarters = []
        now = datetime.now()
        # go back 7 quarters + current
        for q in range(7, -1, -1):
            dt = now - timedelta(days=90 * q)
            q_label = f'Q{((dt.month-1)//3)+1} {dt.year}'
            quarters.append(q_label)

        ts_ideas = []
        ts_rd = []
        # seed-based variation
        for i, q in enumerate(quarters):
            factor = 1 + (rnd.random() - 0.4) * 0.3
            ts_ideas.append(max(0, int( (idea_count / max(1, len(quarters))) * factor + rnd.randint(0,3) )))
            ts_rd.append(round(max(0.0, (metrics['rdInvestmentM'] / max(1, len(quarters))) * factor), 1))

        metrics['quarters'] = quarters
        metrics['tsIdeas'] = ts_ideas
        metrics['tsRdInvestmentM'] = ts_rd

        # simple breakdown by category
        cat_counts = {}
        for p in projects:
            c = p.get('category','Other')
            cat_counts[c] = cat_counts.get(c, 0) + 1
        metrics['categoryBreakdown'] = [{'category': k, 'count': v} for k,v in cat_counts.items()]

        return metrics

# API Routes
@app.route('/')
def index():
    """Serve the main application"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/search', methods=['POST'])
def search_company():
    """Search for company projects"""
    data = request.json
    company_name = data.get('company', '').strip()
    
    if not company_name:
        return jsonify({'error': 'Company name required'}), 400
    
    # Fetch and cache projects
    if company_name not in PROJECTS_DB:
        projects = DataFetcher.fetch_company_projects(company_name)
        PROJECTS_DB[company_name] = {
            'projects': projects,
            'last_updated': datetime.now().isoformat()
        }
    
    return jsonify({
        'company': company_name,
        'projects': PROJECTS_DB[company_name]['projects'],
        'last_updated': PROJECTS_DB[company_name]['last_updated']
    })

@app.route('/api/project/<int:project_id>', methods=['GET'])
def get_project_details(project_id):
    """Get detailed project information"""
    for company_data in PROJECTS_DB.values():
        for project in company_data['projects']:
            if project['id'] == project_id:
                return jsonify(project)
    
    return jsonify({'error': 'Project not found'}), 404

@app.route('/api/refresh/<company>', methods=['POST'])
def refresh_data(company):
    """Force refresh company data"""
    projects = DataFetcher.fetch_company_projects(company)
    PROJECTS_DB[company] = {
        'projects': projects,
        'last_updated': datetime.now().isoformat()
    }
    return jsonify({'status': 'refreshed', 'count': len(projects)})


# Matplotlib image endpoint (returns PNG)
@app.route('/matplotlib/plot')
def matplotlib_plot():
    """Generate a simple Matplotlib scatter of Feasibility vs Impact for a company.
    Query param: company (optional) - if not provided, uses a demo company.
    """
    if not MATPLOTLIB_AVAILABLE:
        return jsonify({'error': 'matplotlib not available on server'}), 501

    company = request.args.get('company', '').strip()

    # Prefer cached projects, otherwise generate fresh sample
    if company and company in PROJECTS_DB:
        projects = PROJECTS_DB[company]['projects']
    elif company:
        projects = DataFetcher.fetch_company_projects(company)
    else:
        projects = DataFetcher.fetch_company_projects('Demo')

    # Prepare data
    xs = [p.get('feasibility', 0) for p in projects]
    ys = [p.get('impact', 0) for p in projects]
    labels = [p.get('name', '') for p in projects]

    def quadrant_color(im, fe):
        if im >= 60 and fe >= 60:
            return '#4CAF50'
        if im >= 60 and fe < 60:
            return '#FF9800'
        if im < 60 and fe >= 60:
            return '#2196F3'
        return '#9E9E9E'

    colors = [quadrant_color(i, f) for i, f in zip(ys, xs)]

    # Plot
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(xs, ys, c=colors, s=120, edgecolors='k')
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_xlabel('Feasibility (0-100)')
    ax.set_ylabel('Impact (0-100)')
    ax.set_title(f'Innovation Snapshot — {company or "Demo"}')
    ax.grid(True, linestyle='--', alpha=0.4)

    # Annotate points (shorten names)
    for x, y, lab in zip(xs, ys, labels):
        short = lab if len(lab) <= 20 else lab[:18] + '...'
        ax.annotate(short, (x, y), textcoords="offset points", xytext=(0,8), ha='center', fontsize=8)

    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format='png', dpi=100)
    plt.close(fig)
    buf.seek(0)
    return send_file(buf, mimetype='image/png')


@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    """Return computed innovation metrics for a company
    Query param: company
    """
    company = request.args.get('company', '').strip()
    if not company:
        return jsonify({'error': 'company param required'}), 400

    # ensure projects exist
    if company not in PROJECTS_DB:
        PROJECTS_DB[company] = {
            'projects': DataFetcher.fetch_company_projects(company),
            'last_updated': datetime.now().isoformat()
        }

    projects = PROJECTS_DB[company]['projects']
    metrics = MetricsGenerator.compute_metrics(company, projects)
    return jsonify({'company': company, 'metrics': metrics})

# HTML Template with embedded React
HTML_TEMPLATE = '''{% raw %}
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Innovation Radar - AI-Powered Innovation Tracking</title>
    <script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
    <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        /* Corporate MNC styling */
        :root{
            --brand-1: #0b5cff; /* primary blue */
            --brand-2: #0b7a5f; /* accent green */
            --muted: #6b7280;
            --card-bg: #ffffff;
            --surface: #f6f8fb;
            --glass: rgba(255,255,255,0.9);
            --radius: 14px;
        }
        *{box-sizing:border-box;margin:0;padding:0}
        body{
            font-family: 'Segoe UI', Roboto, -apple-system, 'Helvetica Neue', Arial;
            background: linear-gradient(180deg,#eef5ff 0%, #f8fbff 100%);
            color:#111827;
            -webkit-font-smoothing:antialiased;
        }
        #root{min-height:100vh;padding:40px 20px}
        .container{max-width:1280px;margin:0 auto}

        /* Header */
        .header{
            background:var(--glass);
            border-radius:var(--radius);
            padding:22px 28px;
            display:flex;
            align-items:center;
            justify-content:space-between;
            gap:18px;
            box-shadow:0 8px 30px rgba(11,92,255,0.06);
            margin-bottom:28px;
        }
        .brand {
            display:flex;align-items:center;gap:14px
        }
        .logo {
            width:56px;height:56px;border-radius:12px;background:linear-gradient(135deg,var(--brand-1),#6b5bff);display:flex;align-items:center;justify-content:center;color:white;font-weight:800;font-size:20px;box-shadow:0 6px 18px rgba(11,92,255,0.12)
        }
        .title {font-size:20px;font-weight:700;color:#0f172a}
        .subtitle {color:var(--muted);font-size:13px}

        /* Header controls */
        .header-controls{display:flex;align-items:center;gap:12px}
        .search-box{display:flex;gap:12px;align-items:center}
        .search-input{padding:10px 14px;border-radius:10px;border:1px solid #e6eefc;min-width:320px;background:var(--surface)}
        .btn{padding:10px 16px;border-radius:10px;border:none;cursor:pointer;font-weight:600}
        .btn-primary{background:var(--brand-1);color:white}
        .btn-secondary{background:white;border:1px solid rgba(11,92,255,0.08);color:var(--brand-1)}

        /* Results card */
        .results-section{background:transparent;padding:0}
        .company-header{display:flex;align-items:center;justify-content:space-between;margin-bottom:18px}
        .company-info{display:flex;gap:14px;align-items:center}
        .company-avatar{width:72px;height:72px;border-radius:14px;background:linear-gradient(135deg,var(--brand-1),#2bb3ff);display:flex;align-items:center;justify-content:center;color:white;font-weight:800;font-size:18px}
        .company-name{font-size:20px;font-weight:700}
        .last-updated{color:var(--muted);font-size:13px}

        .matrix-container{background:var(--card-bg);border-radius:12px;padding:20px;box-shadow:0 6px 20px rgba(15,23,42,0.04)}
        .matrix-title{font-weight:700;color:#0f172a;margin-bottom:14px}

        /* Matplotlib snapshot toolbar */
        .snapshot-toolbar{display:flex;justify-content:flex-end;gap:8px;margin-bottom:12px}
        .snapshot-toolbar .mini-btn{padding:8px 10px;border-radius:8px;background:#f3f6ff;border:1px solid rgba(11,92,255,0.06);cursor:pointer}

        /* Project cards */
        .projects-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;margin-top:18px}
        .project-card{background:var(--card-bg);border-radius:12px;overflow:hidden;border:1px solid #f0f3ff;transition:transform .18s,box-shadow .18s;padding-bottom:12px}
        .project-card:hover{transform:translateY(-6px);box-shadow:0 14px 40px rgba(15,23,42,0.07)}
        .project-image{width:100%;height:180px;object-fit:cover;border-bottom:1px solid #f3f6ff}
        .project-content{padding:14px}
        .project-name{font-size:16px;font-weight:700;color:#0f172a;margin-bottom:6px}
        .project-description{color:var(--muted);font-size:13px;line-height:1.5;margin-bottom:10px}
        .project-meta{display:flex;flex-wrap:wrap;gap:10px;color:var(--muted);font-size:13px}
        .quadrant-badge{padding:6px 10px;border-radius:999px;font-weight:600;font-size:12px}

        /* Modal */
        .modal{background:rgba(6,11,20,0.6)}
        .modal-content{max-width:900px}

        @media (max-width:880px){
            .search-input{min-width:150px}
            .company-avatar{width:56px;height:56px}
    }
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
            margin-top: 10px;
        }
        .modal {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(0,0,0,0.7);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 1000;
            padding: 20px;
        }
        .modal-content {
            background: white;
            border-radius: 20px;
            max-width: 900px;
            width: 100%;
            max-height: 90vh;
            overflow-y: auto;
            position: relative;
        }
        .modal-header {
            position: sticky;
            top: 0;
            background: white;
            padding: 30px;
            border-bottom: 2px solid #e0e0e0;
            display: flex;
            justify-content: space-between;
            align-items: start;
            z-index: 1;
        }
        .close-btn {
            background: #f5f5f5;
            border: none;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.3s;
        }
        .close-btn:hover {
            background: #e0e0e0;
        }
        .modal-body {
            padding: 30px;
        }
        .detail-section {
            margin-bottom: 30px;
        }
        .detail-title {
            font-size: 1.3em;
            font-weight: 700;
            margin-bottom: 15px;
            color: #333;
        }
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
        }
        .metric-card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 12px;
            text-align: center;
        }
        .metric-label {
            color: #666;
            font-size: 0.9em;
            margin-bottom: 8px;
        }
        .metric-value {
            font-size: 1.5em;
            font-weight: 700;
            color: #667eea;
        }
        .sources-list {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }
        .source-tag {
            background: #f0f0f0;
            padding: 8px 15px;
            border-radius: 20px;
            font-size: 0.9em;
            display: flex;
            align-items: center;
            gap: 5px;
        }
        .loading {
            text-align: center;
            padding: 60px 20px;
            color: white;
            font-size: 1.2em;
        }
        .spinner {
            border: 4px solid rgba(255,255,255,0.3);
            border-top: 4px solid white;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 20px auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    .error {
            background: #ff4444;
            color: white;
            padding: 15px 20px;
            border-radius: 12px;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <div id="root"></div>

    <script type="text/babel">
        const { useState, useEffect } = React;

        function InnovationRadar() {
            const [company, setCompany] = useState('');
            const [searchedCompany, setSearchedCompany] = useState('');
            const [projects, setProjects] = useState([]);
            const [loading, setLoading] = useState(false);
            const [error, setError] = useState('');
            const [selectedProject, setSelectedProject] = useState(null);
            const [lastUpdated, setLastUpdated] = useState('');

            const getQuadrant = (impact, feasibility) => {
                if (impact >= 60 && feasibility >= 60) return { name: 'Quick Win', color: '#4CAF50' };
                if (impact >= 60 && feasibility < 60) return { name: 'Moonshot', color: '#FF9800' };
                if (impact < 60 && feasibility >= 60) return { name: 'Incremental', color: '#2196F3' };
                return { name: 'Time Waster', color: '#9E9E9E' };
            };

            const searchCompany = async () => {
                if (!company.trim()) return;
                
                setLoading(true);
                setError('');
                
                try {
                    const response = await fetch('/api/search', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ company: company.trim() })
                    });
                    
                    const data = await response.json();
                    
                    if (response.ok) {
                        setProjects(data.projects);
                        setSearchedCompany(data.company);
                        setLastUpdated(data.last_updated);
                        renderMatrix(data.projects);
                        // fetch and render metrics
                        try {
                            const metResp = await fetch(`/api/metrics?company=${encodeURIComponent(data.company)}`);
                            const metJson = await metResp.json();
                            if (metResp.ok) {
                                renderMetrics(metJson.metrics);
                            }
                        } catch (e) { /* ignore metrics errors */ }
                        // refresh matplotlib snapshot
                        try {
                            const img = document.getElementById('matplotlib-snapshot');
                            const dl = document.getElementById('download-snapshot');
                            const url = `/matplotlib/plot?company=${encodeURIComponent(data.company)}&t=${Date.now()}`;
                            if (img) img.src = url;
                            if (dl) dl.href = url;
                        } catch (e) { /* ignore */ }
                    } else {
                        setError(data.error || 'Failed to fetch data');
                    }
                } catch (err) {
                    setError('Network error. Please try again.');
                } finally {
                    setLoading(false);
                }
            };

            const refreshData = async () => {
                if (!searchedCompany) return;
                
                setLoading(true);
                try {
                    const response = await fetch(`/api/refresh/${searchedCompany}`, {
                        method: 'POST'
                    });
                    const data = await response.json();
                    await searchCompany();
                } catch (err) {
                    setError('Failed to refresh data');
                } finally {
                    setLoading(false);
                }
            };

            const renderMatrix = (projectsData) => {
                const trace = {
                    x: projectsData.map(p => p.feasibility),
                    y: projectsData.map(p => p.impact),
                    mode: 'markers+text',
                    type: 'scatter',
                    text: projectsData.map(p => p.name.substring(0, 15)),
                    textposition: 'top center',
                    marker: {
                        size: 15,
                        color: projectsData.map(p => getQuadrant(p.impact, p.feasibility).color),
                        line: { width: 2, color: 'white' }
                    },
                    hovertemplate: '<b>%{text}</b><br>Impact: %{y}<br>Feasibility: %{x}<extra></extra>'
                };

                const layout = {
                    title: 'Innovation Matrix',
                    xaxis: { 
                        title: 'Feasibility (Tech Readiness) →', 
                        range: [0, 100],
                        gridcolor: '#e0e0e0'
                    },
                    yaxis: { 
                        title: 'Impact (Market Value) →', 
                        range: [0, 100],
                        gridcolor: '#e0e0e0'
                    },
                    shapes: [
                        { type: 'line', x0: 60, x1: 60, y0: 0, y1: 100, line: { dash: 'dash', color: '#999' } },
                        { type: 'line', x0: 0, x1: 100, y0: 60, y1: 60, line: { dash: 'dash', color: '#999' } }
                    ],
                    annotations: [
                        { x: 80, y: 80, text: 'Quick Win', showarrow: false, font: { size: 14, color: '#4CAF50' } },
                        { x: 30, y: 80, text: 'Moonshot', showarrow: false, font: { size: 14, color: '#FF9800' } },
                        { x: 80, y: 30, text: 'Incremental', showarrow: false, font: { size: 14, color: '#2196F3' } },
                        { x: 30, y: 30, text: 'Time Waster', showarrow: false, font: { size: 14, color: '#9E9E9E' } }
                    ],
                    hovermode: 'closest',
                    plot_bgcolor: '#fafafa',
                    paper_bgcolor: 'white'
                };

                Plotly.newPlot('matrix-plot', [trace], layout, { responsive: true });
            };

            // Render metrics: KPI cards and charts
            const renderMetrics = (metrics) => {
                if (!metrics) return;
                const kdiv = document.getElementById('kpi-cards');
                if (!kdiv) return;
                kdiv.innerHTML = '';

                const makeCard = (label, value, hint) => {
                    const el = document.createElement('div');
                    el.className = 'metric-card';
                    el.style.textAlign = 'left';
                    el.innerHTML = `<div style="color:#666;font-size:0.9em;margin-bottom:6px">${label}</div><div style="font-size:1.4em;font-weight:800;color:#0b5cff">${value}</div>${hint?`<div style="color:#888;font-size:0.85em;margin-top:6px">${hint}</div>`:''}`;
                    return el;
                };

                kdiv.appendChild(makeCard('Idea Generation', metrics.ideaGeneration, `${metrics.ideasInPipeline} in pipeline`));
                kdiv.appendChild(makeCard('R&D Investment', `$${metrics.rdInvestmentM}M`, 'Total committed (approx)'));
                kdiv.appendChild(makeCard('Avg Time-to-market', `${metrics.avgTimeToMarketMonths} months`, 'Average across projects'));
                kdiv.appendChild(makeCard('Adoption Rate', `${metrics.adoptionRatePct}%`, 'Simulated adoption'));
                kdiv.appendChild(makeCard('Avg ROI', `${metrics.avgROI}%`, 'Projected ROI'));

                // Timeseries chart (ideas + rd)
                const tsEl = document.getElementById('ts-chart');
                if (tsEl) {
                    Plotly.newPlot(tsEl, [
                        { x: metrics.quarters, y: metrics.tsIdeas, name: 'Ideas (count)', type: 'bar', marker: { color: '#667eea' } },
                        { x: metrics.quarters, y: metrics.tsRdInvestmentM, name: 'R&D Investment ($M)', type: 'scatter', yaxis: 'y2', marker: { color: '#0b5cff' } }
                    ], {
                        title: 'Ideas & R&D Investment (last 8 quarters)',
                        xaxis: { tickangle: -45 },
                        yaxis: { title: 'Ideas' },
                        yaxis2: { title: 'R&D ($M)', overlaying: 'y', side: 'right' },
                        legend: { orientation: 'h' },
                        margin: { t: 40 }
                    }, { responsive: true });
                }

                // Category breakdown (donut)
                const catEl = document.getElementById('cat-chart');
                if (catEl) {
                    const cats = metrics.categoryBreakdown || [];
                    const labels = cats.map(c => c.category);
                    const vals = cats.map(c => c.count);
                    Plotly.newPlot(catEl, [{ values: vals, labels: labels, type: 'pie', hole: .45, textinfo: 'label+percent' }], { title: 'Projects by Category' }, { responsive: true });
                }
            };

            return (
                <div className="container">
                    <div className="header">
                        <div className="brand">
                            <div className="logo">IR</div>
                            <div>
                                <div className="title">Innovation Radar</div>
                                <div className="subtitle">AI-Powered Innovation Tracking & Analysis Platform</div>
                            </div>
                        </div>

                        <div className="header-controls">
                            <div className="search-box">
                                <input
                                    type="text"
                                    className="search-input"
                                    placeholder="Enter company name (e.g., Tesla, Apple, Google)..."
                                    value={company}
                                    onChange={(e) => setCompany(e.target.value)}
                                    onKeyPress={(e) => e.key === 'Enter' && searchCompany()}
                                />
                                <button className="btn btn-primary" onClick={searchCompany} disabled={loading}>
                                    {loading ? '⏳' : '🔍'} Search
                                </button>
                            </div>
                            <button className="btn btn-secondary">Sign in</button>
                        </div>
                    </div>

                    {loading && (
                        <div className="loading">
                            <div className="spinner"></div>
                            <p>Analyzing innovations with AI/NLP...</p>
                        </div>
                    )}

                    {error && (
                        <div className="error">❌ {error}</div>
                    )}

                    {projects.length > 0 && !loading && (
                        <div className="results-section">
                            <div className="company-header">
                                <div>
                                    <h2 className="company-name">{searchedCompany}</h2>
                                    <p className="last-updated">Last updated: {new Date(lastUpdated).toLocaleString()}</p>
                                </div>
                                <button className="btn btn-secondary" onClick={refreshData}>
                                    🔄 Refresh Data
                                </button>
                            </div>

                            <div className="matrix-container">
                                <h3 className="matrix-title">Interactive Innovation Matrix</h3>
                                <div id="matrix-plot" style={{ width: '100%', height: '500px' }}></div>
                                <div style={{ marginTop: '20px' }}>
                                    <div className="snapshot-toolbar">
                                        <div style={{ color: '#475569', fontWeight: 600, alignSelf: 'center' }}>Matplotlib Snapshot</div>
                                        <div>
                                            <a id="download-snapshot" className="mini-btn" href="/matplotlib/plot" download>
                                                ⬇️ Download
                                            </a>
                                        </div>
                                    </div>
                                    <div style={{ textAlign: 'center' }}>
                                        <img id="matplotlib-snapshot" src="/matplotlib/plot" alt="Snapshot" style={{ maxWidth: '100%', borderRadius: '12px', boxShadow: '0 8px 30px rgba(0,0,0,0.08)' }} />
                                    </div>
                                </div>
                                {/* KPI Dashboard */}
                                <div style={{ marginTop: '28px' }}>
                                    <h3 className="matrix-title">Innovation Metrics</h3>
                                    <div id="kpi-cards" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '14px', marginTop: '12px' }}>
                                        {/* KPI cards populated by JS */}
                                    </div>

                                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 420px', gap: '18px', marginTop: '18px' }}>
                                        <div id="ts-chart" style={{ background: 'white', borderRadius: '12px', padding: '14px' }}></div>
                                        <div id="cat-chart" style={{ background: 'white', borderRadius: '12px', padding: '14px' }}></div>
                                    </div>
                                </div>
                                <div className="legend">
                                    <div className="legend-item">
                                        <div className="legend-color" style={{ background: '#4CAF50' }}></div>
                                        <span>Quick Win (High Impact + High Feasibility)</span>
                                    </div>
                                    <div className="legend-item">
                                        <div className="legend-color" style={{ background: '#FF9800' }}></div>
                                        <span>Moonshot (High Impact + Low Feasibility)</span>
                                    </div>
                                    <div className="legend-item">
                                        <div className="legend-color" style={{ background: '#2196F3' }}></div>
                                        <span>Incremental (Low Impact + High Feasibility)</span>
                                    </div>
                                    <div className="legend-item">
                                        <div className="legend-color" style={{ background: '#9E9E9E' }}></div>
                                        <span>Time Waster (Low Impact + Low Feasibility)</span>
                                    </div>
                                </div>
                            </div>

                            <div className="projects-grid">
                                {projects.map(project => {
                                    const quadrant = getQuadrant(project.impact, project.feasibility);
                                    return (
                                        <div key={project.id} className="project-card" onClick={() => setSelectedProject(project)}>
                                            <img src={project.image} alt={project.name} className="project-image" />
                                            <div className="project-content">
                                                <h3 className="project-name">{project.name}</h3>
                                                <p className="project-description">{project.description}</p>
                                                <div className="project-meta">
                                                    <div className="meta-item">
                                                        📅 {project.timeline}
                                                    </div>
                                                    <div className="meta-item">
                                                        💰 {project.investment}
                                                    </div>
                                                    <div className="meta-item">
                                                        🏷️ {project.category}
                                                    </div>
                                                    <div className="meta-item">
                                                        ⚡ {project.status}
                                                    </div>
                                                </div>
                                                <div className="quadrant-badge" style={{ background: quadrant.color, color: 'white' }}>
                                                    {quadrant.name}
                                                </div>
                                            </div>
                                        </div>
                                    );
                                })}
                            </div>
                        </div>
                    )}

                    {selectedProject && (
                        <div className="modal" onClick={() => setSelectedProject(null)}>
                            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                                <div className="modal-header">
                                    <div>
                                        <h2 className="project-name">{selectedProject.name}</h2>
                                        <p style={{ color: '#666', marginTop: '5px' }}>{selectedProject.category}</p>
                                    </div>
                                    <button className="close-btn" onClick={() => setSelectedProject(null)}>
                                        ✕
                                    </button>
                                </div>
                                <div className="modal-body">
                                    <img src={selectedProject.image} alt={selectedProject.name} 
                                         style={{ width: '100%', height: '300px', objectFit: 'cover', borderRadius: '12px', marginBottom: '30px' }} />
                                    
                                    <div className="detail-section">
                                        <h3 className="detail-title">📝 Overview</h3>
                                        <p style={{ color: '#666', lineHeight: '1.8', fontSize: '1.05em' }}>
                                            {selectedProject.description}
                                        </p>
                                    </div>

                                    <div className="detail-section">
                                        <h3 className="detail-title">📊 Key Metrics</h3>
                                        <div className="metrics-grid">
                                            <div className="metric-card">
                                                <div className="metric-label">Impact Score</div>
                                                <div className="metric-value">{selectedProject.impact}/100</div>
                                            </div>
                                            <div className="metric-card">
                                                <div className="metric-label">Feasibility Score</div>
                                                <div className="metric-value">{selectedProject.feasibility}/100</div>
                                            </div>
                                            <div className="metric-card">
                                                <div className="metric-label">Investment</div>
                                                <div className="metric-value">{selectedProject.investment}</div>
                                            </div>
                                            <div className="metric-card">
                                                <div className="metric-label">Launch Timeline</div>
                                                <div className="metric-value">{selectedProject.timeline}</div>
                                            </div>
                                        </div>
                                    </div>

                                    <div className="detail-section">
                                        <h3 className="detail-title">🎯 Project Intelligence</h3>
                                        <div className="metrics-grid">
                                            {selectedProject.details.keyMetrics.map((metric, idx) => (
                                                <div key={idx} className="metric-card">
                                                    <div className="metric-label">{metric.label}</div>
                                                    <div className="metric-value">{metric.value}</div>
                                                </div>
                                            ))}
                                        </div>
                                        <div style={{ marginTop: '20px', padding: '20px', background: '#f8f9fa', borderRadius: '12px' }}>
                                            <p><strong>Market Size:</strong> {selectedProject.details.marketSize}</p>
                                            <p style={{ marginTop: '10px' }}><strong>Key Competitors:</strong> {selectedProject.details.competitors.join(', ')}</p>
                                        </div>
                                    </div>

                                    <div className="detail-section">
                                        <h3 className="detail-title">📰 Sources & References</h3>
                                        <div className="sources-list">
                                            {selectedProject.sources.map((source, idx) => (
                                                <div key={idx} className="source-tag">
                                                    🔗 {source}
                                                </div>
                                            ))}
                                        </div>
                                    </div>

                                    <div className="detail-section">
                                        <h3 className="detail-title">💡 Classification</h3>
                                        <div style={{ padding: '20px', background: getQuadrant(selectedProject.impact, selectedProject.feasibility).color, 
                                                    color: 'white', borderRadius: '12px', fontSize: '1.2em', fontWeight: '600', textAlign: 'center' }}>
                                            {getQuadrant(selectedProject.impact, selectedProject.feasibility).name} Project
                                        </div>
                                        <p style={{ marginTop: '15px', color: '#666', lineHeight: '1.6' }}>
                                            This project has been classified using advanced NLP analysis of its description, investment level, 
                                            development status, and timeline. The AI evaluates market disruption potential, technical feasibility, 
                                            and competitive positioning to determine its innovation quadrant.
                                        </p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            );
        }

        ReactDOM.render(<InnovationRadar />, document.getElementById('root'));
    </script>
</body>
</html>
{% endraw %}'''

if __name__ == '__main__':
    print("=" * 60)
    print("🎯 INNOVATION RADAR - Starting Server")
    print("=" * 60)
    print("\n📡 Server running at: http://localhost:5000")
    print("\n🔍 Features:")
    print("  ✓ Real-time company innovation tracking")
    print("  ✓ AI/NLP-powered impact & feasibility analysis")
    print("  ✓ Interactive 2x2 Innovation Matrix visualization")
    print("  ✓ Detailed project cards with metrics")
    print("  ✓ Live data refresh capability")
    print("\n💡 Try searching: Tesla, Apple, Google, Microsoft, Amazon")
    print("\n⚠️  Note: This demo uses simulated data. In production:")
    print("   - Connect to real APIs (NewsAPI, USPTO, RSS feeds)")
    print("   - Integrate PostgreSQL/MongoDB database")
    print("   - Deploy with Gunicorn/uWSGI + Nginx")
    print("   - Add authentication & rate limiting")
    print("=" * 60)
    print("\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)