# -*- coding: utf-8 -*-
"""Plans de la vidéo : (id, début s, hero?, scène). Génère prompts.md et prompts.json."""
import json
STYLE = ("Single full-frame vertical 9:16 illustration, one scene only, pure black background. Set and architecture drawn only as thin white chalk-like line art; "
         "key props fully colored and shaded in rich gold, deep red and warm brown. Characters are simple emoji-style stickmen: smooth round head, no nose, expressive eyes and eyebrows, "
         "thick clean outlines, soft cartoon shading, yellow hands and feet. Dark cinematic mood, one warm light source, high contrast, no text except where a sign is named.")
HERO = " The clerk (same character as the reference image): smooth round yellow head, no nose, small round glasses, green eyeshade visor, white shirt, black bow tie, grey vest."
VILL = " Villagers have smooth round white heads, no nose, simple worn clothes."
SHOTS = [
 ("01", 0.00, 1, "the clerk proudly holding up one golden sheet of paper, a small sign next to him reading $19, warm gold glow on his face"),
 ("02", 3.84, 0, "wide chalk-line village at night, every window suddenly glowing gold, small stickmen cheering in the street"),
 ("03", 6.88, 0, "empty chalk-line village street, grey silhouettes of villagers pulling out empty pockets turned inside out, dark gloomy mood"),
 ("04", 9.84, 0, "a farmer with a worn straw hat and overalls holding empty hands open, dead brown dry crops behind him." + VILL),
 ("05", 11.28, 0, "a factory worker with a flat cap showing empty hands, rusty tools on the ground." + VILL),
 ("06", 12.40, 0, "a chalk-line bank building with closed doors and a padlock, an open empty gold vault inside, cobwebs."),
 ("07", 13.84, 0, "wide view of a small poor chalk-line town with a wooden sign reading QUINCY, tiny shabby houses, dusty road."),
 ("08", 16.24, 0, "grey silhouettes of villagers huddled together looking afraid, fear lines above their heads, a single dim lantern."),
 ("09", 18.72, 1, "the clerk alone at night looking thoughtful, one finger raised as if he has an idea, a red and gold soda bottle glowing on a table in front of him. No logo on the bottle."),
 ("10", 20.88, 1, "the clerk lifting the red and gold soda bottle high with a confident smile, warm gold glow. No logo."),
 ("11", 23.68, 0, "a giant glowing red and gold glass soda bottle in the center, golden rays around it, tiny stars. No logo, no text."),
 ("12", 25.92, 1, "the clerk knocking on a wooden door of a small house, holding a golden paper under his arm."),
 ("13", 28.40, 1, "the clerk holding out a golden paper to a villager, a small sign reading SHARE $19 next to them." + VILL),
 ("14", 31.16, 0, "a big red and gold soda bottle drawn as a puzzle, one single golden puzzle piece lifted out and glowing."),
 ("15", 33.04, 0, "a group of villagers laughing and pointing, question marks above their heads, the clerk small on the edge." + VILL),
 ("16", 35.20, 0, "a villager with a thought bubble showing a loaf of bread, next to a golden paper crossed out with a red X." + VILL),
 ("17", 38.32, 0, "a family of villagers (father, mother, child) with white round heads listening carefully, warm light on their faces." + VILL),
 ("18", 41.36, 1, "the clerk shaking hands with a smiling farmer in a straw hat, warm gold glow." + VILL),
 ("19", 42.56, 0, "a few gold coins and a golden paper on a bank counter, a villager's hand placing the coins." + VILL),
 ("20", 44.96, 0, "a big chalk-line wall calendar with pages flying away and a large clock with spinning hands, colored in gold and red."),
 ("21", 49.92, 0, "shop shelves full of red and gold soda bottles, a gold chalk-line map of America behind them. No logo."),
 ("22", 52.56, 0, "a pile of golden papers growing upward like a golden tree, coins falling like leaves, gold glow."),
 ("23", 55.04, 0, "the poor chalk-line town at dawn, first golden sunlight touching the roofs, villagers looking up with surprise." + VILL),
 ("24", 57.60, 0, "new chalk-line houses, a shiny red car, and a bright golden light of hope above the town."),
 ("25", 60.88, 0, "a crowd of grey silhouettes with sixty-seven glowing gold heads among them, a small gold sign with the number 67."),
 ("26", 65.04, 0, "the whole village shining in gold like a crown on a hill, golden banner on top."),
 ("27", 68.56, 0, "a big wooden welcome sign at the entrance of the town reading MILLIONAIRES, gold coins around it, villagers waving." + VILL),
 ("28", 72.08, 1, "the clerk looking straight at the viewer, calm serious face, a dark road behind him."),
 ("29", 74.24, 1, "the clerk standing in front of a very small chalk door, a thought bubble showing a golden city of the future above the door."),
 ("30", 76.36, 0, "a giant price tag reading $19 in front of the camera hiding a golden horizon behind it."),
 ("31", 80.20, 1, "the clerk seen from behind at the bottom of a tall golden staircase going up into the light."),
 ("32", 82.64, 1, "the clerk climbing the golden stairs, one step after another, determined smile, motion lines."),
 ("33", 85.60, 1, "the clerk placing his foot on the first golden step, sunrise behind him, gold light."),
 ("34", 87.88, 1, "close-up of the clerk's smiling yellow face, one thumb up, soft gold glow."),
]
def full(s):
    return STYLE + " Scene: " + s[3] + (HERO if s[2] else "")
if __name__ == "__main__":
    out = ["# Prompts image : The $19 Shares (Coca-Cola Millionaires)\n", "Fiche : refs/hero.png (job 8da3a32d-c807-4d38-bc23-73de98443586). Images `NN.png` dans `images/`.\n"]
    for i, s in enumerate(SHOTS):
        end = SHOTS[i+1][1] if i+1 < len(SHOTS) else 89.58
        out.append(f"**{s[0]}** ({s[1]:.2f} → {end:.2f} s)\n```\n{full(s)}\n```\n")
    open("prompts.md", "w", encoding="utf-8").write("\n".join(out))
    json.dump([{"id": s[0], "start": s[1], "hero": bool(s[2]), "prompt": full(s)} for s in SHOTS], open("prompts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(SHOTS), "plans")
