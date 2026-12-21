"""The cat's official statement, delivered from the scene."""

import os

STATEMENT = (
    "Knocked it off? I ran a gravity audit — the mug failed, the table "
    "confessed to enabling it, and I regret nothing but the paperwork."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(STATEMENT)
    else:
        print(STATEMENT)


if __name__ == "__main__":
    main()
