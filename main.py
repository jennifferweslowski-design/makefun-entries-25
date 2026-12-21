"""A plant that has done the maths and opted out."""

import os

LINE = (
    "I've given up: you water me like a rumor — occasionally, "
    "inaccurately, and only when someone else mentions it."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(LINE)
    else:
        print(LINE)


if __name__ == "__main__":
    main()
