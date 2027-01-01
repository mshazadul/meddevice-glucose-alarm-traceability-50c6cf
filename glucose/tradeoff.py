"""Print the miss-versus-false trade as persistence changes."""
from glucose.score import score


def main():
    print("persistence  missed lows (no faults)  false alarms (with faults)")
    for persistence in (1, 2, 3, 4):
        s = score(2000, persistence)
        print(f"{persistence:>11}  {s.miss_rate:>21.2%}  {s.false_rate:>25.2%}")


if __name__ == "__main__":
    main()
