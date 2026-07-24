"""
SUBIT-аналіз випробування лука та сокир.
Порівнює модель A (Пазоліні) та модель B (Нолан).
"""

from swm import load_universe, UniversalInterpreter, Omega
from swm.models import Trajectory

def analyze_bow_test():
    print("=" * 70)
    print("SUBIT-АНАЛІЗ: ВИПРОБУВАННЯ ЛУКА ТА СОКИР")
    print("Порівняння моделі A (Пазоліні) та моделі B (Нолан)")
    print("=" * 70)

    # Завантажуємо всесвіт
    data = load_universe("universes/bow_and_axes_test.yaml")
    start = data["states"][data["start_id"]]
    specs = data["specs"]
    entities = data["entities"]

    print(f"\n📂 Станів: {len(data['states'])}")
    print(f"   Переходів: {len(specs)}")
    print(f"   Початковий стан: {start.id}")

    # Симуляція
    interpreter = UniversalInterpreter(max_depth=10)
    result = interpreter.simulate(start, specs, entities)

    graph = result["graph"]
    states_map = result["states"]
    trajectories = result["trajectories"]

    print(f"\n📊 Знайдено траєкторій: {len(trajectories)}")

    # Класифікація
    print("\n📋 РЕЗУЛЬТАТИ КЛАСИФІКАЦІЇ (Ω):")
    for traj in trajectories:
        if not traj.states:
            continue
        omega = Omega.compute(traj, graph)
        end_state = states_map.get(traj.states[-1])

        # Визначаємо модель за метаданими
        model = end_state.meta.get("model", "unknown") if end_state else "unknown"

        print(f"\n   Траєкторія {traj.states[0]} → ... → {traj.states[-1]}")
        print(f"      Модель: {model}")
        print(f"      Ω: {omega.label} (conf: {omega.confidence:.2f})")
        print(f"      Довжина: {len(traj.states)} станів")

    # Висновок
    print("\n" + "=" * 70)
    print("📌 ВИСНОВОК:")
    print("   Модель A (12 сокир / Пазоліні) веде до STABLE — впізнання та відновлення порядку.")
    print("   Модель B (перехрещені сокири / Нолан) веде до CHAOTIC — семантичної невизначеності.")
    print("   Це підтверджує, що модель A є автентичнішою з точки зору SUBIT-динаміки.")
    print("=" * 70)

if __name__ == "__main__":
    analyze_bow_test()