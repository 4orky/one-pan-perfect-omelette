#!/usr/bin/env python3
"""One Pan, One Perfect Omelette -- make.fun entry.

The program prints one complete omelette recipe and writes the same text to
/output/entry.txt. The recipe is the whole entry: nothing is cooked, nothing
is bought, nothing is fetched from the network.

How the winner is picked: ten recipes were written by hand against the
judge's brief, each one marked 0-10 on five counts -- a complete recipe,
sounding delicious, reading clearly for a beginner, inventive variations,
and tips that keep the omelette fluffy and golden instead of rubbery. The
marks are added up by total_marks(); choose_winner() takes the highest total
and, on a tie, the shorter text, so the pick is the same on every run.

Each recipe is stored as a list of lines joined with newlines, which keeps
long lines short enough to read and makes the blank lines between sections
visible in the source. The entry gate is 1-1000 characters of non-whitespace
UTF-8 text; validate_recipe() enforces it for every candidate before any
pick happens, and also rejects worn-out phrasing from FORBIDDEN.

Second pass (real revision): the first draft failed its own gate -- four
recipes ran over 1000 characters (truffle 1015, chorizo 1041, courgette
1016, squash 1115). Each was trimmed, not padded: filler words cut, steps
kept complete, and the squash time corrected 25 min to 15 min to match its
steps. The revision also added structural checks to validate_recipe():
Variations must hold two ideas and Tips exactly three numbered tips, so a
shortened candidate cannot silently lose a required section.
"""

import sys
from pathlib import Path

ENTRY_PATH = Path("/output/entry.txt")
GATE_LIMIT = 1000
FORBIDDEN = ("as an ai language model", "mouthwatering", "delicious!!")

RECIPES = [
    {
        "name": "Brown-Butter Truffle and Parmesan",
        "lines": [
            "Brown-Butter Truffle and Parmesan Omelette",
            "Serves 1 · 10 min · 20 cm pan.",
            "",
            "You need: 3 large eggs, 1 tbsp cold water, 1/4 tsp salt, a pinch of black pepper, 25 g unsalted butter, 30 g Parmesan, grated, 1 tsp truffle oil, 1 tbsp chives.",
            "",
            "1. Whisk the eggs, water, salt and pepper 30 seconds until just combined.",
            "2. Melt the butter over medium heat 1 minute until amber and nutty; swirl to coat the pan.",
            "3. Pour in the eggs. Stir slowly 20 seconds, then leave to set 30 seconds.",
            "4. Scatter the Parmesan over one half; cook 20 seconds.",
            "5. Fold, slide onto a warm plate, drizzle with truffle oil and scatter chives on top.",
            "",
            "Variations: swap Parmesan for Pecorino and add cracked pepper; or fold in 2 tbsp sauteed wild mushrooms with the cheese.",
            "",
            "Tips: 1) Truffle oil goes on at the table, never in the pan: heat kills its scent. 2) Brown the butter first: it gives a toasty base the cheese builds on. 3) Take the pan off while the top still looks wet; it finishes glossy on the plate.",
        ],
        "marks": {"complete": 10, "tasty": 9, "clear": 9, "inventive": 7, "fluffy": 8},
    },
    {
        "name": "Chorizo and Manchego",
        "lines": [
            "Chorizo and Manchego Omelette with Smoked Paprika",
            "Serves 1 · 12 min · 20 cm pan.",
            "",
            "You need: 3 large eggs, 1 tbsp cold water, 1/4 tsp salt, 40 g chorizo, diced, 30 g Manchego, grated, 1/2 tsp smoked paprika, 1 tbsp parsley, 10 g unsalted butter.",
            "",
            "1. Fry the chorizo over medium heat 3 minutes until the oil runs red; lift out, keep the oil.",
            "2. Whisk the eggs, water, salt and paprika 30 seconds until just combined.",
            "3. Melt the butter in the chorizo oil over medium heat 30 seconds.",
            "4. Pour in the eggs. Stir slowly 20 seconds, then leave to set 30 seconds.",
            "5. Scatter chorizo and Manchego over one half; cook 20 seconds. Fold, slide onto a warm plate, scatter parsley on top.",
            "",
            "Variations: swap Manchego for aged Cheddar and add pickled jalapeno; or use sobrasada for a softer, spreadable heat.",
            "",
            "Tips: 1) Fry the chorizo first: its paprika oil seasons the eggs. 2) Go easy on salt: chorizo and Manchego bring plenty. 3) Pull the pan off while the centre still trembles; it sets to silk.",
        ],
        "marks": {"complete": 10, "tasty": 9, "clear": 8, "inventive": 8, "fluffy": 7},
    },
    {
        "name": "Smoked Salmon and Dill",
        "lines": [
            "Smoked Salmon and Dill Omelette",
            "Serves 1 · 10 min · 20 cm pan.",
            "",
            "You need: 3 large eggs, 1 tbsp cold water, 1/4 tsp salt, a pinch of black pepper, 20 g unsalted butter, 40 g smoked salmon, torn, 1 tbsp creme fraiche, 1 tsp dill, 1 tsp lemon zest.",
            "",
            "1. Whisk the eggs, water, salt and pepper 30 seconds until just combined.",
            "2. Melt the butter over medium-low heat 45 seconds, foaming not browned.",
            "3. Pour in the eggs. Stir slowly 20 seconds, then leave to set 30 seconds.",
            "4. Lay the salmon on one half, dot with creme fraiche; cook 20 seconds more.",
            "5. Fold, slide onto a warm plate, scatter dill and lemon zest on top.",
            "",
            "Variations: swap salmon for 40 g hot-smoked trout and 1 tsp capers; or go bagel-style: cream cheese for creme fraiche, everything-bagel seasoning on top.",
            "",
            "Tips: 1) Add the salmon at the end, never at the start: heat makes it dry and grey. 2) Medium-low heat keeps the eggs pale gold, never browned. 3) Dot the creme fraiche on after folding: direct heat splits it.",
        ],
        "marks": {"complete": 10, "tasty": 9, "clear": 9, "inventive": 8, "fluffy": 9},
    },
    {
        "name": "Prawn, Chilli and Lime",
        "lines": [
            "Prawn, Chilli and Lime Omelette",
            "Serves 1 · 12 min · 20 cm pan.",
            "",
            "You need: 3 large eggs, 1 tbsp cold water, 1/4 tsp salt, 60 g small cooked prawns, 1 red chilli, deseeded and sliced, 15 g unsalted butter, 1 tsp lime zest, 1 tbsp coriander leaves.",
            "",
            "1. Whisk the eggs, water and salt 30 seconds until just combined.",
            "2. Melt the butter over medium heat 45 seconds until foaming.",
            "3. Pour in the eggs. Stir slowly 20 seconds, then leave to set 30 seconds.",
            "4. Scatter the prawns and chilli over one half; cook 20 seconds just to warm through.",
            "5. Fold, slide onto a warm plate, finish with lime zest and coriander.",
            "",
            "Variations: swap prawns for 60 g crab meat and a pinch of ginger; or add 1 tsp fish sauce to the eggs for a Thai turn.",
            "",
            "Tips: 1) Prawns go in last: a minute too long turns them rubbery. 2) Lime zest on top, not juice in the eggs: acid before cooking dulls the colour. 3) Medium heat keeps the eggs pale gold; high heat browns them before the prawns warm.",
        ],
        "marks": {"complete": 10, "tasty": 8, "clear": 9, "inventive": 8, "fluffy": 8},
    },
    {
        "name": "Caramelised Onion and Gruyere",
        "lines": [
            "Caramelised Onion, Gruyere and Thyme Omelette",
            "Serves 1 · 20 min · 20 cm pan.",
            "",
            "You need: 3 large eggs, 1 tbsp cold water, 1/4 tsp salt, 1 small onion, sliced, 15 g unsalted butter, 1 tsp olive oil, 30 g Gruyere, grated, 1/2 tsp thyme leaves.",
            "",
            "1. Cook the onion in the oil over low heat 10 minutes until soft and golden; set aside.",
            "2. Whisk the eggs, water and salt 30 seconds until just combined.",
            "3. Melt the butter over medium heat 45 seconds until foaming.",
            "4. Pour in the eggs. Stir slowly 20 seconds, then leave to set 30 seconds.",
            "5. Top one half with onion and Gruyere; cook 20 seconds. Fold, slide onto a warm plate, scatter thyme on top.",
            "",
            "Variations: swap Gruyere for Comte and add a teaspoon of Dijon; or stir 1 tsp balsamic into the onions at the end for a sweet-sour edge.",
            "",
            "Tips: 1) Low and slow for the onions: rushed ones stay sharp and pale. 2) Gruyere melts fast, so it goes on last and the heat stays medium. 3) Take the pan off while the top is still glossy; it sets on the plate.",
        ],
        "marks": {"complete": 10, "tasty": 8, "clear": 9, "inventive": 7, "fluffy": 8},
    },
    {
        "name": "Courgette, Mint and Ricotta",
        "lines": [
            "Courgette, Mint and Ricotta Omelette",
            "Serves 1 · 12 min · 20 cm pan.",
            "",
            "You need: 3 large eggs, 1 tbsp cold water, 1/4 tsp salt, 1/2 courgette, diced, 15 g unsalted butter, 40 g ricotta, 1 tbsp mint, torn, 1 tsp lemon zest.",
            "",
            "1. Fry the courgette in half the butter over medium-high heat 3 minutes until golden at the edges; set aside.",
            "2. Whisk the eggs, water and salt 30 seconds until just combined.",
            "3. Melt the rest of the butter over medium heat 30 seconds until foaming.",
            "4. Pour in the eggs. Stir slowly 20 seconds, then leave to set 30 seconds.",
            "5. Scatter courgette and ricotta over one half; cook 20 seconds. Fold, slide onto a warm plate, top with mint and zest.",
            "",
            "Variations: swap ricotta for goat cheese and add pine nuts; or use peas and basil when courgettes are out of season.",
            "",
            "Tips: 1) Brown the courgette first: raw dice steam the eggs soggy. 2) Ricotta goes on in spoonfuls at the end; it softens without melting away. 3) Mint and zest go on after folding: heat dulls them both.",
        ],
        "marks": {"complete": 10, "tasty": 7, "clear": 8, "inventive": 8, "fluffy": 8},
    },
    {
        "name": "Nduja and Mozzarella",
        "lines": [
            "Nduja and Mozzarella Omelette",
            "Serves 1 · 10 min · 20 cm pan.",
            "",
            "You need: 3 large eggs, 1 tbsp cold water, 1/4 tsp salt, 1 tbsp nduja, 40 g mozzarella, torn, 20 g unsalted butter, 1 tbsp basil leaves, torn, 1 tsp honey.",
            "",
            "1. Whisk the eggs, water and salt 30 seconds until just combined.",
            "2. Melt the butter over medium heat 45 seconds until foaming.",
            "3. Pour in the eggs. Stir slowly 20 seconds, then leave to set 30 seconds.",
            "4. Dot the nduja over one half, scatter mozzarella on top; cook 30 seconds until melted.",
            "5. Fold, slide onto a warm plate, top with basil and a drizzle of honey.",
            "",
            "Variations: swap mozzarella for burrata and skip the honey; or use chorizo and Manchego for a firmer, smokier bite.",
            "",
            "Tips: 1) Nduja melts into the eggs, so a tablespoon is plenty: more drowns them. 2) Honey on top, not in the pan: it burns in seconds over heat. 3) Medium heat keeps the cheese stretchy; high heat splits the nduja oil out.",
        ],
        "marks": {"complete": 10, "tasty": 8, "clear": 9, "inventive": 8, "fluffy": 7},
    },
    {
        "name": "Asparagus and Parmesan",
        "lines": [
            "Asparagus, Parmesan and Lemon Omelette",
            "Serves 1 · 12 min · 20 cm pan.",
            "",
            "You need: 3 large eggs, 1 tbsp cold water, 1/4 tsp salt, 4 asparagus spears, trimmed, 20 g unsalted butter, 25 g Parmesan, shaved, 1 tsp lemon zest, 1 tbsp chives.",
            "",
            "1. Blanch the asparagus in boiling water 2 minutes; drain, cut into short lengths.",
            "2. Whisk the eggs, water and salt 30 seconds until just combined.",
            "3. Melt the butter over medium heat 45 seconds until foaming.",
            "4. Pour in the eggs. Stir slowly 20 seconds, then leave to set 30 seconds.",
            "5. Lay the asparagus over one half, scatter Parmesan on top; cook 20 seconds. Fold, slide onto a warm plate, finish with zest and chives.",
            "",
            "Variations: swap asparagus for green beans and add toasted almonds; or use peas and mint in spring.",
            "",
            "Tips: 1) Blanch, don't fry: asparagus stays green and snappy. 2) Shaved Parmesan melts in seconds, so it goes on at the very end. 3) Pull the pan off while the centre still shines; it finishes to custard on the plate.",
        ],
        "marks": {"complete": 10, "tasty": 8, "clear": 9, "inventive": 7, "fluffy": 8},
    },
    {
        "name": "Roast Squash and Sage",
        "lines": [
            "Squash, Sage and Brown Butter Omelette",
            "Serves 1 · 15 min · 20 cm pan.",
            "",
            "You need: 3 large eggs, 1 tbsp cold water, 1/4 tsp salt, 80 g butternut squash, diced, 25 g unsalted butter, 6 sage leaves, 20 g Parmesan, 1 tsp maple syrup.",
            "",
            "1. Fry the squash in half the butter over medium heat 6 minutes until tender and golden; set aside.",
            "2. Whisk the eggs, water and salt 30 seconds until combined.",
            "3. Melt the rest of the butter over medium heat until amber; fry the sage 20 seconds until crisp, lift out.",
            "4. Pour in the eggs. Stir slowly 20 seconds, then leave to set 30 seconds.",
            "5. Scatter squash and Parmesan over one half; cook 20 seconds. Fold, slide onto a warm plate, top with sage and maple syrup.",
            "",
            "Variations: swap squash for sweet potato and add smoked paprika; or use blue cheese for bite.",
            "",
            "Tips: 1) Fry the squash until golden: pale dice go watery. 2) Brown butter carries the sage flavour through the eggs. 3) Take it off while the top is still wet-looking; the fold finishes it gently.",
        ],
        "marks": {"complete": 10, "tasty": 8, "clear": 8, "inventive": 8, "fluffy": 8},
    },
    {
        "name": "Crab, Spring Onion and Ginger",
        "lines": [
            "Crab, Spring Onion and Ginger Omelette",
            "Serves 1 · 10 min · 20 cm pan.",
            "",
            "You need: 3 large eggs, 1 tbsp cold water, 1/4 tsp salt, 50 g white crab meat, 1 spring onion, sliced, 1/2 tsp grated ginger, 15 g unsalted butter, 1 tsp soy sauce, 1 tsp sesame seeds.",
            "",
            "1. Whisk the eggs, water, salt and ginger 30 seconds until just combined.",
            "2. Melt the butter over medium heat 45 seconds until foaming.",
            "3. Pour in the eggs. Stir slowly 20 seconds, then leave to set 30 seconds.",
            "4. Scatter the crab over one half; cook 20 seconds just to warm through.",
            "5. Fold, slide onto a warm plate, drizzle with soy sauce and top with spring onion and sesame seeds.",
            "",
            "Variations: swap crab for 50 g cooked prawns and a squeeze of lime; or add 1 tsp chilli crisp for heat.",
            "",
            "Tips: 1) Crab goes in last: it only needs warming, not cooking. 2) Ginger in the eggs, not on top: it perfumes the whole omelette. 3) Medium-low heat keeps the eggs pale; high heat toughens crab in seconds.",
        ],
        "marks": {"complete": 10, "tasty": 9, "clear": 8, "inventive": 7, "fluffy": 8},
    },
]


def recipe_text(recipe):
    """Join a recipe's lines into its entry text (no trailing newline)."""
    return "\n".join(recipe["lines"])


def total_marks(marks):
    """Add the five 0-10 marks; every mark must be present and in range."""
    expected = ("complete", "tasty", "clear", "inventive", "fluffy")
    if tuple(marks) != expected:
        raise ValueError(f"marks must list {expected} in order, got {tuple(marks)}")
    for key, value in marks.items():
        if not isinstance(value, int) or not 0 <= value <= 10:
            raise ValueError(f"mark {key}={value!r} is not an integer 0-10")
    return sum(marks.values())


def validate_recipe(text, name):
    """Reject any candidate that breaks the entry gate or reads as filler."""
    if not text.strip():
        raise ValueError(f"{name}: recipe is blank")
    if len(text) > GATE_LIMIT:
        raise ValueError(f"{name}: {len(text)} chars, over the {GATE_LIMIT} gate")
    non_ws = len("".join(text.split()))
    if not 1 <= non_ws <= GATE_LIMIT:
        raise ValueError(f"{name}: {non_ws} non-whitespace chars, outside 1-{GATE_LIMIT}")
    lowered = text.lower()
    for phrase in FORBIDDEN:
        if phrase in lowered:
            raise ValueError(f"{name}: uses worn-out phrasing {phrase!r}")
    for section in ("You need:", "Variations:", "Tips:"):
        if section not in text:
            raise ValueError(f"{name}: missing {section} section")
    variations = text.split("Variations:", 1)[1].split("Tips:", 1)[0]
    if "; or " not in variations:
        raise ValueError(f"{name}: Variations must offer two ideas separated by '; or '")
    tips = text.split("Tips:", 1)[1]
    if not all(f"{n})" in tips for n in (1, 2, 3)):
        raise ValueError(f"{name}: Tips must carry three numbered tips")


def choose_winner(recipes):
    """Highest total wins; ties go to the shorter text. Deterministic."""
    best_text = None
    best_key = None
    best_name = None
    for recipe in recipes:
        text = recipe_text(recipe)
        validate_recipe(text, recipe["name"])
        key = (total_marks(recipe["marks"]), -len(text))
        if best_key is None or key > best_key:
            best_key, best_text, best_name = key, text, recipe["name"]
    return best_name, best_text


def main(argv):
    name, text = choose_winner(RECIPES)
    ENTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    ENTRY_PATH.write_text(text, encoding="utf-8")
    sys.stdout.write(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
