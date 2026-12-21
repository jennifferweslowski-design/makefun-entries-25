"""Santa, at the door, explaining himself."""

import os

LINE = (
    "Sorry I'm late, kid — air-traffic control put the sleigh in a "
    "holding pattern because Rudolph's nose looks like a landing beacon."
)


def deliver():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(LINE)
    else:
        print(LINE)


if __name__ == "__main__":
    deliver()
