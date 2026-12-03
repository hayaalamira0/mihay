from markupsafe import Markup, escape

VB = "0 0 200 250"
MAX_W = 240  # أقصى عرض للصورة بالبكسل
DEFAULT = ("#5a6090", "#1a1d33")

# لتخصيص لون ماركة: BRAND_COLORS["Apple"] = ("#xxx", "#yyy")
BRAND_COLORS, LAPTOP_COLORS, HP_COLORS, N_COLORS = {}, {}, {}, {}

STYLE = (
    "<style>"
    "@keyframes hvF{50%{transform:translateY(-5px)}}"
    "@keyframes hvS{50%{transform:scale(.9);opacity:.5}}"
    ".hv-f{animation:hvF 5s ease-in-out infinite}"
    ".hv-s{transform-box:fill-box;transform-origin:center;animation:hvS 5s ease-in-out infinite}"
    "</style>"
)


def _grad(i, key, c1, c2, x2=0, y2=1):
    return (f'<linearGradient id="{i}{key}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')


def _wrap(i, defs, inner, shadow_y, shadow_rx):
    return Markup(
        f'<svg viewBox="{VB}" xmlns="http://www.w3.org/2000/svg" role="img" '
        f'style="width:100%;max-width:{MAX_W}px;height:auto;display:block;margin:0 auto">{STYLE}<defs>'
        f'<radialGradient id="{i}sh"><stop offset="0" stop-color="#000" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="{i}gl" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#fff" stop-opacity=".28"/>'
        f'<stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'{_grad(i, "mt", "#e9ecf3", "#9aa2b5")}'
        f'{defs}</defs>'
        f'<ellipse class="hv-s" cx="100" cy="{shadow_y}" rx="{shadow_rx}" ry="7" fill="url(#{i}sh)"/>'
        f'<g class="hv-f">{inner}</g></svg>'
    )


# ---------------- موبايل ----------------
def _phone(p, i):
    c1, c2 = BRAND_COLORS.get(p.brand, DEFAULT)
    defs = _grad(i, "bd", c1, c2, 1, 1)
    inner = (
        '<rect x="64" y="30" width="72" height="170" rx="16" fill="#12151f" stroke="#aab2c4" stroke-width="1.5"/>'
        f'<rect x="68" y="34" width="64" height="162" rx="12" fill="url(#{i}bd)"/>'
        f'<rect x="68" y="34" width="64" height="162" rx="12" fill="url(#{i}gl)"/>'
        '<rect x="88" y="39" width="24" height="7" rx="3.5" fill="#05070f"/>'
        '<rect x="136.5" y="74" width="2.5" height="26" rx="1.2" fill="#aab2c4"/>'
        '<rect x="136.5" y="108" width="2.5" height="16" rx="1.2" fill="#aab2c4"/>'
        f'<text x="100" y="122" text-anchor="middle" font-size="12" font-weight="700" fill="#fff" '
        f'opacity=".9" font-family="sans-serif">{escape(p.brand)}</text>'
        '<rect x="88" y="186" width="24" height="3" rx="1.5" fill="#fff" opacity=".5"/>'
    )
    return _wrap(i, defs, inner, 214, 46)


# ---------------- ساعة ----------------
def _watch(p, i):
    c1, c2 = BRAND_COLORS.get(p.brand, DEFAULT)
    defs = _grad(i, "bn", c1, c2)
    inner = (
        f'<rect x="78" y="18" width="44" height="52" rx="10" fill="url(#{i}bn)"/>'
        f'<rect x="78" y="170" width="44" height="52" rx="10" fill="url(#{i}bn)"/>'
        f'<rect x="62" y="62" width="76" height="116" rx="24" fill="url(#{i}mt)"/>'
        '<rect x="138" y="106" width="5" height="22" rx="2.5" fill="#9aa3b8"/>'
        '<rect x="68" y="68" width="64" height="104" rx="19" fill="#05070f"/>'
        f'<rect x="68" y="68" width="64" height="104" rx="19" fill="url(#{i}gl)"/>'
        '<text x="100" y="128" text-anchor="middle" font-size="22" font-weight="800" fill="#fff" '
        'font-family="sans-serif">10:09</text>'
        '<circle cx="100" cy="152" r="8" fill="none" stroke="#38bdf8" stroke-width="3" '
        'stroke-linecap="round" stroke-dasharray="32 20" transform="rotate(-90 100 152)"/>'
    )
    return _wrap(i, defs, inner, 232, 36)


# ---------------- سماعة ----------------
def _headphone(p, i):
    c1, c2 = HP_COLORS.get(p.brand, DEFAULT)
    defs = _grad(i, "cp", c1, c2, 1, 1)

    def cup(cx, side):
        return (
            f'<ellipse cx="{cx}" cy="150" rx="22" ry="36" fill="url(#{i}cp)"/>'
            f'<ellipse cx="{cx + side * 7}" cy="150" rx="10" ry="26" fill="#0b0f1d" opacity=".85"/>'
            f'<ellipse cx="{cx}" cy="150" rx="22" ry="36" fill="url(#{i}gl)"/>'
        )

    inner = (
        f'<path d="M46 142 C46 52 154 52 154 142" fill="none" stroke="url(#{i}cp)" '
        'stroke-width="10" stroke-linecap="round"/>'
        '<path d="M46 142 C46 52 154 52 154 142" fill="none" stroke="#fff" stroke-opacity=".25" '
        'stroke-width="2.5" stroke-linecap="round" transform="translate(0,-2)"/>'
        + cup(46, 1) + cup(154, -1)
    )
    return _wrap(i, defs, inner, 200, 60)


# ---------------- لابتوب ----------------
def _laptop(p, i):
    c1, c2 = LAPTOP_COLORS.get(p.brand, DEFAULT)
    defs = _grad(i, "sc", c1, c2, 1, 1) + _grad(i, "bs", "#dfe3ee", "#9aa1b3")
    inner = (
        '<rect x="34" y="62" width="132" height="92" rx="8" fill="#10131c" stroke="#aeb4c4" stroke-width="1.5"/>'
        f'<rect x="39" y="67" width="122" height="82" rx="4" fill="url(#{i}sc)"/>'
        f'<rect x="39" y="67" width="122" height="82" rx="4" fill="url(#{i}gl)"/>'
        '<circle cx="100" cy="64.5" r="1.4" fill="#5a6075"/>'
        f'<text x="100" y="114" text-anchor="middle" font-size="14" font-weight="800" fill="#fff" '
        f'opacity=".92" font-family="sans-serif">{escape(p.brand)}</text>'
        f'<path d="M20 158 H180 L172 172 H28 Z" fill="url(#{i}bs)"/>'
        '<rect x="86" y="158" width="28" height="4" rx="2" fill="#868ea2"/>'
    )
    return _wrap(i, defs, inner, 186, 66)


_BUILDERS = {"phone": _phone, "watch": _watch, "headphone": _headphone, "laptop": _laptop}


def hero_image(p):
    build = _BUILDERS.get(p.category)
    return build(p, f"hv{p.id}") if build else None