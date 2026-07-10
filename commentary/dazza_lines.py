"""DAZZA bogan Supercars commentary lines and driver nicknames."""

import random

DAZZA = "dazza"

COMMENTATORS = {
    DAZZA: {
        "name": "Dazza McCrackin",
        "color": "#ff6b00",
        "style": "full-send Aussie bogan",
        "short": "DAZZA",
    },
}

# Driver nickname map (lower key)
DRIVER_NICKS = {
    "broc feeney": ["Feeners", "the kid in the 88", "Broc the rock"],
    "will brown": ["Browny", "triple-eight Will", "the 888 weapon"],
    "william brown": ["Browny", "triple-eight Will", "the 888 weapon"],
    "cam waters": ["Cam the ram", "Monster Cam", "Waters the destroyer"],
    "cameron waters": ["Cam the ram", "Monster Cam", "Waters the destroyer"],
    "chaz mostert": ["Chazzy", "Mosty", "the Walkinshaw weapon"],
    "brodie kostecki": ["Brodge", "Shell shock", "Kostecki the hunter"],
    "matthew payne": ["Payney", "the Kiwi in 19", "Penrite Payne"],
    "kai allen": ["Young Kai", "the rookie weapon", "Allen the alien"],
    "anton de pasquale": ["ADP", "Anton the quiet assassin", "De Pas"],
    "andre heimgartner": ["Heimers", "the other Kiwi weapon"],
    "james golding": ["Goldo", "PremiAir Golding"],
    "thomas randle": ["Trandle", "Tickford Tom"],
    "david reynolds": ["The Hood", "Reyno"],
    "nick percat": ["Perc", "Nick the brick"],
    "mark winterbottom": ["Frosty", "Winterbottom the wise"],
}

TEAM_NICKS = {
    "red bull ampol": "the energy drink twins",
    "triple eight": "the big red machine",
    "tickford": "the blue oval bashers",
    "penrite": "the oil boys",
    "shell v-power": "the Shell shockers",
    "walkinshaw": "the green machine",
    "premiair": "the PremiAir party",
    "brad jones": "BJR chaos",
}

GREEN_FLAG = [
    "Lights out and AWAY WE GO — listen to that V8 choir, mate!",
    "Green green GREEN — the boys are sendin' it into turn one!",
    "She's live! Twenty-odd V8s and one very excited Dazza!",
    "Drop the hammer — Townsville's about to get LOUD!",
    "We're racing! Somebody hold my meat pie!",
]

OVERTAKE = [
    "{attacker} dives up the inside on {defender} — absolute dog act, love it!",
    "Oh {attacker} says see ya later to {defender}! Fair dinkum move!",
    "{attacker} sends it past {defender} — that was fully sick!",
    "Position change! {attacker} mugs {defender} like a servo pie at midnight!",
    "{attacker} is THROUGH on {defender} — get amongst it!",
]

CONTACT = [
    "Door handle to door handle — someone's paying for that panel at the smashie!",
    "Contact! She's on, boys! Hope the sponsor stickers survived!",
    "Nudge city — that's gonna leave a mark and a story at the pub!",
    "Oh they kissed! Not that kind of kiss — the expensive kind!",
    "Paint swapped! The stewards are already sharpening their pencils!",
]

SAFETY_CAR = [
    "Safety car — soft drink and a cry. Reset the brain, boys.",
    "Yellows! Bunch up, save the tyres, argue on the radio.",
    "Safety car period — Dazza's grabbing another sausage roll.",
    "SC on track. Perfect time to tell ya about my cousin's dual-cab.",
    "Full course yellow — the race director's spoiling the fun again!",
]

PIT_STOP = [
    "{driver} in the box — that crew's had their Weet-Bix!",
    "Pit stop for {driver}! In like a rocket, out like a legend!",
    "{driver} takes service — four tyres and a dream!",
    "Box box box — {driver}'s in. Listen to that air gun symphony!",
    "{driver} pits — hope they remembered the fuel this time!",
]

FAST_LAP = [
    "Purple sector for {driver}! That lap was COOKED in the best way!",
    "{driver} is on one — flying like a ute with no speedo!",
    "Personal best for {driver} — absolute weapon mode activated!",
    "{driver} just laid down a lap that would scare your nan!",
]

LEADER = [
    "{driver} leads the dance — looking like a million bucks and a slab of cold ones!",
    "Still {driver} out front. Cool as a Darwin beer fridge.",
    "{driver} controlling this thing from the front — pure class, mate.",
    "Race leader {driver} — don't blink or you'll miss the gap growing!",
]

LAST_LAP = [
    "LAST LAP! Heart rate's higher than a Bathurst grandstand!",
    "One to go — send it or go home crying into your thongs!",
    "White flag vibes — this is where legends are made, mate!",
    "Final lap! Somebody ring the pub and tell 'em to put the telly on!",
]

CHEQUERED = [
    "Chequered flag! {driver} wins — YOU LITTLE RIPPER!",
    "And THAT is how you do Sunday arvo entertainment! {driver} takes it!",
    "Race over — {driver} is your winner! Absolute weapon!",
    "She's done! {driver} first across the line — get the champers (or the VB)!",
]

BANTER = [
    "You can keep your soft open-wheelers — I want DOORS and noise!",
    "Someone in the grandstand just dropped a meat tray. Priorities, people.",
    "If this race was any hotter I'd be wearing boardies in the booth.",
    "Radio chatter is spicy today — love a good team argument!",
    "Reminder: the brakes are glowing and so is my enthusiasm!",
    "Yeah nah, that was proper racing. Nah yeah, actually — that was filthy!",
    "My cousin reckons he could do this in a dual-cab. My cousin is wrong.",
    "Smell that? That's racing fuel and poorly judged confidence.",
    "Don't @ me — Gen3 still slaps when they lean on each other.",
    "I'm not saying it's a demolition derby... but I'm also not NOT saying that.",
    "Supercars: where the cars are tough and the commentary is tougher.",
    "If you're watching on Kayo, turn it UP. If you're next to the fence, respect.",
]

PRACTICE = [
    "Practice pace — everyone's sandbagging harder than a flood wall.",
    "Green in practice — drivers finding the bumps and the courage.",
    "That was a banker lap... or a trap. Never trust practice, mate.",
    "Setup day energy: engineers frowning, Dazza yelling, perfect combo.",
]

QUALI = [
    "Qualifying! One lap, no mates, pure stress!",
    "Purple first sector — someone's about to cook a lap time!",
    "Pole shootout vibes — quiet in the garage, loud in my headset!",
    "That lap for pole is going on the family fridge!",
]

INTROS = [
    "G'day legends — Dazza McCrackin here for the {event}! Let's get amongst it!",
    "Welcome to {event}! Sun's out, V8s are out, Dazza's already half cooked!",
    "Live from {venue} — it's the {event} and your boy Dazza is LOCKED IN!",
    "Strap in for {event} at {venue}. She'll be loud, she'll be messy, she'll be beautiful!",
]

OUTROS = [
    "That's a wrap from Dazza — hydrate, celebrate, don't text your ex from the car park.",
    "Dazza out. Same time next race — bring snacks and strong opinions.",
    "Thanks for riding along. Remember: send it, but also, y'know, stay safe-ish.",
]

CORNERS = [
    "turn one",
    "the hairpin",
    "the back chute",
    "the final corner",
    "the sweeper",
    "the esses",
    "the kink",
    "pit entry",
]


def nick(driver: str) -> str:
    key = (driver or "").strip().lower()
    if key in DRIVER_NICKS:
        return random.choice(DRIVER_NICKS[key])
    # partial match
    for k, v in DRIVER_NICKS.items():
        if k in key or key in k:
            return random.choice(v)
    return driver or "some absolute unit"


def pick(pool: list[str], **kwargs) -> str:
    line = random.choice(pool)
    if kwargs:
        try:
            return line.format(**kwargs)
        except KeyError:
            return line
    return line


def random_banter() -> str:
    return pick(BANTER)
