"""One line, one side, no hedging."""

import os

CALL = (
    "AI stocks, and it isn't close: Bitcoin needs fresh believers every "
    "year, while AI invoices believers, skeptics, and governments alike."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(CALL)
    else:
        print(CALL)


if __name__ == "__main__":
    main()
