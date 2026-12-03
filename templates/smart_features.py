from flask import render_template, request, redirect, url_for, flash, abort
from flask_login import current_user
from sqlalchemy import func

ADMIN_USERS = ["admin"]  # بدّليها باسم حسابك بالموقع

# الاستخدام: (الاسم، وزن الأداء، وزن الكاميرا، وزن البطارية)
USAGE = {
    "gaming": ("ألعاب", (.6, .1, .3)),
    "photo": ("تصوير", (.2, .6, .2)),
    "study": ("دراسة وعمل", (.3, .1, .6)),
    "daily": ("استخدام يومي", (.34, .33, .33)),
}


def register(app, db, Product, Review, User, Subscription, Favorite):

    def is_admin():
        return current_user.is_authenticated and current_user.username in ADMIN_USERS

    # ---------- الاقتراح الذكي ----------
    @app.route("/recommend")
    def recommend():
        category = request.args.get("category", "")
        usage = request.args.get("usage", "")
        budget = request.args.get("budget", type=float)
        searched = bool(category and usage in USAGE and budget)
        results = []
        if searched:
            w = USAGE[usage][1]
            items = Product.query.filter(Product.category == category,
                                         Product.price <= budget).all()
            for p in items:
                score = p.performance * w[0] + p.camera * w[1] + p.battery * w[2]
                match = min(100, round(score * 0.85 + (p.rating or 0) * 20 * 0.15))
                parts = [("الأداء", p.performance), ("الكاميرا", p.camera), ("البطارية", p.battery)]
                results.append({"p": p, "match": match,
                                "best": max(parts, key=lambda x: x[1]),
                                "saved": int(budget - p.price)})
            results.sort(key=lambda r: r["match"], reverse=True)
            results = results[:3]
        return render_template("recommend.html", results=results, category=category,
                               usage=usage, budget=budget, searched=searched, USAGE=USAGE)

    # ---------- لوحة الأدمن ----------
    @app.route("/admin")
    def admin():
        if not is_admin():
            abort(404)
        avg = db.session.query(func.avg(Review.stars)).scalar()
        stats = {
            "products": Product.query.count(),
            "users": User.query.count(),
            "reviews": Review.query.count(),
            "subs": Subscription.query.count(),
            "avg": round(avg, 1) if avg else 0,
            "income": int(db.session.query(func.sum(Subscription.price)).scalar() or 0),
        }
        top = (db.session.query(Product, func.count(Review.id))
               .outerjoin(Review, Review.product_id == Product.id)
               .group_by(Product.id).order_by(func.count(Review.id).desc()).limit(5).all())
        cats = (db.session.query(Product.category, func.count(Product.id))
                .group_by(Product.category).all())
        products = Product.query.order_by(Product.id.desc()).limit(30).all()
        return render_template("admin.html", stats=stats, top=top, cats=cats, products=products,
                               top_max=max([n for _, n in top] + [1]),
                               cat_max=max([n for _, n in cats] + [1]))

    @app.route("/admin/add", methods=["POST"])
    def admin_add():
        if not is_admin():
            abort(404)
        f = request.form
        try:
            db.session.add(Product(
                name=f["name"].strip(), brand=f["brand"].strip(), category=f["category"],
                year=int(f["year"]), price=float(f["price"]),
                rating=float(f.get("rating") or 0),
                performance=int(f.get("performance") or 0), camera=int(f.get("camera") or 0),
                battery=int(f.get("battery") or 0), screen=f.get("screen", ""),
                ram=int(f.get("ram") or 0), storage=int(f.get("storage") or 0)))
            db.session.commit()
            flash("تمت الإضافة ✅")
        except (ValueError, KeyError):
            db.session.rollback()
            flash("تأكدي من تعبئة الحقول صح")
        return redirect(url_for("admin"))

    @app.route("/admin/delete/<int:pid>", methods=["POST"])
    def admin_delete(pid):
        if not is_admin():
            abort(404)
        p = db.get_or_404(Product, pid)
        Review.query.filter_by(product_id=pid).delete()
        Favorite.query.filter_by(product_id=pid).delete()
        db.session.delete(p)
        db.session.commit()
        flash("تم الحذف 🗑️")
        return redirect(url_for("admin"))