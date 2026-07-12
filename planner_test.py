from tasks.planner import Planner

planner = Planner()

tests = [

    "Create file notes.txt",

    "Rename notes.txt to backup.txt",

    "Search python",

    "Open youtube",

    "Hello Qoma"
]

for command in tests:

    print("=" * 60)

    print(command)

    print()

    plan = planner.create_plan(command)

    print(plan)

    print()