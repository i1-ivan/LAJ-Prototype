
import sys


# Вывод информации о доступных командах
def show_help():
    print("LLM-as-a-Judge: Test Coverage Evaluation")
    print()
    print("Usage:")
    print("  python main.py COMMAND [options]")
    print()
    print("Commands:")
    print("  evaluate  Evaluate test coverage using LLM")
    print("  analyze   Calculate evaluation metrics")
    print("  split     Create a random or parity-based split")
    print("  optimize  Fit and compare weights offline")
    print("  cross-validate  Fit and test weights over five held-out blocks offline")
    print("  replay    Re-evaluate saved weighted replies or recover a CSV offline")
    print()
    print("Split strategies: random70, random50, even-odd, odd-even, random5fold.")
    print()
    print("Use --help after a command for more information.")


# Единая точка входа в программу
def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("--help", "-h"):
        show_help()
        return

    command = sys.argv[1]

    # Передача аргументов выбранному модулю
    sys.argv = [
        f"main.py {command}",
        *sys.argv[2:]
    ]

    if command == "evaluate":
        from evaluator import main as evaluate_main
        evaluate_main()

    elif command == "analyze":
        from analysis import main as analysis_main
        analysis_main()

    elif command == "split":
        from weight_optimizer import split_main
        split_main()

    elif command == "optimize":
        from weight_optimizer import main as optimize_main
        optimize_main()

    elif command == "cross-validate":
        from cross_validation import main as cross_validate_main
        cross_validate_main()

    elif command == "replay":
        from replay import main as replay_main
        replay_main()

    else:
        print(f"Unknown command: {command}")
        show_help()
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Interrupted. Files already saved remain available.", file=sys.stderr)
        sys.exit(130)
