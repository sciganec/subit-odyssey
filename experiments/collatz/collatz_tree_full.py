"""
Генерація повного колац-дерева для всіх 22 епізодів «Одіссеї».
Візуалізація показує, як кожен епізод породжує культурні траєкторії
та «сходиться» до архетипних басейнів атрактора.
"""

import json
import numpy as np
from collections import defaultdict, Counter
import networkx as nx
import plotly.graph_objects as go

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

OMEGA_COLORS = {
    "STABLE": "#2ecc71",
    "METASTABLE": "#f1c40f",
    "CHAOTIC": "#e74c3c",
    "ROOT": "#2c3e50",
    "ATTRACTOR": "#8e44ad",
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

# ============================================================
# 3. ПОБУДОВА КОЛАЦ-ДЕРЕВА
# ============================================================

def build_collatz_tree(data):
    """
    Будує колац-дерево:
    - Рівень 0: Гомер (корінь)
    - Рівень 1: 22 епізоди (насінини) з Ω-класами
    - Рівень 2: культурні нащадки (твори)
    - Рівень 3: басейни атрактора (архетипні функції)
    """
    nodes = []
    edges = []

    # Групуємо записи за епізодом
    episodes = defaultdict(list)
    for rec in data:
        episodes[rec.get("seed_episode", 0)].append(rec)

    # --- Рівень 0: Корінь ---
    nodes.append({
        "id": "root",
        "label": "Гомер",
        "sub": "Одіссея (~750 до н.е.)",
        "type": "root",
        "omega": "ROOT",
        "color": OMEGA_COLORS["ROOT"],
        "size": 50,
        "depth": 0
    })

    # --- Рівень 1: Епізоди ---
    # Визначаємо Ω-клас для кожного епізоду (використовуємо вагу з analyze_reception.py)
    # Для спрощення використовуємо попередньо обчислені класи
    omega_map = {
        0: "STABLE", 1: "METASTABLE", 2: "STABLE", 3: "STABLE",
        4: "CHAOTIC", 5: "METASTABLE", 6: "STABLE", 7: "STABLE",
        8: "STABLE", 9: "STABLE", 10: "METASTABLE", 11: "STABLE",
        12: "METASTABLE", 13: "METASTABLE", 14: "METASTABLE",
        15: "METASTABLE", 16: "METASTABLE", 17: "CHAOTIC",
        18: "CHAOTIC", 19: "METASTABLE", 20: "CHAOTIC",
        21: "STABLE", 22: "CHAOTIC"
    }

    episode_nodes = []
    for seed, recs in episodes.items():
        if seed == 0:
            continue
        omega = omega_map.get(seed, "CHAOTIC")
        node_id = f"ep_{seed}"
        label = EPISODE_NAMES.get(seed, str(seed))
        count = len(recs)
        nodes.append({
            "id": node_id,
            "label": label,
            "sub": f"Ω = {omega} ({count} записів)",
            "type": "episode",
            "omega": omega,
            "color": OMEGA_COLORS.get(omega, "#95a5a6"),
            "size": 25 + count * 0.5,
            "depth": 1,
            "seed": seed
        })
        edges.append(("root", node_id))
        episode_nodes.append(node_id)

    # --- Рівень 2: Культурні нащадки (твори) ---
    work_count = 0
    for seed, recs in episodes.items():
        if seed == 0:
            continue
        parent_id = f"ep_{seed}"
        # Беремо тільки ключові записи (type A та високу впевненість)
        key_recs = [r for r in recs if r.get("link_type") in ["A", "R"] or r.get("confidence") in ["висока", "дуже висока"]]
        # Обмежуємо до 5 записів на епізод для читабельності
        for rec in key_recs[:5]:
            work_count += 1
            work_id = f"work_{work_count}"
            title = rec.get("work_title", "Невідомий твір")
            author = rec.get("author", "")
            year = rec.get("year", "")
            link_type = rec.get("link_type", "C")
            confidence = rec.get("confidence", "середня")

            short_title = title[:25] + "…" if len(title) > 25 else title
            label = short_title
            if author and year:
                label += f"\n{author}, {year}"
            elif author:
                label += f"\n{author}"

            nodes.append({
                "id": work_id,
                "label": label,
                "sub": f"тип {link_type}, {confidence}",
                "type": "work",
                "link_type": link_type,
                "color": LINK_COLORS.get(link_type, "#bdc3c7"),
                "size": 12,
                "depth": 2,
                "parent_seed": seed
            })
            edges.append((parent_id, work_id))

    # --- Рівень 3: Басейни атрактора ---
    attractors = [
        {"id": "attr_1", "label": "Хитрість > сила", "desc": "Поліфем → Толкін, Джойс"},
        {"id": "attr_2", "label": "Апетит = втрата форми", "desc": "Кірка → Міядзакі, Міллер"},
        {"id": "attr_3", "label": "Попереднє зобов'язання", "desc": "Сирени → Ельстер"},
        {"id": "attr_4", "label": "Катабазис", "desc": "Некія → Данте, Hades"},
        {"id": "attr_5", "label": "Прихований акт", "desc": "Випр. луком → Попелюшка"},
    ]

    for attr in attractors:
        nodes.append({
            "id": attr["id"],
            "label": attr["label"],
            "sub": attr["desc"],
            "type": "attractor",
            "color": OMEGA_COLORS["ATTRACTOR"],
            "size": 20,
            "depth": 3
        })

    # З'єднуємо STABLE епізоди з відповідними атракторами
    # Маппінг: епізод -> атрактор
    attractor_map = {
        6: "attr_1",  # Поліфем
        9: "attr_2",  # Кірка
        11: "attr_3",  # Сирени
        10: "attr_4",  # Некія
        19: "attr_5",  # Випр. луком
        21: "attr_5",  # Впізнав. Пенелопи
    }

    for seed, attr_id in attractor_map.items():
        node_id = f"ep_{seed}"
        if node_id in [n["id"] for n in nodes]:
            edges.append((node_id, attr_id))

    return nodes, edges

# ============================================================
# 4. ПОЗИЦІОНУВАННЯ ВУЗЛІВ
# ============================================================

def assign_positions(nodes, edges):
    """Розраховує позиції для всіх вузлів у колац-дереві."""
    pos = {}

    # Корінь
    pos["root"] = (0, 0)

    # Епізоди (рівень 1) — розташовуємо за Ω-класами
    eps_by_omega = {"STABLE": [], "METASTABLE": [], "CHAOTIC": []}
    for n in nodes:
        if n["type"] == "episode":
            eps_by_omega[n["omega"]].append(n["id"])

    # Радіуси для кожного Ω-класу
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

    # Твори (рівень 2) — навколо своїх батьків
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
        angle = np.radians(20 + idx * 30) if total > 1 else np.radians(45)
        radius = 1.2 + 0.2 * (idx % 3)
        pos[work_id] = (px + radius * np.cos(angle), py + radius * np.sin(angle))

    # Атрактори (рівень 3) — розташовуємо на зовнішньому колі
    attr_ids = [n["id"] for n in nodes if n["type"] == "attractor"]
    if attr_ids:
        n_attr = len(attr_ids)
        attr_radius = 13.0
        attr_angles = np.linspace(np.radians(160), np.radians(20), n_attr)
        for i, attr_id in enumerate(attr_ids):
            angle = attr_angles[i]
            pos[attr_id] = (attr_radius * np.cos(angle), attr_radius * np.sin(angle))

    return pos

# ============================================================
# 5. ВІЗУАЛІЗАЦІЯ
# ============================================================

def create_figure(nodes, edges, pos):
    """Створює фігуру Plotly для колац-дерева."""
    # Підготовка даних
    node_pos = {n["id"]: pos.get(n["id"], (0, 0)) for n in nodes}

    node_x = [node_pos[n["id"]][0] for n in nodes]
    node_y = [node_pos[n["id"]][1] for n in nodes]
    node_text = [f"{n['label']}<br>{n.get('sub', '')}" for n in nodes]
    node_color = [n["color"] for n in nodes]
    node_size = [n["size"] for n in nodes]
    node_ids = [n["id"] for n in nodes]

    # Ребра
    edge_x, edge_y = [], []
    for edge in edges:
        if edge[0] in node_pos and edge[1] in node_pos:
            x0, y0 = node_pos[edge[0]]
            x1, y1 = node_pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

    fig = go.Figure()

    # Ребра
    fig.add_trace(go.Scatter(
        x=edge_x, y=edge_y,
        mode="lines",
        line=dict(width=1.2, color="gray"),
        opacity=0.4,
        hoverinfo="none",
        showlegend=False
    ))

    # Вузли
    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode="markers+text",
        text=[n["label"] for n in nodes],
        textposition="top center",
        textfont=dict(size=9, color="#221f1a"),
        marker=dict(
            size=node_size,
            color=node_color,
            line=dict(width=1, color="#fff"),
            opacity=0.85
        ),
        customdata=node_ids,
        hovertemplate="%{text}<br>%{customdata}<extra></extra>",
        showlegend=False
    ))

    # Легенда для Ω-класів
    for omega, color in OMEGA_COLORS.items():
        if omega in ["ROOT", "ATTRACTOR"]:
            continue
        fig.add_trace(go.Scatter(
            x=[None], y=[None],
            mode="markers",
            marker=dict(size=12, color=color),
            name=f"Ω = {omega}",
            showlegend=True
        ))

    # Легенда для типів зв'язку
    for lt, color in LINK_COLORS.items():
        fig.add_trace(go.Scatter(
            x=[None], y=[None],
            mode="markers",
            marker=dict(size=12, color=color),
            name=f"Зв'язок {lt}",
            showlegend=True
        ))

    # Додаткові елементи легенди
    fig.add_trace(go.Scatter(
        x=[None], y=[None],
        mode="markers",
        marker=dict(size=12, color=OMEGA_COLORS["ROOT"]),
        name="Корінь (Гомер)",
        showlegend=True
    ))

    fig.add_trace(go.Scatter(
        x=[None], y=[None],
        mode="markers",
        marker=dict(size=12, color=OMEGA_COLORS["ATTRACTOR"]),
        name="Басейн атрактора",
        showlegend=True
    ))

    fig.update_layout(
        title=dict(
            text="🌿 Колац-дерево культурної рецепції «Одіссеї»<br><span style='font-size:12px;font-weight:normal;'>22 епізоди → 300+ нащадків → 5 басейнів атрактора</span>",
            font=dict(size=18, family="Georgia", color="#221f1a")
        ),
        width=1600,
        height=1100,
        showlegend=True,
        legend=dict(
            x=1.02,
            y=1,
            bordercolor="#ccc",
            borderwidth=1,
            font=dict(size=10, family="Georgia")
        ),
        hoverlabel=dict(font=dict(family="Georgia", size=12)),
        xaxis=dict(showgrid=False, zeroline=False, visible=False),
        yaxis=dict(showgrid=False, zeroline=False, visible=False),
        margin=dict(l=40, r=200, t=100, b=40),
        paper_bgcolor="#f8f4eb",
        plot_bgcolor="#f8f4eb"
    )

    return fig

# ============================================================
# 6. ЗАПУСК
# ============================================================

def generate_html(output_file="collatz_tree_full.html"):
    data = load_data()
    if not data:
        print("❌ Немає даних.")
        return

    nodes, edges = build_collatz_tree(data)
    pos = assign_positions(nodes, edges)
    fig = create_figure(nodes, edges, pos)
    fig.write_html(output_file)

    print(f"✅ Колац-дерево збережено як {output_file}")
    print(f"   Вузлів: {len(nodes)}")
    print(f"   Ребер: {len(edges)}")
    print(f"   Епізодів: {len([n for n in nodes if n['type'] == 'episode'])}")
    print(f"   Творів: {len([n for n in nodes if n['type'] == 'work'])}")
    print(f"   Атракторів: {len([n for n in nodes if n['type'] == 'attractor'])}")

if __name__ == "__main__":
    generate_html()