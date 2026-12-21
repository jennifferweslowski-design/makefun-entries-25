"""Half asleep, fully committed to the story."""

import os

EXCUSE = (
    "I heard the alarm, negotiated a ceasefire, and woke three hours "
    "later as its only casualty, still hugging the pillow."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(EXCUSE)
    else:
        print(EXCUSE)


if __name__ == "__main__":
    main()
