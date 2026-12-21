"""Cold light, colder judgment."""

import os

GRUMBLE = (
    "2 a.m., fourth visit, same leftovers — even the baking soda is "
    "embarrassed for you, and it has seen things."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(GRUMBLE)
    else:
        print(GRUMBLE)


if __name__ == "__main__":
    main()
