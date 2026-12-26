"""Fester Schluss fuer jedes animierte Video und jeden Short: Hinweis auf den KI Kanal und den Link in der Bio."""
PROMO = ("Übrigens, dieser Kanal läuft komplett automatisch mit KI. Wie du mit deinem eigenen YouTube Kanal "
         "Geld verdienen kannst, erfährst du über den Link in der Bio.")
L = 'stroke="#2a0f22" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"'
SVG = ('<rect width="1000" height="1000" fill="#1b2a4a"/>{{stars}}'
       f'<g id="ph"><rect x="330" y="300" width="340" height="560" rx="46" fill="#f4ead5" {L}/>'
       f'<rect x="360" y="350" width="280" height="420" rx="16" fill="#e94b3c" {L}/>'
       f'<path d="M465 500 L465 620 L565 560 Z" fill="#f4ead5" {L}/>'
       f'<circle cx="500" cy="815" r="18" fill="#2a0f22"/></g>'
       '<g id="c1"><g transform="translate(220 640) scale(0.7)">{{coin}}</g></g>'
       '<g id="c2"><g transform="translate(790 560) scale(0.6)">{{coin}}</g></g>'
       '<g id="ar"><g transform="translate(800 230) scale(0.7)">{{arrow}}</g></g>')
SCENE = {"say": PROMO, "cap": ["Dieser Kanal läuft mit KI.", "Eigener Kanal? Link in Bio."], "svg": SVG,
         "anim": [{"id": "ph", "p": "s", "f": 0, "t": 1, "a": 0, "b": 0.12, "e": "back", "ox": 500, "oy": 580},
                  {"id": "c1", "p": "y", "f": 260, "t": 0, "a": 0.1, "b": 0.3, "e": "bounce"},
                  {"id": "c2", "p": "y", "f": 300, "t": 0, "a": 0.2, "b": 0.4, "e": "bounce"},
                  {"id": "ar", "p": "float", "f": 18, "t": 1.2}],
         "outro": True}


PROMO_SHORT = "Dieser Kanal läuft komplett mit KI. Eigenen Kanal starten? Link in der Bio."


def add_outro(A):
    """Teil outro=long fuer das lange Video, outro=short (kuerzer gesprochen) fuer jeden Short."""
    if not any(p.get("outro") for p in A["parts"]):
        A["parts"].append({"title": "Dein eigener KI Kanal", "short": False, "outro": "long", "scenes": [dict(SCENE)]})
        A["parts"].append({"title": "", "short": False, "outro": "short", "scenes": [dict(SCENE, say=PROMO_SHORT)]})
    return A
