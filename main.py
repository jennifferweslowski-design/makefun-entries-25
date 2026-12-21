"""A small kitchen-perfumery recipe, weighed in grams."""

import os

RECIPE = (
    "Good Girl-inspired, makes 50 g. Weigh each note into its own small "
    "cup: almond 1.2 g, coffee 1.0 g, tuberose 2.2 g, jasmine sambac "
    "1.8 g, tonka bean 1.4 g, cacao 0.9 g, vanilla 1.5 g — 10 g of "
    "scent in all. Into a clean glass vial put the heavy base first "
    "(tonka, cacao, vanilla), then the white florals (tuberose, jasmine "
    "sambac), then almond and coffee last so the bright top stays "
    "lively, and top up with 40 g perfumer's alcohol. Cap and roll "
    "gently to mix (never shake hard). Macerate in a cool, dark "
    "cupboard for 4 weeks, rolling once a day in week one; label the "
    "date, because it smells harsh at first and only rounds out as it "
    "cures. Filter through a coffee filter into a spray bottle. Safety: "
    "patch-test one spray on the inner elbow, wait 24 hours, and stop "
    "if it itches or reddens; keep off eyes and broken skin, away from "
    "children and flames — flammable until dry."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(RECIPE)
    else:
        print(RECIPE)


if __name__ == "__main__":
    main()
