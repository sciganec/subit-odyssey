#!/usr/bin/env python
"""
Сценарій для аналізу бази даних рецепції «Одіссеї».
Завантажує всі 41 запис, обчислює Ω-класи та виводить звіт.
"""

import json
from pathlib import Path
from reception import ReceptionDatabase, get_all_records

def main():
    print("=" * 70)
    print("АНАЛІЗ БАЗИ ДАНИХ РЕЦЕПЦІЇ «ОДІССЕЇ»")
    print("=" * 70)

    # 1. Завантаження даних
    records_data = get_all_records()
    db = ReceptionDatabase.from_dicts(records_data)

    # 2. Статистика
    stats = db.get_statistics()
    print(f"\n📊 Загальна статистика:")
    print(f"   Всього записів: {stats['total_records']}")
    print(f"   Розподіл за типами зв'язку:")
    for link_type, count in sorted(stats['by_link_type'].items()):
        print(f"      {link_type}: {count}")
    print(f"   Розподіл за впевненістю:")
    for conf, count in sorted(stats['by_confidence'].items()):
        print(f"      {conf}: {count}")

    # 3. Ω-аналіз
    print("\n📈 РОЗПОДІЛ Ω ПО НАСІНИНАХ:")
    omega_all = db.compute_omega_all()
    omega_counts = {}
    for seed, omega in omega_all.items():
        omega_counts[omega] = omega_counts.get(omega, 0) + 1

    for omega, count in sorted(omega_counts.items(), key=lambda x: -x[1]):
        print(f"   {omega}: {count} насінин")

    # 4. Детальний розпис
    print("\n📋 ДЕТАЛЬНИЙ РОЗПИС ПО НАСІНИНАХ (найстабільніші):")
    summary = db.get_seed_summary()
    sorted_seeds = sorted(summary.items(), key=lambda x: x[1]['avg_weight'], reverse=True)

    for seed, data in sorted_seeds:
        omega = data['omega']
        if omega == "∅":
            continue
        emoji = "🟢" if omega == "STABLE" else "🟡" if omega == "METASTABLE" else "🔴"
        print(f"\n   {emoji} Насінина #{seed}: Ω = {omega} ({data['total_records']} записів, avg_weight={data['avg_weight']:.2f})")
        key_records = [r for r in data['records'] if r.link_type in ['A', 'R']]
        if key_records:
            print("      Ключові записи:")
            for rec in key_records[:3]:
                print(f"        - {rec.id}: {rec.work_title} ({rec.author}) → {rec.link_type} ({rec.confidence})")

    # 5. Збереження JSON
    try:
        data_dir = Path(__file__).parent / "data"
        data_dir.mkdir(exist_ok=True)
        db.to_json(str(data_dir / "odyssey_reception.json"))
        print(f"\n💾 Базу збережено у '{data_dir / 'odyssey_reception.json'}'")
    except Exception as e:
        print(f"\n⚠️ Не вдалося зберегти JSON: {e}")

    # 6. Висновок
    print("\n" + "=" * 70)
    print("📌 ВИСНОВОК:")
    stable = omega_counts.get("STABLE", 0)
    metastable = omega_counts.get("METASTABLE", 0)
    chaotic = omega_counts.get("CHAOTIC", 0)
    total = stable + metastable + chaotic
    if total > 0:
        print(f"   STABLE: {stable} ({stable/total*100:.1f}%)")
        print(f"   METASTABLE: {metastable} ({metastable/total*100:.1f}%)")
        print(f"   CHAOTIC: {chaotic} ({chaotic/total*100:.1f}%)")
    print("=" * 70)

if __name__ == "__main__":
    main()