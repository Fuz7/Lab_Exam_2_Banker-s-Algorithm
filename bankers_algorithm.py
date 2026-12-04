"""Banker's Algorithm (deadlock avoidance).

The system is SAFE if there is an order in which every process can obtain
its remaining need, finish, and release what it holds. That order is called
a safe sequence.
"""


def calculate_need(maximum, allocation):
    """Need = Maximum - Allocation, element by element."""
    return [[m - a for m, a in zip(max_row, alloc_row)]
            for max_row, alloc_row in zip(maximum, allocation)]


def safety_algorithm(allocation, need, available):
    """Run the safety algorithm.

    Returns (is_safe, sequence, steps). `sequence` holds the indexes of the
    processes in the order they finished, and each step records the Work
    vector before and after one process finishes.
    """
    work = list(available)              # resources that are free right now
    finish = [False] * len(allocation)  # which processes have completed
    sequence = []
    steps = []

    progressed = True
    while progressed and len(sequence) < len(allocation):
        progressed = False
        # Scan the processes in order and run every one that can be satisfied.
        for i in range(len(allocation)):
            if not finish[i] and all(n <= w for n, w in zip(need[i], work)):
                before = list(work)
                # Process i finishes and releases everything allocated to it.
                work = [w + a for w, a in zip(work, allocation[i])]
                finish[i] = True
                sequence.append(i)
                steps.append((i, before, list(work)))
                progressed = True

    # Safe only if every process was able to finish.
    return all(finish), sequence, steps


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def format_vector(vector):
    return " ".join(f"{value:>3}" for value in vector)


def print_report(allocation, maximum, available):
    """Print the matrices, the safety check steps and the final verdict."""
    need = calculate_need(maximum, allocation)
    is_safe, sequence, steps = safety_algorithm(allocation, need, available)

    resources = len(available)
    names = [f"R{j}" for j in range(resources)]
    column = max(10, resources * 4 - 1) + 3  # width of one matrix column

    print("\n" + "=" * 60)
    print("BANKER'S ALGORITHM RESULT")
    print("=" * 60)
    print(f"\n{'Process':<9}" + "".join(
        f"{title:<{column}}" for title in ("Allocation", "Maximum", "Need")).rstrip())
    header = " ".join(f"{name:>3}" for name in names)
    print(f"{'':<9}" + "".join(f"{header:<{column}}" for _ in range(3)).rstrip())
    for i in range(len(allocation)):
        cells = (allocation[i], maximum[i], need[i])
        print(f"{'P' + str(i):<9}" + "".join(
            f"{format_vector(c):<{column}}" for c in cells).rstrip())

    print(f"\nAvailable: {format_vector(available)}")

    print("\nSafety check:")
    if not steps:
        print("  No process can be satisfied with the available resources.")
    for number, (i, before, after) in enumerate(steps, start=1):
        print(f"  Step {number}: P{i} runs  Need [{format_vector(need[i])} ]"
              f" <= Work [{format_vector(before)} ]"
              f"  ->  Work = [{format_vector(after)} ]")

    if is_safe:
        print("\nThe system is in a SAFE state.")
        print("Safe sequence: " + " -> ".join(f"P{i}" for i in sequence))
    else:
        blocked = [f"P{i}" for i in range(len(allocation)) if i not in sequence]
        print("\nThe system is in an UNSAFE state.")
        print("No safe sequence exists.")
        print("Processes that cannot finish: " + ", ".join(blocked))


# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------

def read_positive_int(prompt):
    """Ask until the user types a whole number greater than zero."""
    while True:
        try:
            value = int(input(prompt))
            if value > 0:
                return value
        except ValueError:
            pass
        print("  Invalid input: please enter a whole number greater than 0.")


def read_vector(prompt, size):
    """Ask until the user types exactly `size` non-negative whole numbers."""
    while True:
        try:
            values = [int(item) for item in input(prompt).split()]
        except ValueError:
            values = []
        if len(values) == size and all(v >= 0 for v in values):
            return values
        print(f"  Invalid input: enter {size} non-negative whole numbers "
              "separated by spaces.")


def main():
    print("=== Banker's Algorithm ===")
    processes = read_positive_int("Enter number of processes: ")
    resources = read_positive_int("Enter number of resources: ")

    print(f"\nEnter the Allocation matrix ({resources} values per row):")
    allocation = [read_vector(f"  P{i}: ", resources) for i in range(processes)]

    print(f"\nEnter the Maximum matrix ({resources} values per row):")
    maximum = []
    for i in range(processes):
        while True:
            row = read_vector(f"  P{i}: ", resources)
            # A process may never hold more than the maximum it declared.
            if all(m >= a for m, a in zip(row, allocation[i])):
                break
            print("  Invalid input: Maximum cannot be less than Allocation "
                  f"({format_vector(allocation[i]).strip()}).")
        maximum.append(row)

    print(f"\nEnter the Available resources ({resources} values):")
    available = read_vector("  Available: ", resources)

    print_report(allocation, maximum, available)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nInput ended. Exiting.")
