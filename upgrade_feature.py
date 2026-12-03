from flask import render_template, request, redirect, url_for, flash
from flask_login import current_user

# خليها True إذا بدك الميزة للمشتركين فقط
PREMIUM_ONLY = False

CATEGORIES = ["phone", "laptop", "watch", "tablet"]
METRICS = (("الأداء", "performance"), ("الكاميرا", "camera"), ("البطارية", "battery"))


def register(app, db, Product, active_subscription):
    @app.route("/upgrade")
    def upgrade():
        if PREMIUM_ONLY and not active_subscription(current_user):
            flash("هاي الميزة للمشتركين فقط ⭐")
            return redirect(url_for("subscribe"))

        allp = (Product.query.filter(Product.category.in_(CATEGORIES))
                .order_by(Product.category, Product.name).all())
        a = db.session.get(Product, request.args.get("a", type=int) or 0)
        b = db.session.get(Product, request.args.get("b", type=int) or 0)
        result, error = None, None

        if a and b:
            if a.id == b.id or a.category != b.category:
                error = "اختاري جهازين مختلفين من نفس الفئة"
            else:
                rows = []
                for label, key in METRICS:
                    old, new = getattr(a, key) or 0, getattr(b, key) or 0
                    if old > 0:
                        rows.append((label, old, new, round((new - old) / old * 100)))
                gain = round(sum(r[3] for r in rows) / len(rows)) if rows else 0
                diff = round(b.price - a.price)
                per_point = round(diff / gain, 1) if gain > 0 and diff > 0 else None

                if gain >= 30:
                    verdict, icon, cls = "بدّلي! الفرق كبير", "🔥", "yes"
                elif gain >= 12:
                    verdict, icon, cls = "ممكن، حسب ميزانيتك", "🤔", "maybe"
                else:
                    verdict, icon, cls = "استني، ما بتستاهل", "✋", "no"

                result = {"rows": rows, "gain": gain, "diff": diff,
                          "per_point": per_point, "verdict": verdict,
                          "icon": icon, "cls": cls}

        return render_template("upgrade.html", allp=allp, a=a, b=b,
                               result=result, error=error)