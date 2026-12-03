from markupsafe import Markup, escape
from drawings import BRAND_COLORS, LAPTOP_COLORS, HP_COLORS

VB = "0 0 200 250"

STYLE = (
    "<style>"
    "@keyframes hvF{50%{transform:translateY(-6px)}}"
    "@keyframes hvS{50%{transform:scale(.9);opacity:.45}}"
    "@keyframes hvG{50%{opacity:.45}}"
    "@keyframes hvT{to{transform:rotate(360deg)}}"
    ".hv-f{animation:hvF 5s ease-in-out infinite}"
    ".hv-s{transform-box:fill-box;transform-origin:center;animation:hvS 5s ease-in-out infinite}"
    ".hv-g{animation:hvG 2.6s ease-in-out infinite}"
    ".hv-t{transform-box:view-box;transform-origin:100px 120px;animation:hvT 60s steps(60) infinite}"
    "</style>"
)


def _wrap(i, defs, inner, shadow_y=238, shadow_rx=56):
    return Markup(
        f'<svg viewBox="{VB}" xmlns="http://www.w3.org/2000/svg" role="img">{STYLE}<defs>'
        f'<radialGradient id="{i}sh"><stop offset="0" stop-color="#000" stop-opacity=".42"/>'
        f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="{i}gl" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#fff" stop-opacity=".4"/>'
        f'<stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="{i}ln" cx=".35" cy=".3"><stop offset="0" stop-color="#5a3f8f"/>'
        f'<stop offset=".35" stop-color="#162044"/><stop offset="1" stop-color="#05070f"/></radialGradient>'
        f'<linearGradient id="{i}mt" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#e5e9f2"/><stop offset=".5" stop-color="#8d95a8"/>'
        f'<stop offset="1" stop-color="#d7dbe6"/></linearGradient>'
        f'<linearGradient id="{i}rg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#f4f6fb"/><stop offset=".5" stop-color="#8a93a8"/>'
        f'<stop offset="1" stop-color="#dfe3ee"/></linearGradient>'
        f'<linearGradient id="{i}sd" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#d4d9e5"/><stop offset=".55" stop-color="#8189a0"/>'
        f'<stop offset="1" stop-color="#5f677d"/></linearGradient>'
        f'{defs}</defs>'
        f'<ellipse class="hv-s" cx="100" cy="{shadow_y}" rx="{shadow_rx}" ry="8" fill="url(#{i}sh)"/>'
        f'<g class="hv-f">{inner}</g></svg>'
    )


def _lens(i, cx, cy, r=7):
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r + 2.2:.1f}" fill="url(#{i}rg)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r + .8:.1f}" fill="#06080f"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r * .78:.1f}" fill="url(#{i}ln)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r * .42:.1f}" fill="#070a14" stroke="#2a3558" stroke-width=".6"/>'
        f'<path d="M{cx - r * .55:.1f} {cy - r * .1:.1f} A{r * .6:.1f} {r * .6:.1f} 0 0 1 {cx - r * .05:.1f} {cy - r * .58:.1f}" '
        f'stroke="#a5b4ff" stroke-opacity=".7" stroke-width="1" fill="none" stroke-linecap="round"/>'
        f'<circle cx="{cx - r * .38:.1f}" cy="{cy - r * .38:.1f}" r="{r * .14:.1f}" fill="#fff" opacity=".85"/>'
    )


# ============================ موبايل ============================
X, Y, W, H, R = 52, 10, 78, 208, 15   # وجه الجهاز الخلفي
DX, DY = 9, 8                          # سماكة الجهاز (إسقاط مائل)


def _side_btn(y0, ln):
    """زر على الحافة اليمنى (شكل متوازي أضلاع)"""
    x0 = X + W + 1.2
    return (f'<polygon points="{x0},{Y + y0} {x0 + 6.8},{Y + y0 + 6} {x0 + 6.8},{Y + y0 + 6 + ln} {x0},{Y + y0 + ln}" '
            f'fill="#c9cfdc" stroke="#6b7488" stroke-width=".6"/>')


def _apple_logo(i, cx, cy):
    return (
        f'<mask id="{i}ap"><rect x="-20" y="-20" width="40" height="40" fill="#fff"/>'
        f'<circle cx="11" cy="-2" r="4" fill="#000"/></mask>'
        f'<g transform="translate({cx},{cy}) scale(.95)" fill="#fff" opacity=".92">'
        f'<g mask="url(#{i}ap)"><circle cx="-4.2" cy="2" r="8.6"/><circle cx="4.2" cy="2" r="8.6"/>'
        f'<ellipse cx="0" cy="8" rx="9" ry="7"/></g>'
        f'<path d="M.5 -6 C.5 -12 4 -14.5 8 -14 C8 -9.5 5 -6.5 .5 -6Z"/></g>'
    )


def _camera(i, p):
    b = p.brand
    n = p.name.lower()
    cx = X + W / 2
    if b == "Apple":
        return (
            '<rect x="60" y="18" width="46" height="46" rx="13" fill="#ffffff2e" stroke="#ffffff66" stroke-width="1"/>'
            + _lens(i, 73, 31, 7.2) + _lens(i, 73, 51, 7.2) + _lens(i, 92, 41, 7.2)
            + '<circle cx="95" cy="25" r="3.2" fill="#fff6cf" stroke="#c9b97a" stroke-width=".8"/>'
            + '<circle cx="95" cy="57" r="3" fill="#0b0f1d" stroke="#6b7488" stroke-width=".8"/>'
            + '<circle cx="100" cy="41" r="1.1" fill="#0b0f1d"/>'
            + _apple_logo(i, cx, Y + H * .5)
        )
    if b == "Samsung":
        lenses = [(74, 32), (74, 53), (74, 74)] + ([(74, 95)] if "ultra" in n else [])
        out = "".join(_lens(i, x, y, 7.2) for x, y in lenses)
        out += (f'<circle cx="92" cy="40" r="2.6" fill="#fff6cf" stroke="#c9b97a" stroke-width=".7"/>'
                f'<circle cx="92" cy="58" r="1.8" fill="#0b0f1d"/>'
                f'<text x="{cx}" y="{Y + H - 26}" text-anchor="middle" font-size="7.5" font-weight="700" '
                f'letter-spacing="2.2" fill="#fff" opacity=".6" font-family="sans-serif">SAMSUNG</text>')
        return out
    if b == "Google":
        three = "pro" in n
        lens = (_lens(i, 70, 50, 6.6) + _lens(i, 90, 50, 6.6) + _lens(i, 110, 50, 6.6)) if three else \
               (_lens(i, 74, 50, 7.4) + _lens(i, 98, 50, 7.4))
        return (
            f'<rect x="{X}" y="34" width="{W}" height="32" rx="8" fill="#0a0e18"/>'
            f'<rect x="{X}" y="34" width="{W}" height="32" rx="8" fill="url(#{i}gl)" opacity=".45"/>'
            + lens
            + f'<rect x="{X + W - 17}" y="46" width="11" height="7" rx="3.5" fill="#cfd5e3"/>'
            + f'<text x="{cx}" y="{Y + H * .52}" text-anchor="middle" font-size="16" font-weight="700" '
              f'fill="#fff" opacity=".6" font-family="sans-serif">G</text>'
        )
    if b == "Xiaomi":
        return (
            '<rect x="60" y="18" width="50" height="50" rx="14" fill="#0b0f1d" stroke="#ffffff55" stroke-width="1"/>'
            + _lens(i, 78, 43, 11) + _lens(i, 99, 31, 5.4) + _lens(i, 99, 53, 5.4)
            + '<circle cx="105" cy="43" r="2.2" fill="#fff6cf"/>'
            + f'<text x="{cx}" y="{Y + H - 26}" text-anchor="middle" font-size="7" letter-spacing="2" '
              f'fill="#fff" opacity=".55" font-family="sans-serif">LEICA</text>'
        )
    # باقي الشركات: وحدة كاميرا دائرية
    return (
        f'<circle cx="82" cy="42" r="23" fill="#0b0f1d"/>'
        f'<circle cx="82" cy="42" r="23" fill="none" stroke="url(#{i}rg)" stroke-width="2.6"/>'
        + _lens(i, 82, 31, 6.4) + _lens(i, 72, 50, 6.4) + _lens(i, 92, 50, 6.4)
        + '<circle cx="112" cy="26" r="2.8" fill="#fff6cf"/>'
        + f'<text x="{cx}" y="{Y + H - 26}" text-anchor="middle" font-size="7.5" font-weight="700" '
          f'letter-spacing="2" fill="#fff" opacity=".55" font-family="sans-serif">{escape(p.brand.upper())}</text>'
    )


def _phone(p, i):
    c1, c2 = BRAND_COLORS.get(p.brand, ("#5a6090", "#1a1d33"))
    n = p.name.lower()
    defs = (f'<linearGradient id="{i}bd" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')

    body = "".join(
        f'<rect x="{X + DX * k / 9:.2f}" y="{Y + DY * k / 9:.2f}" width="{W}" height="{H}" rx="{R}" '
        f'fill="url(#{i}sd)"' + (' stroke="#4d556a" stroke-width=".7"' if k == 9 else '') + '/>'
        for k in range(9, 0, -1))

    # الأزرار على الحافة اليمنى
    if p.brand == "Apple":
        btns = _side_btn(74, 32) + _side_btn(150, 18)          # زر القفل + زر الكاميرا
    elif p.brand == "Google":
        btns = _side_btn(58, 22) + _side_btn(90, 36)           # قفل ثم الصوت
    else:
        btns = _side_btn(56, 36) + _side_btn(106, 22)          # الصوت ثم القفل

    # الحافة السفلية: منفذ الشحن + السماعة + المايك + درج الشريحة
    bx = X + W / 2 + DX / 2
    by = Y + H + DY * .5
    holes = "".join(f'<circle cx="{bx + 12 + k * 3.3:.1f}" cy="{by:.1f}" r=".95" fill="#10131c"/>' for k in range(5))
    mics = "".join(f'<circle cx="{bx - 13 - k * 3.3:.1f}" cy="{by:.1f}" r=".95" fill="#10131c"/>' for k in range(2))
    bottom = (
        f'<rect x="{bx - 6.5:.1f}" y="{by - 1.5:.1f}" width="13" height="3.1" rx="1.55" fill="#0b0e17"/>'
        f'<rect x="{bx - 4.2:.1f}" y="{by - .35:.1f}" width="8.4" height="0.8" rx=".4" fill="#5b6784"/>'
        + holes + mics
        + f'<rect x="{bx - 33:.1f}" y="{by - .8:.1f}" width="7" height="1.6" rx=".8" fill="#6b7488"/>'
    )
    if "ultra" in n and p.brand == "Samsung":                   # قلم S Pen
        bottom += f'<circle cx="{bx - 20:.1f}" cy="{by:.1f}" r="2" fill="#20263a" stroke="#6b7488" stroke-width=".5"/>'

    face = (
        f'<rect x="{X}" y="{Y}" width="{W}" height="{H}" rx="{R}" fill="url(#{i}bd)"/>'
        f'<rect x="{X}" y="{Y}" width="{W}" height="{H}" rx="{R}" fill="url(#{i}gl)"/>'
        f'<rect x="{X + .6}" y="{Y + .6}" width="{W - 1.2}" height="{H - 1.2}" rx="{R - .6}" fill="none" '
        f'stroke="#fff" stroke-opacity=".28" stroke-width="1"/>'
    )
    inner = f'<g transform="translate(3,0)">{body}{btns}{bottom}{face}{_camera(i, p)}</g>'
    return _wrap(i, defs, inner, 238, 56)


# ============================ ساعة ============================
def _watch(p, i):
    c1, c2 = BRAND_COLORS.get(p.brand, ("#5a6090", "#1a1d33"))
    defs = (f'<linearGradient id="{i}bn" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
    ticks = "".join(
        f'<line x1="100" y1="{120 - 33}" x2="100" y2="{120 - (29 if k % 3 == 0 else 31)}" stroke="#fff" '
        f'stroke-width="{2 if k % 3 == 0 else 1}" stroke-linecap="round" opacity=".85" transform="rotate({k * 30} 100 120)"/>'
        for k in range(12))
    holes = "".join(f'<circle cx="100" cy="{190 + k * 9}" r="1.8" fill="#000" opacity=".28"/>' for k in range(5))
    knurl = "".join(f'<line x1="144" y1="{101 + k * 3.4:.1f}" x2="152" y2="{101 + k * 3.4:.1f}" stroke="#5f677d" stroke-width=".8"/>' for k in range(6))
    inner = (
        f'<rect x="76" y="4" width="48" height="72" rx="13" fill="url(#{i}bn)"/>'
        f'<rect x="76" y="164" width="48" height="76" rx="13" fill="url(#{i}bn)"/>'
        f'<rect x="73" y="30" width="54" height="8" rx="4" fill="url(#{i}bn)" stroke="#000" stroke-opacity=".25" stroke-width=".8"/>'
        + holes +
        f'<rect x="82" y="60" width="36" height="12" rx="3" fill="#000" opacity=".25"/>'
        f'<rect x="82" y="168" width="36" height="12" rx="3" fill="#000" opacity=".25"/>'
        f'<rect x="56" y="66" width="88" height="108" rx="27" fill="url(#{i}mt)"/>'
        f'<rect x="144" y="98" width="8" height="22" rx="3" fill="url(#{i}mt)" stroke="#6b7488" stroke-width=".6"/>'
        + knurl +
        f'<rect x="144" y="128" width="5" height="15" rx="2.5" fill="#9aa3b8" stroke="#6b7488" stroke-width=".5"/>'
        '<circle cx="57.6" cy="96" r=".9" fill="#2a2f3d"/><circle cx="57.6" cy="101" r=".9" fill="#2a2f3d"/>'
        '<circle cx="57.6" cy="106" r=".9" fill="#2a2f3d"/><circle cx="57.6" cy="138" r="1.1" fill="#2a2f3d"/>'
        '<rect x="60" y="70" width="80" height="100" rx="24" fill="#0a0d15"/>'
        '<rect x="63" y="73" width="74" height="94" rx="21" fill="#02030a"/>'
        f'<rect x="63" y="73" width="74" height="94" rx="21" fill="url(#{i}gl)" opacity=".5"/>'
        + ticks +
        '<rect x="112" y="116" width="14" height="9" rx="2.5" fill="#fff" opacity=".92"/>'
        '<text x="119" y="123" text-anchor="middle" font-size="7" font-weight="800" fill="#10131c" font-family="sans-serif">8</text>'
        '<text x="100" y="102" text-anchor="middle" font-size="6" font-weight="700" fill="#38bdf8" font-family="sans-serif">72 BPM</text>'
        '<line x1="100" y1="120" x2="100" y2="102" stroke="#fff" stroke-width="3" stroke-linecap="round" transform="rotate(304.5 100 120)"/>'
        '<line x1="100" y1="120" x2="100" y2="92" stroke="#fff" stroke-width="2.2" stroke-linecap="round" transform="rotate(54 100 120)"/>'
        '<g class="hv-t"><line x1="100" y1="128" x2="100" y2="90" stroke="#ff453a" stroke-width="1.1" stroke-linecap="round"/></g>'
        '<circle cx="100" cy="120" r="2.8" fill="#ff453a"/><circle cx="100" cy="120" r="1.1" fill="#02030a"/>'
    )
    return _wrap(i, defs, inner, 244, 40)


# ============================ سماعة ============================
def _headphone(p, i):
    c1, c2 = HP_COLORS.get(p.brand, ("#5a6090", "#1a1d33"))
    defs = (f'<linearGradient id="{i}hb" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset=".5" stop-color="{c2}"/>'
            f'<stop offset="1" stop-color="{c1}"/></linearGradient>'
            f'<radialGradient id="{i}cp" cx=".35" cy=".3"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></radialGradient>'
            f'<linearGradient id="{i}cu" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#3a3f52"/><stop offset="1" stop-color="#0d0f17"/></linearGradient>')

    def cup(cx, side):
        # side=+1 للكأس اليسرى (الوسادة باتجاه الداخل = يمين) ، -1 لليمنى
        inn = cx + side * 9
        ring = "".join(f'<circle cx="{cx - side * 8}" cy="{150 + k * 4.2:.1f}" r=".8" fill="#fff" opacity=".35"/>' for k in range(3))
        return (
            f'<ellipse cx="{inn}" cy="168" rx="26" ry="41" fill="url(#{i}cu)"/>'
            f'<ellipse cx="{inn + side * 3}" cy="168" rx="15" ry="31" fill="#07080d" opacity=".9"/>'
            f'<ellipse cx="{cx}" cy="168" rx="25" ry="40" fill="url(#{i}cp)"/>'
            f'<ellipse cx="{cx}" cy="168" rx="25" ry="40" fill="url(#{i}gl)"/>'
            f'<ellipse cx="{cx - side * 3}" cy="168" rx="15" ry="27" fill="none" stroke="#fff" stroke-opacity=".2" stroke-width="1.4"/>'
            + ring +
            f'<text x="{cx - side * 3}" y="172" text-anchor="middle" font-size="11" font-weight="800" fill="#fff" '
            f'opacity=".55" font-family="sans-serif">{"L" if side == 1 else "R"}</text>'
        )

    inner = (
        '<path d="M44 150 C44 40 156 40 156 150" fill="none" stroke="#10131c" stroke-width="12" stroke-linecap="round" opacity=".92"/>'
        f'<path d="M44 150 C44 40 156 40 156 150" fill="none" stroke="url(#{i}hb)" stroke-width="7" stroke-linecap="round"/>'
        '<path d="M72 78 C90 62 110 62 128 78" fill="none" stroke="#07080d" stroke-width="10" stroke-linecap="round"/>'
        '<path d="M72 78 C90 62 110 62 128 78" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="1.4" stroke-dasharray="3 3" transform="translate(0,-4)"/>'
        f'<rect x="38" y="118" width="12" height="32" rx="5" fill="url(#{i}mt)"/>'
        f'<rect x="150" y="118" width="12" height="32" rx="5" fill="url(#{i}mt)"/>'
        '<path d="M39 126H49M39 132H49M39 138H49M151 126H161M151 132H161M151 138H161" stroke="#4d556a" stroke-width=".9"/>'
        f'<rect x="40" y="146" width="12" height="14" rx="3" fill="url(#{i}mt)"/><rect x="148" y="146" width="12" height="14" rx="3" fill="url(#{i}mt)"/>'
        + cup(46, 1) + cup(154, -1)
        # منافذ: منفذ جاك 3.5 أسفل اليسار، USB-C وزر تشغيل أسفل اليمين
        + '<circle cx="46" cy="208" r="2.4" fill="#0b0e17" stroke="#6b7488" stroke-width=".6"/>'
        + '<rect x="146" y="206.4" width="11" height="3.2" rx="1.6" fill="#0b0e17" stroke="#6b7488" stroke-width=".5"/>'
        + '<rect x="132" y="204" width="9" height="5" rx="2.5" fill="#aab2c4" stroke="#6b7488" stroke-width=".5"/>'
    )
    return _wrap(i, defs, inner, 226, 64)


# ============================ لابتوب ============================
def _lerp(a, b, t):
    return a + (b - a) * t


def _laptop(p, i):
    c1, c2 = LAPTOP_COLORS.get(p.brand, ("#5a6090", "#1a1d33"))
    apple = p.brand == "Apple"
    defs = (f'<linearGradient id="{i}sc" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>'
            f'<linearGradient id="{i}dk" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#c9ceda"/><stop offset="1" stop-color="#9ea5b7"/></linearGradient>')

    top_y, bot_y = 139, 178

    def xl(y):
        return _lerp(34, 16, (y - top_y) / (bot_y - top_y))

    def xr(y):
        return _lerp(166, 184, (y - top_y) / (bot_y - top_y))

    # مفاتيح لوحة المفاتيح بمنظور
    keys = []
    for r in range(5):
        y0, y1 = 142.5 + r * 4.6, 142.5 + r * 4.6 + 3.5
        n = 13 if r < 4 else 9
        for k in range(n):
            f0, f1 = (.05 + .9 * k / n), (.05 + .9 * (k + .86) / n)
            if r == 4:
                f0, f1 = .2 + .6 * k / n, .2 + .6 * (k + .86) / n
            pts = [(_lerp(xl(y0), xr(y0), f0), y0), (_lerp(xl(y0), xr(y0), f1), y0),
                   (_lerp(xl(y1), xr(y1), f1), y1), (_lerp(xl(y1), xr(y1), f0), y1)]
            keys.append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
    keys = f'<path d="{"".join(keys)}" fill="#2a2f3d"/>'

    if apple:
        screen_ui = (
            '<rect x="36.5" y="54.5" width="127" height="4.6" fill="#000" opacity=".35"/>'
            '<circle cx="42" cy="56.8" r="1.2" fill="#fff" opacity=".8"/>'
            '<path d="M88 54.5H112V57A3 3 0 0 1 109 60H91A3 3 0 0 1 88 57Z" fill="#05070f"/>'
            '<rect x="76" y="120" width="48" height="8.5" rx="4" fill="#fff" opacity=".28"/>'
            + "".join(f'<rect x="{80 + k * 7}" y="121.8" width="5" height="5" rx="1.4" fill="{col}"/>'
                      for k, col in enumerate(["#60a5fa", "#34d399", "#fbbf24", "#f472b6", "#a78bfa", "#f87171"]))
        )
    else:
        screen_ui = (
            '<circle cx="100" cy="52.6" r="1" fill="#2a3558"/>'
            '<rect x="36.5" y="125.5" width="127" height="6" fill="#05070f" opacity=".6"/>'
            '<rect x="97" y="126.8" width="2.4" height="2.4" fill="#60a5fa"/><rect x="99.8" y="126.8" width="2.4" height="2.4" fill="#60a5fa"/>'
            '<rect x="97" y="129.6" width="2.4" height="1.8" fill="#60a5fa"/><rect x="99.8" y="129.6" width="2.4" height="1.8" fill="#60a5fa"/>'
            '<rect x="106" y="127" width="4" height="4" rx="1" fill="#fbbf24"/><rect x="112" y="127" width="4" height="4" rx="1" fill="#34d399"/>'
        )

    inner = (
        '<g transform="translate(0,28)">'
        # الشاشة
        '<rect x="32" y="50" width="136" height="88" rx="7" fill="#0c0f18" stroke="#aeb4c4" stroke-width="1.2"/>'
        f'<rect x="36.5" y="54.5" width="127" height="78" rx="3" fill="url(#{i}sc)"/>'
        '<path d="M36.5 112 Q75 88 118 108 T163.5 98 V129 Q163.5 132.5 160 132.5 H40 Q36.5 132.5 36.5 129Z" fill="#fff" opacity=".12"/>'
        + screen_ui +
        f'<rect x="36.5" y="54.5" width="127" height="78" rx="3" fill="url(#{i}gl)" opacity=".7"/>'
        # المفصلة وسطح الجهاز
        '<rect x="34" y="136" width="132" height="3.4" rx="1.7" fill="#6b7488"/>'
        f'<polygon points="{xl(top_y)},{top_y} {xr(top_y)},{top_y} {xr(bot_y)},{bot_y} {xl(bot_y)},{bot_y}" fill="url(#{i}dk)"/>'
        + keys +
        f'<polygon points="80,167 120,167 123,175.5 77,175.5" fill="none" stroke="#7b8296" stroke-width=".9"/>'
        # سماكة القاعدة + المنافذ
        f'<polygon points="{xl(bot_y)},{bot_y} {xr(bot_y)},{bot_y} {xr(bot_y) + 1},{bot_y + 5.5} {xl(bot_y) - 1},{bot_y + 5.5}" fill="#8a91a4"/>'
        f'<rect x="90" y="{bot_y}" width="20" height="1.8" rx=".9" fill="#6b7488"/>'
        f'<polygon points="{xr(bot_y)},{bot_y} {xr(bot_y) + 5},{bot_y - 2.4} {xr(bot_y) + 6},{bot_y + 3} {xr(bot_y) + 1},{bot_y + 5.5}" fill="#6f778c"/>'
        f'<rect x="{xr(bot_y) + 1.6:.1f}" y="{bot_y - .8:.1f}" width="2.4" height="1.2" rx=".6" fill="#10131c"/>'
        f'<rect x="{xr(bot_y) + 1.9:.1f}" y="{bot_y + 1.4:.1f}" width="2.4" height="1.2" rx=".6" fill="#10131c"/>'
        '</g>'
    )
    return _wrap(i, defs, inner, 218, 70)


_BUILDERS = {"phone": _phone, "watch": _watch, "headphone": _headphone, "laptop": _laptop}


def hero_image(p):
    build = _BUILDERS.get(p.category)
    return build(p, f"hv{p.id}") if build else None