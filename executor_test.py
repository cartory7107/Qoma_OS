from tasks.planner import Planner
from tasks.executor import Executor


def main():

    planner = Planner()
    executor = Executor()

    print("=" * 60)
    print("QOMA OS EXECUTOR TEST")
    print("=" * 60)
    print("Type 'exit' or 'quit' to close.\n")

    while True:

        command = input("You > ").strip()

        if command.lower() in ["exit", "quit"]:
            print("\nGoodbye!")
            break

        plan = planner.create_plan(command)

        print("\nGenerated Tasks:")

        for task in plan:
            print(task)
            print(task.__dict__)

        print()

        for task in plan:

            try:
                result = executor.execute(task)
                print("Qoma >", result)

            except Exception as e:
                print("ERROR:", type(e).__name__)
                print(e)

        print()


if __name__ == "__main__":
    main()