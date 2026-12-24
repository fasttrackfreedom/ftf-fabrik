"""Erzeugt props.json (Grundfiguren fuer die Szenen) und ein Vorschaublatt props.png."""
import json
L = 'stroke="#2a0f22" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"'
K = 'stroke="#2a0f22" stroke-linejoin="round" stroke-linecap="round"'
P = {
"ship": f'<g><path d="M-190 40 L190 40 L150 110 L-150 110 Z" fill="#8b4a2b" {L}/><rect x="-150" y="20" width="300" height="24" fill="#6e3a22" {L}/><line x1="-60" y1="20" x2="-60" y2="-210" {L}/><line x1="70" y1="20" x2="70" y2="-230" {L}/><path d="M-60 -195 Q-5 -150 -60 -20 Q-130 -100 -60 -195Z" fill="#f4ead5" {L}/><path d="M70 -215 Q140 -150 70 -30 Q-5 -120 70 -215Z" fill="#f4ead5" {L}/><path d="M70 -230 L120 -215 L70 -200Z" fill="#e94b3c" {L}/><circle cx="-110" cy="75" r="9" fill="#2a0f22"/><circle cx="0" cy="75" r="9" fill="#2a0f22"/><circle cx="110" cy="75" r="9" fill="#2a0f22"/></g>',
"sea": f'<g><rect x="0" y="0" width="1000" height="420" fill="#2f7fb5"/><path d="M0 0 Q62 -30 125 0 T250 0 T375 0 T500 0 T625 0 T750 0 T875 0 T1000 0 L1000 30 L0 30Z" fill="#4aa3d8" {L}/><path d="M120 120 q30 -16 60 0 M520 170 q30 -16 60 0 M820 110 q30 -16 60 0 M300 260 q30 -16 60 0" fill="none" stroke="#9ad2f2" stroke-width="8" stroke-linecap="round"/></g>',
"barrel": f'<g><path d="M-70 -95 Q-95 0 -70 95 L70 95 Q95 0 70 -95 Z" fill="#b06a3b" {L}/><path d="M-84 -45 L84 -45 M-84 45 L84 45" {L} fill="none"/><ellipse cx="0" cy="-95" rx="70" ry="16" fill="#8b4a2b" {L}/><line x1="-25" y1="-80" x2="-25" y2="90" stroke="#8b4a2b" stroke-width="5"/><line x1="25" y1="-80" x2="25" y2="90" stroke="#8b4a2b" stroke-width="5"/></g>',
"crate": f'<g><rect x="-90" y="-80" width="180" height="160" rx="6" fill="#d9a35b" {L}/><path d="M-90 -80 L90 80 M90 -80 L-90 80" {L} fill="none"/><rect x="-90" y="-80" width="180" height="160" rx="6" fill="none" {L}/></g>',
"lifeboat": f'<g><path d="M-140 0 L140 0 Q120 60 0 60 Q-120 60 -140 0Z" fill="#e94b3c" {L}/><rect x="-140" y="-8" width="280" height="14" rx="6" fill="#f4ead5" {L}/><line x1="-60" y1="-5" x2="-150" y2="70" {L}/><line x1="60" y1="-5" x2="150" y2="70" {L}/><circle cx="-30" cy="-40" r="22" fill="#f2c9a0" {L}/><circle cx="30" cy="-40" r="22" fill="#f2c9a0" {L}/></g>',
"flame": f'<g><path d="M0 -130 Q70 -60 60 10 Q60 80 0 90 Q-60 80 -60 10 Q-65 -50 -15 -80 Q-10 -40 10 -30 Q20 -80 0 -130Z" fill="#ff8a2b" {L}/><path d="M0 -30 Q35 10 28 45 Q20 75 0 75 Q-25 75 -28 45 Q-30 15 0 -30Z" fill="#ffd23f"/></g>',
"spark": f'<g><path d="M0 -120 L22 -30 L110 -50 L38 10 L95 90 L5 45 L-40 120 L-30 30 L-115 20 L-35 -25 Z" fill="#ffd23f" {L}/></g>',
"vapor": '<g fill="none" stroke="#c8f0d8" stroke-width="10" stroke-linecap="round" opacity="0.9"><path d="M-40 60 q-20 -30 0 -60 q20 -30 0 -60"/><path d="M0 70 q-20 -30 0 -60 q20 -30 0 -60 q-20 -30 0 -50"/><path d="M40 60 q-20 -30 0 -60 q20 -30 0 -60"/></g>',
"person": f'<g><path d="M-55 160 L-55 40 Q-55 -10 0 -10 Q55 -10 55 40 L55 160Z" fill="#4d7cc7" {L}/><circle cx="0" cy="-60" r="45" fill="#f2c9a0" {L}/><circle cx="-15" cy="-62" r="5" fill="#2a0f22"/><circle cx="15" cy="-62" r="5" fill="#2a0f22"/></g>',
"magnifier": f'<g><line x1="55" y1="55" x2="140" y2="140" stroke="#2a0f22" stroke-width="30" stroke-linecap="round"/><line x1="60" y1="60" x2="135" y2="135" stroke="#8b4a2b" stroke-width="16" stroke-linecap="round"/><circle cx="0" cy="0" r="85" fill="#bfe6f5" fill-opacity="0.6" {K} stroke-width="14"/><path d="M-45 -30 Q-35 -55 -10 -60" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round"/></g>',
"question": f'<g><circle r="110" fill="#ffd23f" {L}/><text y="58" font-family="Poppins" font-weight="bold" font-size="170" text-anchor="middle" fill="#2a0f22">?</text></g>',
"clock": f'<g><circle r="120" fill="#f4ead5" {L}/><g stroke="#2a0f22" stroke-width="8" stroke-linecap="round"><line x1="0" y1="-100" x2="0" y2="-85"/><line x1="100" y1="0" x2="85" y2="0"/><line x1="0" y1="100" x2="0" y2="85"/><line x1="-100" y1="0" x2="-85" y2="0"/></g><line x1="0" y1="0" x2="0" y2="-75" stroke="#2a0f22" stroke-width="12" stroke-linecap="round"/><circle r="12" fill="#2a0f22"/></g>',
"calendar": f'<g><rect x="-110" y="-100" width="220" height="210" rx="18" fill="#f4ead5" {L}/><rect x="-110" y="-100" width="220" height="60" rx="18" fill="#e94b3c" {L}/><line x1="-60" y1="-120" x2="-60" y2="-80" {L}/><line x1="60" y1="-120" x2="60" y2="-80" {L}/></g>',
"pin": f'<g><path d="M0 110 Q-90 0 -90 -40 A90 90 0 1 1 90 -40 Q90 0 0 110Z" fill="#e94b3c" {L}/><circle cx="0" cy="-40" r="32" fill="#f4ead5" {L}/></g>',
"coin": f'<g><circle r="90" fill="#ffc83d" {L}/><circle r="65" fill="none" stroke="#d99a1e" stroke-width="8"/><text y="32" font-family="Poppins" font-weight="bold" font-size="96" text-anchor="middle" fill="#a8700f">€</text></g>',
"bill": f'<g><rect x="-150" y="-75" width="300" height="150" rx="12" fill="#8fd18a" {L}/><circle r="45" fill="#c9eec4" {L}/><text y="22" font-family="Poppins" font-weight="bold" font-size="60" text-anchor="middle" fill="#2f7a3a">€</text></g>',
"chart": f'<g><rect x="-160" y="-130" width="320" height="260" rx="16" fill="#f4ead5" {L}/><rect x="-110" y="40" width="50" height="60" fill="#4aa3d8" {L}/><rect x="-25" y="-10" width="50" height="110" fill="#4aa3d8" {L}/><rect x="60" y="-70" width="50" height="170" fill="#ffd23f" {L}/></g>',
"bulb": f'<g><path d="M-70 -20 A80 80 0 1 1 70 -20 Q50 20 40 60 L-40 60 Q-50 20 -70 -20Z" fill="#ffe27a" {L}/><rect x="-40" y="60" width="80" height="40" rx="8" fill="#9a9a9a" {L}/></g>',
"folder": f'<g><path d="M-150 -90 L-60 -90 L-35 -60 L150 -60 L150 110 L-150 110Z" fill="#d9a35b" {L}/><rect x="-150" y="-35" width="300" height="145" fill="#e8b96f" {L}/><rect x="-80" y="0" width="160" height="50" rx="6" fill="#f4ead5" {L}/><text y="36" font-family="Poppins" font-weight="bold" font-size="30" text-anchor="middle" fill="#e94b3c">AKTE</text></g>',
"globe": f'<g><circle r="120" fill="#4aa3d8" {L}/><path d="M-70 -70 Q-30 -90 0 -60 Q20 -20 -20 0 Q-60 20 -90 -10Z M20 30 Q60 10 90 40 Q80 90 40 95 Q10 70 20 30Z" fill="#7cc26b" {L}/></g>',
"house": f'<g><path d="M-120 -10 L0 -120 L120 -10" fill="#e94b3c" {L}/><rect x="-95" y="-20" width="190" height="140" fill="#f4ead5" {L}/><rect x="-25" y="40" width="50" height="80" fill="#8b4a2b" {L}/></g>',
"lighthouse": f'<g><path d="M-55 160 L-35 -80 L35 -80 L55 160Z" fill="#f4ead5" {L}/><path d="M-48 70 L48 70 L44 30 L-44 30Z M-40 -10 L40 -10 L37 -45 L-37 -45Z" fill="#e94b3c"/><rect x="-45" y="-140" width="90" height="60" fill="#ffd23f" {L}/><path d="M-55 -140 L0 -185 L55 -140Z" fill="#e94b3c" {L}/></g>',
"island": f'<g><ellipse cx="0" cy="40" rx="190" ry="45" fill="#f0d08a" {L}/><path d="M10 30 Q20 -60 0 -130" fill="none" stroke="#8b4a2b" stroke-width="16" stroke-linecap="round"/><path d="M0 -130 Q-70 -150 -110 -100 M0 -130 Q60 -160 110 -110 M0 -130 Q-30 -190 -70 -190 M0 -130 Q40 -190 80 -180" fill="none" stroke="#4f9e45" stroke-width="18" stroke-linecap="round"/></g>',
"cloud": f'<g><path d="M-120 40 A50 50 0 0 1 -90 -40 A70 70 0 0 1 40 -60 A60 60 0 0 1 130 0 A45 45 0 0 1 110 40Z" fill="#f4ead5" {L}/></g>',
"storm": f'<g><path d="M-120 20 A50 50 0 0 1 -90 -60 A70 70 0 0 1 40 -80 A60 60 0 0 1 130 -20 A45 45 0 0 1 110 20Z" fill="#6b6f80" {L}/><path d="M10 20 L-25 90 L10 90 L-15 160 L50 70 L15 70 L40 20Z" fill="#ffd23f" {L}/></g>',
"plane": f'<g><path d="M-160 0 Q-150 -22 -100 -22 L130 -22 Q170 -10 170 0 Q170 10 130 22 L-100 22 Q-150 22 -160 0Z" fill="#f4ead5" {L}/><path d="M-10 -20 L-70 -120 L-30 -120 L50 -20Z M-10 20 L-70 120 L-30 120 L50 20Z M-120 -20 L-150 -75 L-125 -75 L-90 -20Z" fill="#4aa3d8" {L}/></g>',
"arrow": f'<g><path d="M-30 120 L-30 -20 L-80 -20 L0 -120 L80 -20 L30 -20 L30 120Z" fill="#ffd23f" {L}/></g>',
"check": f'<g><circle r="90" fill="#59b85c" {L}/><path d="M-45 0 L-12 35 L50 -35" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/></g>',
"cross": f'<g><circle r="90" fill="#e94b3c" {L}/><path d="M-38 -38 L38 38 M38 -38 L-38 38" stroke="#fff" stroke-width="22" stroke-linecap="round"/></g>',
"gauge": f'<g><circle r="120" fill="#f4ead5" {L}/><path d="M-85 60 A105 105 0 1 1 85 60" fill="none" stroke="#4aa3d8" stroke-width="22"/><path d="M-85 60 A105 105 0 0 1 -100 -30" fill="none" stroke="#ffd23f" stroke-width="22"/><line x1="0" y1="0" x2="80" y2="0" stroke="#2a0f22" stroke-width="12" stroke-linecap="round"/><circle r="14" fill="#2a0f22"/></g>',
"stars": '<g fill="#fff">' + ''.join(f'<circle cx="{(i * 137) % 1000}" cy="{(i * 71) % 420}" r="{3 + i % 3}" opacity="0.8"/>' for i in range(30)) + '</g>',
}
if __name__ == "__main__":
    import os, cairosvg
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(P, open(f"{here}/props.json", "w"), ensure_ascii=False, indent=0)
    cells = []
    for k, v in P.items():
        if k in ("sea", "stars"):
            continue
        x = (len(cells) % 6) * 170 + 85; y = (len(cells) // 6) * 190 + 100
        cells.append(f'<g transform="translate({x} {y}) scale(0.5)">{v}</g><text x="{x}" y="{y + 90}" font-family="Poppins" font-size="20" fill="#fff" text-anchor="middle">{k}</text>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="{(len(cells) // 6 + 1) * 190 + 20}"><rect width="100%" height="100%" fill="#3a1230"/>{"".join(cells)}</svg>'
    cairosvg.svg2png(bytestring=svg.encode(), write_to=f"{here}/props.png")
    print(len(P), "Figuren")
