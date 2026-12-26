GAS_PHRASES = ["gas leak", "gas smell", "smell of gas", "gas ki smell", "gas ki badboo",
               "गैस लीक", "गैस की बदबू"]

DANGER_PHRASES = ["burning", "burnt", "smoke", "spark", "sparking", "electric shock",
                  "shock lag", "current lag", "fire", "jalne ki", "jal raha", "dhuan",
                  "chingari", "aag", "जलने", "जल रहा", "धुआं", "धुआँ", "चिंगारी", "करंट", "आग"]

GAS_MESSAGE = ("Do not touch any switch or plug. Open the windows, leave the area "
               "and call the gas emergency number 1906.")
ELECTRIC_MESSAGE = ("Do not use the appliance. Switch it off and unplug it only if safe. "
                    "If it is sparking or giving shocks, do not touch it. "
                    "For fire or smoke call 101 or 112.")

def check_danger(text):
    for mark in ",.!?।":
        text = text.replace(mark, " ")
    text = " " + " ".join(text.lower().split()) + " "  # spaces mark where words start and end

    if any(f" {p} " in text for p in GAS_PHRASES):
        return GAS_MESSAGE
    if any(f" {p} " in text for p in DANGER_PHRASES):
        return ELECTRIC_MESSAGE
    return None
