"""
Kapitel 5 - Beispiel 01: Kosinusähnlichkeit von Hand berechnen

Die Mathematik hinter der semantischen Suche: Wie ähnlich sind sich
zwei Vektoren? Wir nutzen das Skalarprodukt und teilen durch die
Längen der Vektoren - das gibt einen Wert zwischen -1 und 1.

Voraussetzung:
    pip install numpy
"""
import numpy as np


def kosinus(a: list[float], b: list[float]) -> float:
    """Berechnet die Kosinusähnlichkeit zweier Vektoren.

    Wert liegt zwischen -1 (entgegengesetzt) und 1 (identisch).
    0 bedeutet rechtwinklig, also völlig unverwandt.
    """
    a = np.array(a)
    b = np.array(b)
    # Skalarprodukt geteilt durch das Produkt der Längen
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def main() -> None:
    # Drei Beispielvektoren (in echt sind das hunderte Dimensionen)
    v_hund = [0.8, 0.2, 0.1]    # könnte einem Hunde-Embedding ähneln
    v_welpe = [0.7, 0.3, 0.1]   # ähnlich wie Hund
    v_steuer = [0.1, 0.1, 0.9]  # ganz anders

    print("Kosinusähnlichkeiten zwischen drei Vektoren:")
    print("=" * 60)
    print(f"Hund <-> Welpe:   {kosinus(v_hund, v_welpe):.3f}  "
          f"(sehr ähnlich, nahe 1)")
    print(f"Hund <-> Steuer:  {kosinus(v_hund, v_steuer):.3f}  "
          f"(unverwandt, nahe 0)")
    print(f"Welpe <-> Steuer: {kosinus(v_welpe, v_steuer):.3f}  "
          f"(unverwandt, nahe 0)")
    print()

    # Ein Wort mit sich selbst gibt immer 1
    print(f"Hund <-> Hund:    {kosinus(v_hund, v_hund):.3f}  "
          f"(identisch, immer 1)")


if __name__ == "__main__":
    main()
