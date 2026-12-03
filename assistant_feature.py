import re
from flask import request, jsonify, session, redirect
from flask_login import current_user

AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def norm(s):
    s = (s or "").translate(AR_DIGITS).lower()
    s = re.sub(r"[\u064B-\u065F\u0640]", "", s)
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ة", "ه"), ("ى", "ي")):
        s = s.replace(a, b)
    return s


# الفئة: (الاسم بالعربي, كلمات البحث)
CATS = {
    "phone": ("موبايلات", ["موبايل", "جوال", "هاتف", "تلفون", "phone"]),
    "watch": ("ساعات", ["ساعه", "ساعات", "watch"]),
    "laptop": ("لابتوبات", ["لابتوب", "laptop", "حاسوب"]),
    "headphone": ("سماعات", ["سماع", "headphone", "airpods"]),
    "charger": ("شواحن", ["شاحن", "شواحن", "باور بانك", "charger"]),
    "camera": ("كاميرات", ["كاميرا", "camera"]),
    "monitor": ("شاشات", ["شاشه", "شاشات", "monitor"]),
    "keyboard": ("كيبوردات", ["كيبورد", "keyboard"]),
    "mouse": ("ماوسات", ["ماوس", "mouse"]),
    "tablet": ("تابلتات", ["تابلت", "ايباد", "tablet"]),
    "cable": ("وصلات شحن", ["وصله", "وصلات", "كيبل", "كابل", "cable"]),
    "stand": ("ستاندات", ["ستاند", "stand"]),
}
CAT_KW = {c: (label, [norm(w) for w in kws]) for c, (label, kws) in CATS.items()}

CHIPS_START = ["أنصحني بموبايل تحت 500", "وين العروض؟", "أسعار الاشتراك",
               "قارن iPhone 15 و Galaxy S24"]


def has(msg, words):
    return any(norm(w) in msg for w in words)


def card(p, extra=None):
    meta = extra or f"{p.brand} · ⭐ {p.rating}"
    return {"id": p.id, "name": p.name, "price": int(p.price),
            "meta": meta, "url": f"/product/{p.id}"}


def find_products(msg, products):
    found, rest = [], msg
    for p in sorted(products, key=lambda p: -len(p.name)):
        n = norm(p.name)
        if len(n) >= 4 and n in rest:
            found.append(p)
            rest = rest.replace(n, " ")
    return found


def find_cat(msg):
    for c, (label, kws) in CAT_KW.items():
        if any(k in msg for k in kws):
            return c, label
    return None, None


def answer(msg, products, PLANS, percent):
    found = find_products(msg, products)

    # مقارنة
    if has(msg, ["قارن", "مقارنه", "فرق", "vs"]) and len(found) >= 2:
        a, b = found[0], found[1]
        return {"reply": f"جاهزة المقارنة بين {a.name} و{b.name} 👇",
                "items": [card(a), card(b)],
                "link": {"text": "افتحي المقارنة", "url": f"/compare?a={a.id}&b={b.id}"},
                "chips": ["وين العروض؟"]}

    # معلومات منتج
    if found:
        p = found[0]
        out = {"reply": f"{p.name} من {p.brand} ({p.year}): السعر ${int(p.price)} "
                        f"وتقييمو {p.rating}/5. أداء {p.performance}، كاميرا {p.camera}، بطارية {p.battery}.",
               "items": [card(p)], "chips": ["أنصحني بالأفضل", "وين العروض؟"]}
        if p.category in ("phone", "laptop", "watch", "tablet"):
            out["link"] = {"text": "هل بستاهل أبدّل جهازي؟", "url": "/upgrade"}
        return out

    # اشتراكات
    if has(msg, ["اشتراك", "خطه", "خطط", "بريميوم", "premium"]):
        plans = "، ".join(f"{n} ${price}" for n, price, _ in PLANS.values())
        return {"reply": f"خطط الاشتراك: {plans}.",
                "link": {"text": "اشتركي هلأ", "url": "/plans"}}

    # عروض
    if has(msg, ["عرض", "عروض", "خصم", "تخفيض"]):
        deals = sorted([p for p in products if percent(p)], key=percent, reverse=True)[:4]
        if not deals:
            return {"reply": "ما في عروض هلأ، ارجعي بعد شوي 🙏"}
        return {"reply": "أقوى عروض اليوم 🔥",
                "items": [card(p, f"خصم {percent(p)}% · {p.brand}") for p in deals],
                "link": {"text": "كل العروض", "url": "/offers"}}

    # تبديل جهاز
    if has(msg, ["بدل", "ترقيه", "استبدال", "اغير جهازي"]):
        return {"reply": "اختاري جهازك الحالي والجديد وبقلك إذا بستاهل التبديل 🔄",
                "link": {"text": "افتحي الأداة", "url": "/upgrade"}}

    # الحساب
    if has(msg, ["تسجيل", "حساب", "دخول", "كلمه السر", "باسورد", "نسيت", "password"]):
        return {"reply": "لإنشاء حساب جديد اضغطي «حساب جديد» فوق، ولتسجيل الدخول اضغطي «تسجيل الدخول». "
                         "كلمة السر لازم تكون 6 أحرف على الأقل.",
                "link": {"text": "إنشاء حساب", "url": "/register"}}

    # توصية
    cat, label = find_cat(msg)
    if cat or has(msg, ["انصح", "اقترح", "افضل", "احسن", "مناسب", "ميزانيت"]):
        if not cat:
            return {"reply": "عن أي نوع جهاز بدك؟",
                    "chips": [f"أنصحني بـ{v[0]}" for v in list(CATS.values())[:6]]}
        nums = [int(n) for n in re.findall(r"\d{2,5}", msg)]
        budget = nums[0] if nums else None
        pool = [p for p in products if p.category == cat]
        if budget:
            pool = [p for p in pool if p.price <= budget]
        cheap = has(msg, ["ارخص", "رخيص", "اقتصادي"])
        pool.sort(key=(lambda p: p.price) if cheap else (lambda p: (-p.rating, -p.performance)))
        if not pool:
            return {"reply": f"ما لقيت {label} بهالميزانية، جرّبي ميزانية أعلى 🙏"}
        title = f"أفضل {label}" + (f" تحت ${budget}" if budget else "") + ":"
        if not budget:
            title += " (اكتبي ميزانيتك مثلاً «تحت 500» وبضبطلك الخيارات)"
        return {"reply": title, "items": [card(p) for p in pool[:3]],
                "link": {"text": f"كل {label}", "url": f"/products?category={cat}"}}

    # ترحيب
    if has(msg, ["مرحبا", "اهلا", "هلا", "سلام", "hi", "hello", "صباح", "مساء"]):
        return {"reply": "أهلاً فيكي! أنا مساعد TechZone 🤖 اسأليني عن الأسعار، المقارنات، العروض أو الاشتراك.",
                "chips": CHIPS_START}

    return {"reply": "ما فهمت 🙏 جرّبي تسأليني مثلاً:", "chips": CHIPS_START}


FREE_LIMIT = 3  # عدد الأسئلة المجانية


def register(app, db, Product, PLANS, percent, active_subscription=None):
    @app.route("/api/assistant", methods=["POST"])
    def assistant_api():
        premium = bool(active_subscription and active_subscription(current_user))
        n = session.get("as_n", 0)
        if not premium and n >= FREE_LIMIT:
            return jsonify({
                "reply": f"وصلتي لحد الأسئلة المجانية ({FREE_LIMIT}) 🔒 اشتركي لتفتحي أسئلة غير محدودة.",
                "link": {"text": "اشتركي هلأ", "url": "/plans"},
                "left": 0, "limit": True})
        data = request.get_json(silent=True) or {}
        msg = norm(data.get("message", "")).strip()[:200]
        out = answer(msg, Product.query.all(), PLANS, percent)
        if premium:
            out["left"] = None
        else:
            session["as_n"] = n + 1
            out["left"] = FREE_LIMIT - n - 1
        return jsonify(out)

    @app.route("/assistant-reset")
    def assistant_reset():
        # للعرض: يرجّع عدّاد الأسئلة لـ 3
        session.pop("as_n", None)
        return redirect("/")

    def inject_widget(resp):
        if (resp.status_code == 200 and resp.mimetype == "text/html"
                and not resp.direct_passthrough):
            html = resp.get_data(as_text=True)
            if "</body>" in html and 'id="asBtn"' not in html:
                resp.set_data(html.replace("</body>", WIDGET + "</body>", 1))
        return resp

    app.after_request(inject_widget)


WIDGET = r"""
<button type="button" id="asBtn" aria-label="مساعد">💬</button>
<div id="asBox" dir="rtl">
  <div class="as-head"><b>🤖 مساعد TechZone</b><small id="asLeft"></small><button type="button" id="asClose" aria-label="إغلاق">✕</button></div>
  <div id="asLog"></div>
  <form id="asForm"><input id="asInp" placeholder="اكتبي سؤالك..." autocomplete="off"><button type="submit">➤</button></form>
</div>
<style>
#asBtn{position:fixed;left:20px;bottom:20px;z-index:9998;width:58px;height:58px;border:0;border-radius:50%;font-size:26px;cursor:pointer;
  background:linear-gradient(135deg,#3b82f6,#8b5cf6);box-shadow:0 10px 28px rgba(99,102,241,.5);transition:transform .2s}
#asBtn:hover{transform:scale(1.1)}
#asBox{position:fixed;left:20px;bottom:90px;z-index:9998;width:min(360px,calc(100vw - 40px));height:min(500px,70vh);display:flex;flex-direction:column;
  border-radius:20px;overflow:hidden;background:var(--card,#fff);color:inherit;border:1px solid rgba(128,128,128,.25);
  box-shadow:0 24px 60px rgba(0,0,0,.3);opacity:0;visibility:hidden;transform:translateY(16px) scale(.97);transition:.25s;transform-origin:bottom left}
[data-theme="dark"] #asBox{background:#1b2130}
#asBox.open{opacity:1;visibility:visible;transform:none}
.as-head{display:flex;justify-content:space-between;align-items:center;padding:14px 16px;color:#fff;background:linear-gradient(135deg,#3b82f6,#8b5cf6)}
.as-head button{border:0;background:none;color:#fff;font-size:16px;cursor:pointer}
.as-head small{font-size:11px;opacity:.95;margin-inline:auto 12px}
#asLog{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:8px}
.as-m{max-width:88%;padding:10px 12px;border-radius:14px;font-size:14px;line-height:1.6}
.as-m.bot{align-self:flex-start;background:rgba(128,128,128,.14);border-bottom-right-radius:4px}
.as-m.me{align-self:flex-end;color:#fff;background:linear-gradient(135deg,#3b82f6,#8b5cf6);border-bottom-left-radius:4px}
.as-card{display:grid;grid-template-columns:1fr auto;gap:2px 10px;margin-top:8px;padding:8px 10px;border-radius:12px;text-decoration:none;color:inherit;
  background:var(--card,#fff);border:1px solid rgba(128,128,128,.25);transition:transform .15s}
[data-theme="dark"] .as-card{background:#252d40}
.as-card:hover{transform:translateX(-3px)}
.as-card b{font-size:13px}.as-card span{grid-column:1;font-size:11px;opacity:.7}
.as-card em{grid-row:1/3;grid-column:2;align-self:center;font-style:normal;font-weight:800;color:#3b82f6}
.as-link{display:block;margin-top:8px;color:#3b82f6;font-weight:700;text-decoration:none}
.as-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.as-chips button{padding:6px 10px;border-radius:99px;border:1px solid rgba(59,130,246,.5);background:transparent;color:inherit;font-size:12px;cursor:pointer}
.as-chips button:hover{background:rgba(59,130,246,.15)}
#asForm{display:flex;gap:8px;padding:10px;border-top:1px solid rgba(128,128,128,.2)}
#asInp{flex:1;min-width:0;padding:10px 12px;border-radius:99px;border:1px solid rgba(128,128,128,.3);background:transparent;color:inherit;font:inherit;font-size:14px}
#asForm button{width:42px;border:0;border-radius:50%;background:linear-gradient(135deg,#3b82f6,#8b5cf6);color:#fff;font-size:16px;cursor:pointer}
</style>
<script>
(function(){
  const $=id=>document.getElementById(id);
  const box=$('asBox'),log=$('asLog'),inp=$('asInp');
  const START=["أنصحني بموبايل تحت 500","وين العروض؟","أسعار الاشتراك","قارن iPhone 15 و Galaxy S24"];
  function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
  function add(cls,html){const d=document.createElement('div');d.className='as-m '+cls;d.innerHTML=html;log.appendChild(d);log.scrollTop=log.scrollHeight;return d}
  function bot(r){
    let h=esc(r.reply);
    (r.items||[]).forEach(i=>{h+='<a class="as-card" href="'+esc(i.url)+'"><b>'+esc(i.name)+'</b><span>'+esc(i.meta)+'</span><em>$'+esc(i.price)+'</em></a>'});
    if(r.link)h+='<a class="as-link" href="'+esc(r.link.url)+'">'+esc(r.link.text)+' ←</a>';
    if(r.chips&&r.chips.length)h+='<div class="as-chips">'+r.chips.map(c=>'<button type="button" data-q="'+esc(c)+'">'+esc(c)+'</button>').join('')+'</div>';
    add('bot',h);
    if(r.left!==undefined&&r.left!==null)$('asLeft').textContent='باقي '+r.left+' من 3';
    if(r.limit){inp.disabled=true;inp.placeholder='اشتركي لتكملي 🔒';}
  }
  async function send(t){
    t=(t||'').trim();if(!t)return;
    add('me',esc(t));inp.value='';
    const w=add('bot','...');
    try{
      const res=await fetch('/api/assistant',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:t})});
      const r=await res.json();w.remove();bot(r);
    }catch(e){w.textContent='صار خطأ بالاتصال، جرّبي كمان مرة';}
  }
  $('asBtn').onclick=()=>{
    box.classList.toggle('open');
    if(box.classList.contains('open')&&!log.children.length)bot({reply:'أهلاً! أنا مساعد TechZone 🤖 كيف بقدر أساعدك؟',chips:START});
  };
  $('asClose').onclick=()=>box.classList.remove('open');
  $('asForm').onsubmit=e=>{e.preventDefault();send(inp.value)};
  log.addEventListener('click',e=>{const b=e.target.closest('[data-q]');if(b)send(b.dataset.q)});
})();
</script>
"""