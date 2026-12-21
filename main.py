"""A negotiation conducted entirely from under the blanket."""

import os

PLEA = (
    "Listen, alarm, five more minutes — in my dream I'm hiding from "
    "a bear, and if I wake up now, it gets the rest of me."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(PLEA)
    else:
        print(PLEA)


if __name__ == "__main__":
    main()
