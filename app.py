import random
import shutil
import os
from datetime import datetime, timedelta
from flask import (Flask, render_template, request, jsonify, redirect, url_for,
                   flash, abort, session)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (LoginManager, UserMixin, login_user, logout_user,
                         login_required, current_user)
from werkzeug.security import generate_password_hash, check_password_hash

from items_data import ITEMS
from items_extra import ITEMS_EXTRA
from items_more import ITEMS_MORE
from drawings import hero_image as base_image
from drawings_extra import extra_image
from drawings import hero_image
from i18n import LANGS, CATS, translate
from offers import percent, sale_price


def device_image(p):
    return hero_image(p) or extra_image(p) or base_image(p)


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///techzone.db"
app.config["SECRET_KEY"] = "techzone-secret-key-2026"
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "سجّلي دخول أولاً لتفتحي هالصفحة"


# ---------- نسخ احتياطي تلقائي ----------
BACKUP_DIR = "backups"


def backup_now():
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        for path in ("instance/techzone.db", "techzone.db"):
            if os.path.exists(path):
                shutil.copy2(path, os.path.join(BACKUP_DIR, f"techzone_{ts}.db"))
        old = sorted(f for f in os.listdir(BACKUP_DIR) if f.endswith(".db"))
        for f in old[:-20]:
            os.remove(os.path.join(BACKUP_DIR, f))
    except Exception as e:
        print("Backup failed:", e)
@app.after_request
def auto_backup(resp):
    # نسخة بعد أي تسجيل/اشتراك/تعليق/إضافة ناجحة
    if request.method == "POST" and resp.status_code < 400 and not request.path.startswith("/api/"):
        backup_now()
    return resp

CAT_LABELS = {"phone": "موبايل", "watch": "ساعة", "laptop": "لابتوب", "headphone": "سماعة",
              "charger": "شاحن", "camera": "كاميرا", "monitor": "شاشة", "keyboard": "كيبورد",
              "mouse": "ماوس", "tablet": "تابلت", "cable": "وصلة شحن", "stand": "ستاند"}


def chips(p):
    c = p.category
    if c in ("phone", "laptop", "watch"):
        out = []
        if p.screen:
            out.append(f'{p.screen}"')
        if p.ram:
            out.append(f"{p.ram}GB RAM")
        if p.storage:
            out.append(f"{p.storage}GB")
        return out
    if c == "headphone":
        return [p.screen, f"{p.storage}h"]
    if c == "charger":
        out = [p.screen, f"{p.ram}W"]
        if p.storage:
            out.append(f"{p.storage} mAh")
        return out
    return [p.screen] if p.screen else []


app.jinja_env.globals["chips"] = chips
app.jinja_env.globals["device_svg"] = device_image
app.jinja_env.globals["CAT_LABELS"] = CAT_LABELS
app.jinja_env.globals["offer_pct"] = percent
app.jinja_env.globals["sale_price"] = sale_price


# ---------- النماذج ----------
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    brand = db.Column(db.String(50), nullable=False)
    category = db.Column(db.String(20), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)
    rating = db.Column(db.Float, default=0)
    performance = db.Column(db.Integer, default=0)
    camera = db.Column(db.Integer, default=0)
    battery = db.Column(db.Integer, default=0)
    screen = db.Column(db.String(40))
    ram = db.Column(db.Integer)
    storage = db.Column(db.Integer)


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)


class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    stars = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship("User")
    product = db.relationship("Product")


class Favorite(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), nullable=False)
    __table_args__ = (db.UniqueConstraint("user_id", "product_id"),)


class Subscription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    plan = db.Column(db.String(10), nullable=False)
    price = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def seed():
    existing = {p.name for p in Product.query.all()}
    for n, b, c, y, p, r, pf, cam, bat, sc, ram, st in ITEMS + ITEMS_EXTRA + ITEMS_MORE:
        if n not in existing:
            db.session.add(Product(name=n, brand=b, category=c, year=y, price=p, rating=r,
                                   performance=pf, camera=cam, battery=bat,
                                   screen=sc, ram=ram, storage=st))
    db.session.commit()


# الاسم، السعر التجريبي بالدولار، عدد الأيام
PLANS = {
    "daily": ("يومي", 1, 1),
    "weekly": ("أسبوعي", 5, 7),
    "monthly": ("شهري", 15, 30),
    "yearly": ("سنوي", 120, 365),
}


def active_subscription(user):
    if not user.is_authenticated:
        return None
    return (Subscription.query.filter_by(user_id=user.id)
            .filter(Subscription.expires_at > datetime.utcnow())
            .order_by(Subscription.expires_at.desc()).first())


# ---------- متغيرات القوالب ----------
@app.context_processor
def inject_premium():
    return {"premium": active_subscription(current_user) is not None, "PLANS": PLANS}


@app.context_processor
def inject_favs():
    ids = []
    if current_user.is_authenticated:
        ids = [str(f.product_id) for f in Favorite.query.filter_by(user_id=current_user.id)]
    return {"fav_ids": ids}


@app.context_processor
def inject_lang():
    lang = session.get("lang", "ar")
    if lang not in LANGS:
        lang = "ar"
    return {"lang": lang, "text_dir": LANGS[lang][1], "LANGS": LANGS, "CATS": CATS,
            "t": lambda key: translate(lang, key)}


# ---------- الصفحات ----------
@app.route("/")
def index():
    products = Product.query.order_by(Product.year.desc(), Product.rating.desc()).limit(4).all()
    top = Product.query.order_by(Product.rating.desc(), Product.year.desc()).limit(4).all()
    deals = sorted([p for p in Product.query.all() if percent(p)], key=percent, reverse=True)[:4]
    showcase = [Product.query.filter_by(category=c)
                .order_by(Product.year.desc(), Product.rating.desc()).first()
                for c in ("phone", "laptop", "headphone", "watch")]
    stats = {
        "devices": Product.query.count(),
        "brands": db.session.query(Product.brand).distinct().count(),
        "reviews": Review.query.count(),
        "users": User.query.count(),
    }
    return render_template("index.html", products=products, top=top, deals=deals, stats=stats,
                           showcase=[s for s in showcase if s])


@app.route("/product/<int:pid>")
def product(pid):
    p = db.get_or_404(Product, pid)
    similar = (Product.query.filter(Product.category == p.category, Product.id != p.id)
               .order_by(db.func.abs(Product.price - p.price)).limit(4).all())
    reviews = Review.query.filter_by(product_id=pid).order_by(Review.created_at.desc()).all()
    avg = round(sum(r.stars for r in reviews) / len(reviews), 1) if reviews else None
    return render_template("product.html", p=p, similar=similar, reviews=reviews, avg=avg)


@app.route("/product/<int:pid>/review", methods=["POST"])
@login_required
def add_review(pid):
    db.get_or_404(Product, pid)
    stars = request.form.get("stars", type=int)
    comment = request.form.get("comment", "").strip()
    if stars not in (1, 2, 3, 4, 5) or not comment:
        flash("اختاري عدد النجوم واكتبي تعليقاً")
    else:
        db.session.add(Review(product_id=pid, user_id=current_user.id,
                              stars=stars, comment=comment[:500]))
        db.session.commit()
        flash("تم نشر تقييمك ✅")
    return redirect(url_for("product", pid=pid) + "#reviews")


@app.route("/my-reviews")
@login_required
def my_reviews():
    reviews = Review.query.filter_by(user_id=current_user.id).order_by(Review.created_at.desc()).all()
    return render_template("my_reviews.html", reviews=reviews)


@app.route("/products")
def products():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    brand = request.args.get("brand", "")
    sort = request.args.get("sort", "")

    query = Product.query
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%") | Product.brand.ilike(f"%{q}%"))
    if category:
        query = query.filter_by(category=category)
    if brand:
        query = query.filter_by(brand=brand)
    if sort == "price_asc":
        query = query.order_by(Product.price.asc())
    elif sort == "price_desc":
        query = query.order_by(Product.price.desc())
    elif sort == "rating":
        query = query.order_by(Product.rating.desc())
    elif sort == "newest":
        query = query.order_by(Product.year.desc())

    brands = [b[0] for b in db.session.query(Product.brand).distinct().order_by(Product.brand)]
    return render_template("products.html", products=query.all(), brands=brands,
                           q=q, category=category, brand=brand, sort=sort)


@app.route("/compare")
def compare():
    allp = Product.query.order_by(Product.category, Product.year.desc()).all()
    a = db.session.get(Product, request.args.get("a", type=int) or 0)
    b = db.session.get(Product, request.args.get("b", type=int) or 0)
    if not (a and b):
        phones = [p for p in allp if p.category == "phone"]
        a = a or phones[0]
        b = b or phones[1]

    metrics = [("الأداء", "performance", 1), ("الكاميرا", "camera", 1),
               ("البطارية", "battery", 1), ("التقييم", "rating", 20)]
    rows, wa, wb = [], 0, 0
    for label, key, m in metrics:
        va, vb = int(getattr(a, key) * m), int(getattr(b, key) * m)
        wa += va > vb
        wb += vb > va
        rows.append((label, va, vb))
    if a.price < b.price:
        wa += 1
    elif b.price < a.price:
        wb += 1
    winner = a if wa > wb else b if wb > wa else None
    return render_template("compare.html", allp=allp, a=a, b=b, rows=rows, winner=winner)


@app.route("/favorites")
def favorites():
    return render_template("favorites.html", products=Product.query.order_by(Product.year.desc()).all())


@app.route("/favorite/<int:pid>", methods=["POST"])
@login_required
def toggle_favorite(pid):
    db.get_or_404(Product, pid)
    fav = Favorite.query.filter_by(user_id=current_user.id, product_id=pid).first()
    if fav:
        db.session.delete(fav)
        state = False
    else:
        db.session.add(Favorite(user_id=current_user.id, product_id=pid))
        state = True
    db.session.commit()
    return jsonify({"favorite": state})


@app.route("/challenges")
def challenges():
    return render_template("challenges.html")


@app.route("/api/pair")
def api_pair():
    items = Product.query.filter_by(category="phone").all()
    while True:
        a, b = random.sample(items, 2)
        if a.price != b.price:
            break
    return jsonify([{"name": p.name, "brand": p.brand, "price": int(p.price)} for p in (a, b)])


@app.route("/offers")
def offers():
    items = sorted([p for p in Product.query.all() if percent(p)], key=percent, reverse=True)
    end = datetime.now().replace(hour=23, minute=59, second=59, microsecond=0)
    return render_template("offers.html", products=items, end_ts=int(end.timestamp() * 1000))


@app.route("/lang/<code>")
def set_lang(code):
    if code in LANGS:
        session["lang"] = code
    return redirect(request.referrer or url_for("index"))


# ---------- الحسابات ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not username or not email:
            flash("عبّي كل الحقول")
        elif len(password) < 6:
            flash("كلمة السر لازم تكون 6 أحرف على الأقل")
        elif User.query.filter((User.username == username) | (User.email == email)).first():
            flash("الاسم أو الإيميل مستخدم من قبل")
        else:
            user = User(username=username, email=email,
                        password_hash=generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("أهلاً فيك! تم إنشاء الحساب 🎉")
            return redirect(url_for("index"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        ident = (request.form.get("username") or request.form.get("email") or "").strip()
        password = request.form.get("password", "")
        user = User.query.filter(
            (User.username == ident) | (User.email == ident.lower())).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            nxt = request.args.get("next")
            return redirect(nxt if nxt and nxt.startswith("/") else url_for("index"))
        flash("اسم المستخدم أو كلمة السر غلط")
    return render_template("login.html")


@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("index"))

@app.route("/plans")
# ---------- الاشتراكات ----------
@app.route("/subscribe", methods=["GET", "POST"])
@login_required
def subscribe():
    if request.method == "POST":
        plan = request.form.get("plan", "")
        if plan in PLANS:
            _, price, days = PLANS[plan]
            current = active_subscription(current_user)
            start = current.expires_at if current else datetime.utcnow()
            db.session.add(Subscription(user_id=current_user.id, plan=plan, price=price,
                                        expires_at=start + timedelta(days=days)))
            db.session.commit()
            flash("تم تفعيل اشتراكك ✅")
            return redirect(url_for("index"))
        flash("اختاري خطة صحيحة")
    return render_template("plans.html", current=active_subscription(current_user))

from upgrade_feature import register
register(app, db, Product, active_subscription)
from assistant_feature import register as register_assistant
register_assistant(app, db, Product, PLANS, percent , active_subscription)
from smart_features import register as register_smart
register_smart(app, db, Product, Review, User, Subscription, Favorite)
from profile_feature import register as register_profile
register_profile(app, db, Product, Review, User, Subscription, Favorite)
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed()
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        backup_now()  # نسخة كل ما تشغّل المشروع
        app.run(debug=True, use_reloader=False)