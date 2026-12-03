from markupsafe import Markup, escape

DARK = "#0b0e1d"
PAL = {
    "camera": ("#4d546d", "#10121c"),
    "monitor": ("#9aa3b8", "#434a60"),
    "keyboard": ("#3a3f52", "#10121b"),
    "mouse": ("#4a4f8a", "#14172e"),
    "tablet": ("#d9dce6", "#8f94a8"),
    "cable": ("#4cbf9c", "#0d2f27"),
    "stand": ("#5a6080", "#14172e"),
}


def _svg(p, body, extra=""):
    c1, c2 = PAL[p.category]
    i = p.id
    defs = (f'<linearGradient id="a{i}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>'
            f'<linearGradient id="s{i}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#3b5bff"/><stop offset=".6" stop-color="#8a5cff"/>'
            f'<stop offset="1" stop-color="#ff7a59"/></linearGradient>'
            f'<radialGradient id="l{i}" cx=".35" cy=".3" r=".8">'
            f'<stop offset="0" stop-color="#6b86ff"/><stop offset=".5" stop-color="#1b2250"/>'
            f'<stop offset="1" stop-color="#05070f"/></radialGradient>{extra}')
    return Markup(f'<svg class="dev-svg" viewBox="0 0 200 200" role="img" '
                  f'aria-label="{escape(p.name)}"><defs>{defs}</defs>{body}</svg>')


def camera_svg(p):
    i = p.id
    body = (f'<path d="M72 62 L82 40 H122 L132 62 Z" fill="url(#a{i})"/>'
            f'<rect x="16" y="58" width="168" height="104" rx="14" fill="url(#a{i})"/>'
            f'<rect x="16" y="58" width="42" height="104" rx="14" fill="{DARK}" opacity=".45"/>'
            f'<circle cx="112" cy="110" r="46" fill="{DARK}" stroke="#aab0c8" stroke-width="4"/>'
            f'<circle cx="112" cy="110" r="36" fill="url(#l{i})"/>'
            f'<circle cx="112" cy="110" r="14" fill="#05070f" opacity=".7"/>'
            f'<circle cx="98" cy="96" r="6" fill="#fff" opacity=".45"/>'
            f'<rect x="140" y="44" width="30" height="12" rx="4" fill="#aab0c8"/>'
            f'<circle cx="38" cy="48" r="7" fill="#d9dbe3"/>'
            f'<text x="20" y="150" font-size="8" fill="#fff" fill-opacity=".75" '
            f'font-family="sans-serif">{escape(p.brand.upper())}</text>')
    return _svg(p, body)


def monitor_svg(p):
    i = p.id
    body = (f'<rect x="14" y="22" width="172" height="110" rx="10" fill="url(#a{i})"/>'
            f'<rect x="20" y="28" width="160" height="98" rx="5" fill="url(#s{i})"/>'
            f'<rect x="30" y="40" width="60" height="38" rx="4" fill="#fff" opacity=".25"/>'
            f'<rect x="98" y="40" width="72" height="20" rx="4" fill="#fff" opacity=".18"/>'
            f'<rect x="98" y="66" width="72" height="48" rx="4" fill="#fff" opacity=".12"/>'
            f'<path d="M88 132 H112 L118 168 H82 Z" fill="url(#a{i})"/>'
            f'<rect x="58" y="168" width="84" height="9" rx="4" fill="url(#a{i})"/>')
    return _svg(p, body)


def keyboard_svg(p):
    i = p.id
    keys = ""
    for r in range(3):
        for k in range(12):
            keys += (f'<rect x="{14 + k * 14.5:.1f}" y="{66 + r * 17}" width="12" height="13" '
                     f'rx="3" fill="#f1f2f8" opacity=".92"/>')
    keys += ('<rect x="14" y="117" width="30" height="13" rx="3" fill="#f1f2f8" opacity=".92"/>'
             '<rect x="48" y="117" width="104" height="13" rx="3" fill="#f1f2f8" opacity=".92"/>'
             '<rect x="156" y="117" width="30" height="13" rx="3" fill="#f1f2f8" opacity=".92"/>')
    body = (f'<rect x="6" y="52" width="188" height="88" rx="12" fill="url(#a{i})"/>{keys}'
            f'<rect x="20" y="146" width="160" height="4" rx="2" fill="url(#s{i})"/>')
    return _svg(p, body)


def mouse_svg(p):
    i = p.id
    body = (f'<path d="M100 20 C140 20 160 60 158 110 C156 160 130 182 100 182 '
            f'C70 182 44 160 42 110 C40 60 60 20 100 20 Z" fill="url(#a{i})"/>'
            f'<path d="M100 20 V92" stroke="{DARK}" stroke-opacity=".5" stroke-width="3"/>'
            f'<path d="M42 96 C70 104 130 104 158 96" fill="none" stroke="{DARK}" '
            f'stroke-opacity=".45" stroke-width="3"/>'
            f'<rect x="94" y="46" width="12" height="26" rx="6" fill="{DARK}"/>'
            f'<ellipse cx="78" cy="60" rx="14" ry="30" fill="#fff" opacity=".18"/>'
            f'<rect x="38" y="112" width="8" height="22" rx="4" fill="{DARK}" opacity=".6"/>')
    return _svg(p, body)


def tablet_svg(p):
    i = p.id
    body = (f'<rect x="38" y="12" width="124" height="176" rx="16" fill="url(#a{i})"/>'
            f'<rect x="46" y="22" width="108" height="156" rx="8" fill="url(#s{i})"/>'
            f'<rect x="60" y="40" width="80" height="50" rx="6" fill="#fff" opacity=".22"/>'
            f'<rect x="60" y="100" width="36" height="36" rx="8" fill="#fff" opacity=".18"/>'
            f'<rect x="104" y="100" width="36" height="36" rx="8" fill="#fff" opacity=".12"/>'
            f'<circle cx="100" cy="17" r="2.2" fill="{DARK}"/>')
    return _svg(p, body)


def cable_svg(p):
    i = p.id
    body = (f'<path d="M30 150 C30 70 80 70 80 110 C80 150 120 150 120 90 C120 40 170 50 170 60" '
            f'fill="none" stroke="url(#a{i})" stroke-width="9" stroke-linecap="round"/>'
            f'<rect x="14" y="146" width="34" height="24" rx="5" fill="#d7dae6"/>'
            f'<rect x="20" y="152" width="22" height="12" rx="3" fill="{DARK}"/>'
            f'<rect x="156" y="24" width="30" height="40" rx="5" transform="rotate(12 171 44)" fill="#d7dae6"/>'
            f'<rect x="162" y="30" width="18" height="14" rx="3" transform="rotate(12 171 44)" fill="{DARK}"/>')
    return _svg(p, body)


def stand_svg(p):
    i = p.id
    if "Ring" in p.name:
        body = (f'<circle cx="100" cy="64" r="44" fill="none" stroke="#f5f2ff" stroke-width="12"/>'
                f'<circle cx="100" cy="64" r="44" fill="none" stroke="url(#a{i})" stroke-width="3"/>'
                f'<rect x="96" y="108" width="8" height="52" fill="url(#a{i})"/>'
                f'<path d="M100 158 L56 190 M100 158 L100 192 M100 158 L144 190" fill="none" '
                f'stroke="url(#a{i})" stroke-width="7" stroke-linecap="round"/>')
    else:
        body = (f'<path d="M100 78 L52 188 M100 78 L100 192 M100 78 L148 188" fill="none" '
                f'stroke="url(#a{i})" stroke-width="9" stroke-linecap="round"/>'
                f'<rect x="84" y="54" width="32" height="26" rx="6" fill="url(#a{i})"/>'
                f'<rect x="70" y="42" width="60" height="12" rx="4" fill="#aab0c8"/>'
                f'<rect x="116" y="62" width="32" height="6" rx="3" fill="#aab0c8"/>')
    return _svg(p, body)


DRAWERS = {"camera": camera_svg, "monitor": monitor_svg, "keyboard": keyboard_svg,
           "mouse": mouse_svg, "tablet": tablet_svg, "cable": cable_svg, "stand": stand_svg}


def extra_image(p):
    fn = DRAWERS.get(p.category)
    return fn(p) if fn else None