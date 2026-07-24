"""
Генерація єдиного інтерактивного HTML-файлу з деревом Коллатца для бази даних рецепції «Одіссеї».
Усі дані вбудовано в HTML, не потрібні додаткові файли.
"""

import json
import numpy as np
from collections import defaultdict

# ============================================================
# 1. ДАНІ
# ============================================================

EPISODE_NAMES = {
    0: "Ціла поема",
    1: "Телемахія",
    2: "Каліпсо",
    3: "Навсікая",
    4: "Кікони",
    5: "Лотофаги",
    6: "Поліфем",
    7: "Еол",
    8: "Лестригони",
    9: "Кірка",
    10: "Некія (Аїд)",
    11: "Сирени",
    12: "Скілла / Харибда",
    13: "Худоба Геліоса",
    14: "Евмей",
    15: "Впізнав. Телемахом",
    16: "Жебрак у палаці",
    17: "Сон Пенелопи",
    18: "Шрам",
    19: "Випр. луком",
    20: "Розправа",
    21: "Впізнав. Пенелопи",
    22: "Примирення",
}

LINK_TYPE_WEIGHTS = {"A": 2.0, "B": 1.0, "B*": 1.0, "C": 0.0, "D": -1.0, "R": 0.0, "∅": -2.0}

OMEGA_COLORS = {
    "STABLE": "#2ecc71",
    "METASTABLE": "#f1c40f",
    "CHAOTIC": "#e74c3c",
    "∅": "#95a5a6",
}

LINK_COLORS = {
    "A": "#2ecc71",
    "B": "#3498db",
    "B*": "#9b59b6",
    "C": "#f39c12",
    "D": "#e74c3c",
    "R": "#1abc9c",
    "∅": "#95a5a6",
}

CONFIDENCE_SCORES = {
    "дуже низька": 0.1,
    "низька": 0.25,
    "низька-середня": 0.35,
    "середня": 0.5,
    "середня-висока": 0.65,
    "висока": 0.75,
    "дуже висока": 1.0,
    "н/д": 0.3,
}

# ============================================================
# 2. ЗАВАНТАЖЕННЯ ДАНИХ
# ============================================================

def load_data():
    try:
        with open("experiments/collatz/data/odyssey_reception.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ Файл odyssey_reception.json не знайдено.")
        return []

def compute_omega(records):
    if not records:
        return "∅"
    weights = []
    for rec in records:
        base = LINK_TYPE_WEIGHTS.get(rec.get("link_type", "C"), 0.0)
        conf = rec.get("confidence", "середня")
        bonus = 0.5 if conf in ["висока", "дуже висока"] else 0.0
        weights.append(base + bonus)
    avg = sum(weights) / len(weights)
    if avg >= 1.0:
        return "STABLE"
    elif avg >= 0.0:
        return "METASTABLE"
    else:
        return "CHAOTIC"

# ============================================================
# 3. ПОБУДОВА ДАНИХ ДЛЯ ВІЗУАЛІЗАЦІЇ
# ============================================================

def build_visualization_data(data):
    episodes = defaultdict(list)
    for rec in data:
        episodes[rec.get("seed_episode", 0)].append(rec)

    episode_omega = {}
    for seed, recs in episodes.items():
        episode_omega[seed] = compute_omega(recs)

    # Вузли
    nodes = []
    edges = []

    # Корінь
    root_id = "root"
    nodes.append({
        "id": root_id,
        "label": "Гомер",
        "sub": "Одіссея (~750 до н.е.)",
        "type": "root",
        "omega": "ROOT",
        "color": "#2c3e50",
        "size": 50,
        "year": -750,
        "count": 0
    })

    # Епізоди
    for seed, recs in episodes.items():
        if seed == 0:
            continue
        omega = episode_omega[seed]
        node_id = f"ep_{seed}"
        nodes.append({
            "id": node_id,
            "label": EPISODE_NAMES.get(seed, str(seed)),
            "sub": f"Ω = {omega} ({len(recs)} записів)",
            "type": "episode",
            "omega": omega,
            "color": OMEGA_COLORS.get(omega, "#95a5a6"),
            "size": 25 + len(recs) * 0.8,
            "year": -750,
            "count": len(recs),
            "seed": seed
        })
        edges.append((root_id, node_id))

    # Твори
    work_count = 0
    for seed, recs in episodes.items():
        if seed == 0:
            continue
        parent_id = f"ep_{seed}"
        for rec in recs:
            work_count += 1
            work_id = f"work_{work_count}"
            title = rec.get("work_title", "Невідомий твір")
            author = rec.get("author", "")
            year_str = rec.get("year", "")
            link_type = rec.get("link_type", "C")
            confidence = rec.get("confidence", "середня")
            conf_score = CONFIDENCE_SCORES.get(confidence, 0.5)

            year = None
            if year_str:
                try:
                    year_clean = ''.join(c for c in year_str if c.isdigit() or c == '-')
                    if year_clean:
                        year = int(year_clean.split('-')[0]) if '-' in year_clean else int(year_clean)
                except ValueError:
                    year = None

            short_title = title[:35] + "…" if len(title) > 35 else title
            label = short_title
            if author and year_str:
                label += f"\\n{author}, {year_str}"
            elif author:
                label += f"\\n{author}"

            nodes.append({
                "id": work_id,
                "label": label,
                "sub": f"тип {link_type}, впевненість: {confidence}",
                "type": "work",
                "link_type": link_type,
                "color": LINK_COLORS.get(link_type, "#bdc3c7"),
                "size": 10 + conf_score * 12,
                "year": year,
                "author": author,
                "title": title,
                "confidence": conf_score
            })
            edges.append((parent_id, work_id))

    return nodes, edges

# ============================================================
# 4. ОБЧИСЛЕННЯ ПОЗИЦІЙ
# ============================================================

def compute_positions(nodes, edges, mode="tree"):
    pos = {}
    if mode == "tree":
        # Ієрархічне розташування
        root_id = None
        for n in nodes:
            if n["type"] == "root":
                root_id = n["id"]
                pos[root_id] = (0, 0)
                break

        eps_by_omega = {"STABLE": [], "METASTABLE": [], "CHAOTIC": []}
        for n in nodes:
            if n["type"] == "episode":
                eps_by_omega[n["omega"]].append(n["id"])

        radius_map = {"STABLE": 5.5, "METASTABLE": 8.0, "CHAOTIC": 10.5}

        for omega, ep_ids in eps_by_omega.items():
            if not ep_ids:
                continue
            radius = radius_map.get(omega, 7.0)
            n_eps = len(ep_ids)
            start_angle = np.radians(150)
            end_angle = np.radians(30)
            if n_eps == 1:
                angles = [(start_angle + end_angle) / 2]
            else:
                angles = np.linspace(start_angle, end_angle, n_eps)
            for i, ep_id in enumerate(ep_ids):
                angle = angles[i]
                pos[ep_id] = (radius * np.cos(angle), radius * np.sin(angle))

        work_parents = {}
        for edge in edges:
            if edge[1].startswith("work_"):
                work_parents[edge[1]] = edge[0]

        for work_id, parent_id in work_parents.items():
            if parent_id not in pos:
                continue
            px, py = pos[parent_id]
            siblings = [w for w, p in work_parents.items() if p == parent_id]
            idx = siblings.index(work_id) if work_id in siblings else 0
            total = len(siblings)
            angle = np.radians(20 + idx * 40) if total > 1 else np.radians(45)
            radius = 1.2 + 0.3 * (idx % 3)
            pos[work_id] = (px + radius * np.cos(angle), py + radius * np.sin(angle))

        return pos

    elif mode == "timeline":
        # Розташування за роками
        root_id = None
        for n in nodes:
            if n["type"] == "root":
                root_id = n["id"]
                pos[root_id] = (-750, 0)
                break

        y_offset = 0
        for n in nodes:
            if n["type"] == "episode":
                pos[n["id"]] = (n.get("year", -750), y_offset)
                y_offset += 0.2

        works_by_year = defaultdict(list)
        for n in nodes:
            if n["type"] == "work" and n.get("year") is not None:
                works_by_year[n["year"]].append(n["id"])

        if works_by_year:
            years = sorted(works_by_year.keys())
            min_year = min(years)
            max_year = max(years)
            year_range = max_year - min_year + 1 if max_year > min_year else 1

            for year, work_ids in works_by_year.items():
                y_pos = 1.5 + (year - min_year) / year_range * 8
                for i, work_id in enumerate(work_ids):
                    x_offset = (i - len(work_ids) / 2) * 0.4
                    pos[work_id] = (x_offset, y_pos)

        for n in nodes:
            if n["type"] == "work" and n["id"] not in pos:
                for edge in edges:
                    if edge[1] == n["id"]:
                        parent_id = edge[0]
                        if parent_id in pos:
                            px, py = pos[parent_id]
                            pos[n["id"]] = (px + np.random.uniform(-0.5, 0.5), py + 2 + np.random.uniform(0, 0.5))
                        break

        return pos

    return pos

# ============================================================
# 5. ГЕНЕРАЦІЯ HTML
# ============================================================

def generate_html(output_file="collatz_tree_odyssey.html"):
    data = load_data()
    if not data:
        print("❌ Немає даних. Переконайтеся, що файл odyssey_reception.json існує.")
        return

    nodes, edges = build_visualization_data(data)
    pos_tree = compute_positions(nodes, edges, "tree")
    pos_timeline = compute_positions(nodes, edges, "timeline")

    # Підготовка даних для JavaScript
    tree_data = {"nodes": [], "edges": []}
    timeline_data = {"nodes": [], "edges": []}

    for n in nodes:
        x, y = pos_tree.get(n["id"], (0, 0))
        tree_data["nodes"].append({
            "id": n["id"],
            "label": n["label"],
            "sub": n.get("sub", ""),
            "type": n["type"],
            "color": n["color"],
            "size": n["size"],
            "x": x,
            "y": y
        })
        xt, yt = pos_timeline.get(n["id"], (0, 0))
        timeline_data["nodes"].append({
            "id": n["id"],
            "label": n["label"],
            "sub": n.get("sub", ""),
            "type": n["type"],
            "color": n["color"],
            "size": n["size"],
            "x": xt,
            "y": yt
        })

    for edge in edges:
        tree_data["edges"].append({"source": edge[0], "target": edge[1]})
        timeline_data["edges"].append({"source": edge[0], "target": edge[1]})

    # Генерація HTML
    html_content = f"""<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Одіссея — дерево Коллатца</title>
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #f8f4eb;
    font-family: Georgia, 'Times New Roman', serif;
    color: #221f1a;
    padding: 20px;
  }}
  .container {{ max-width: 1400px; margin: 0 auto; }}
  header {{
    text-align: center;
    padding-bottom: 20px;
    border-bottom: 2px solid #ded1b2;
    margin-bottom: 20px;
  }}
  h1 {{
    font-weight: 400;
    font-style: italic;
    font-size: 2rem;
  }}
  .sub {{
    font-family: monospace;
    font-size: 0.75rem;
    color: #5a5346;
    text-transform: uppercase;
    letter-spacing: 0.1em;
  }}
  .tabs {{
    display: flex;
    justify-content: center;
    gap: 8px;
    margin: 20px 0 15px;
  }}
  .tabs button {{
    padding: 10px 30px;
    border: none;
    border-radius: 8px;
    font-family: Georgia, serif;
    font-size: 1rem;
    cursor: pointer;
    background: #ded1b2;
    color: #221f1a;
    transition: 0.2s;
  }}
  .tabs button:hover {{ background: #c4b698; }}
  .tabs button.active {{
    background: #2c3e50;
    color: #fff;
  }}
  #plot {{
    width: 100%;
    height: 850px;
    background: #f8f4eb;
    border-radius: 12px;
    border: 1px solid #ded1b2;
  }}
  .legend-info {{
    display: flex;
    justify-content: center;
    gap: 2rem;
    flex-wrap: wrap;
    margin: 15px 0 5px;
    font-family: monospace;
    font-size: 0.7rem;
    color: #5a5346;
  }}
  .legend-info .item {{
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  .legend-info .dot {{
    width: 14px;
    height: 14px;
    border-radius: 50%;
    border: 1px solid rgba(0,0,0,0.1);
  }}
  .footer {{
    margin-top: 20px;
    padding-top: 15px;
    border-top: 1px solid #ded1b2;
    font-size: 0.8rem;
    color: #5a5346;
    text-align: center;
    max-width: 800px;
    margin-left: auto;
    margin-right: auto;
  }}
  .footer b {{ color: #221f1a; }}
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>🌿 Одіссея як генератор культурних траєкторій</h1>
    <div class="sub">200 записів · 22 епізоди · дерево Коллатца</div>
  </header>

  <div class="legend-info">
    <span class="item"><span class="dot" style="background:#2ecc71;"></span> STABLE (8)</span>
    <span class="item"><span class="dot" style="background:#f1c40f;"></span> METASTABLE (10)</span>
    <span class="item"><span class="dot" style="background:#e74c3c;"></span> CHAOTIC (5)</span>
    <span class="item"><span class="dot" style="background:#2c3e50;"></span> Гомер (корінь)</span>
    <span class="item" style="color:#5a5346;">Розмір вузла = кількість записів / впевненість</span>
  </div>

  <div class="tabs">
    <button id="tab_tree" class="active" onclick="switchView('tree')">🌳 Дерево</button>
    <button id="tab_timeline" onclick="switchView('timeline')">📅 Часова шкала</button>
  </div>

  <div id="plot"></div>

  <div class="footer">
    <b>Як читати:</b> Корінь — Гомер. Перший рівень — епізоди «Одіссеї» (кольори за Ω-класом).
    Другий рівень — похідні твори (кольори за типом зв'язку: A — пряма алюзія, B — непрямий,
    C — структурний паралелізм, D — конвергенція, R — зворотний).
    <br>Наведіть на вузол для деталей. Клік по легенді фільтрує елементи.
  </div>
</div>

<script>
// ============================================================
// ДАНІ
// ============================================================
const treeData = {json.dumps(tree_data, ensure_ascii=False)};
const timelineData = {json.dumps(timeline_data, ensure_ascii=False)};

// ============================================================
// ПОБУДОВА ГРАФІКУ
// ============================================================
function buildFigure(data, mode) {{
    const nodes = data.nodes;
    const edges = data.edges;

    // Побудова ребер
    const edge_x = [];
    const edge_y = [];
    const node_pos = {{}};
    nodes.forEach(n => {{ node_pos[n.id] = {{x: n.x, y: n.y}}; }});

    edges.forEach(e => {{
        const src = node_pos[e.source];
        const tgt = node_pos[e.target];
        if (src && tgt) {{
            edge_x.push(src.x, tgt.x, null);
            edge_y.push(src.y, tgt.y, null);
        }}
    }});

    // Вузли
    const node_x = nodes.map(n => n.x);
    const node_y = nodes.map(n => n.y);
    const node_text = nodes.map(n => n.label + (n.sub ? '<br>' + n.sub : ''));
    const node_color = nodes.map(n => n.color);
    const node_size = nodes.map(n => n.size);
    const node_ids = nodes.map(n => n.id);

    // Створення фігури
    const fig = {{
        data: [
            {{
                x: edge_x,
                y: edge_y,
                mode: 'lines',
                line: {{ width: 1.2, color: 'gray' }},
                opacity: 0.4,
                hoverinfo: 'none',
                showlegend: false
            }},
            {{
                x: node_x,
                y: node_y,
                mode: 'markers+text',
                text: nodes.map(n => n.label),
                textposition: 'top center',
                textfont: {{ size: 9, color: '#221f1a' }},
                marker: {{
                    size: node_size,
                    color: node_color,
                    line: {{ width: 1, color: '#fff' }},
                    opacity: 0.85
                }},
                customdata: node_ids,
                hovertemplate: '<b>%{{text}}</b><br>%{{customdata}}<extra></extra>',
                showlegend: false
            }}
        ],
        layout: {{
            title: {{
                text: mode === 'tree'
                    ? '🌳 Дерево Коллатца: культурна рецепція «Одіссеї»'
                    : '📅 Часова шкала: твори за роками',
                font: {{ size: 18, family: 'Georgia', color: '#221f1a' }}
            }},
            width: null,
            height: 850,
            showlegend: false,
            hoverlabel: {{ font: {{ family: 'Georgia', size: 12 }} }},
            xaxis: {{ showgrid: false, zeroline: false, visible: false }},
            yaxis: {{ showgrid: false, zeroline: false, visible: false }},
            margin: {{ l: 40, r: 40, t: 80, b: 40 }},
            paper_bgcolor: '#f8f4eb',
            plot_bgcolor: '#f8f4eb'
        }}
    }};

    return fig;
}}

// ============================================================
// ПЕРЕМИКАННЯ ВИГЛЯДУ
// ============================================================
let currentView = 'tree';

function switchView(view) {{
    currentView = view;
    const data = view === 'tree' ? treeData : timelineData;
    const fig = buildFigure(data, view);
    Plotly.react('plot', fig.data, fig.layout);

    document.getElementById('tab_tree').className = view === 'tree' ? 'active' : '';
    document.getElementById('tab_timeline').className = view === 'timeline' ? 'active' : '';
}}

// ============================================================
// ЗАПУСК
// ============================================================
switchView('tree');
</script>
</body>
</html>"""

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"✅ Єдиний файл збережено як {output_file}")
    print(f"   Вузлів: {len(nodes)}, Ребер: {len(edges)}")
    print(f"   Відкрийте {output_file} у браузері.")

# ============================================================
# 6. ЗАПУСК
# ============================================================

if __name__ == "__main__":
    generate_html()