from brain.brain import Brain


def main():

    print("=" * 50)
    print("🚀 Welcome to Qoma OS")
    print("=" * 50)

    brain = Brain()

    while True:

        task = input("\nYou > ")

        if task.lower() == "exit":
            break

        answer = brain.think(task)

        print("\nQoma >", answer)


if __name__ == "__main__":
    main()