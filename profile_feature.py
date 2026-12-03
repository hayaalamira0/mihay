from datetime import datetime
from flask import (render_template_string, request, redirect, url_for, flash)
from flask_login import current_user, login_required

COLORS = [("#3b82f6", "#8b5cf6"), ("#f97316", "#ef4444"), ("#10b981", "#06b6d4"),
          ("#ec4899", "#8b5cf6"), ("#f59e0b", "#84cc16")]

PAGE = """{% extends 'base.html' %}
{% block title %}ملفي الشخصي | MiHay TechZone{% endblock %}
{% block content %}
<style>
.pf-head{display:flex;align-items:center;gap:18px;flex-wrap:wrap;margin:10px 0 22px}
.pf-av{width:88px;height:88px;border-radius:50%;display:flex;align-items:center;justify-content:center;
  font-size:2.5rem;font-weight:800;color:#fff;box-shadow:0 8px 26px rgba(59,130,246,.35)}
.pf-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin-bottom:24px}
.pf-stats div{text-align:center;padding:16px 8px;border-radius:16px;background:rgba(91,140,255,.1);
  border:1px solid rgba(91,140,255,.25)}
.pf-stats b{display:block;font-size:1.6rem;color:#5b8cff}
.pf-item{padding:12px 14px;border-radius:14px;border:1px solid rgba(91,140,255,.22);margin-bottom:10px}
.pf-rename{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 22px}
.pf-rename input{flex:1;min-width:180px}
</style>
<section class="wrap">
  {% for m in get_flashed_messages() %}<p class="alert">{{ m }}</p>{% endfor %}
  <div class="pf-head">
    <div class="pf-av" style="background:linear-gradient(135deg,{{ c1 }},{{ c2 }})">{{ letter }}</div>
    <div>
      <h1 style="margin:0">{{ current_user.username }}</h1>
      <p class="muted" style="margin:4px 0">{{ current_user.email }}</p>
      {% if sub %}<span class="rate">⭐ مشترك {{ PLANS[sub.plan][0] }} حتى {{ sub.expires_at.strftime('%Y-%m-%d') }}</span>
      {% else %}<span class="muted">حساب مجاني</span>{% endif %}
    </div>
  </div>

  <form class="pf-rename" method="post" action="/profile/rename">
    <input name="username" minlength="3" maxlength="30" placeholder="اسم جديد" required>
    <button class="btn btn-primary" type="submit">تغيير الاسم</button>
  </form>

  <div class="pf-stats">
    <div><b>{{ reviews|length }}</b><span>تقييماتي</span></div>
    <div><b>{{ favs|length }}</b><span>مفضلتي</span></div>
    <div><b>{{ 'مميز' if sub else 'مجاني' }}</b><span>نوع الحساب</span></div>
  </div>

  <h2 class="sec-title">آخر تقييماتي</h2>
  {% for r in reviews[:5] %}
  <div class="pf-item">
    <a href="/product/{{ r.product.id }}"><b>{{ r.product.name }}</b></a>
    <span class="rate">{{ '★' * r.stars }}{{ '☆' * (5 - r.stars) }}</span>
    <p style="margin:6px 0 0">{{ r.comment }}</p>
  </div>
  {% else %}<p class="empty">ما كتبتي تقييمات بعد.</p>{% endfor %}

  <h2 class="sec-title">مفضلتي</h2>
  {% for p in favs %}
  <div class="pf-item"><a href="/product/{{ p.id }}"><b>{{ p.name }}</b></a>
    <span class="muted"> · ${{ p.price|int }}</span></div>
  {% else %}<p class="empty">ما في أجهزة بالمفضلة.</p>{% endfor %}
</section>
{% endblock %}"""


def register(app, db, Product, Review, User, Subscription, Favorite):
    @app.route("/profile")
    @login_required
    def profile():
        u = current_user
        c1, c2 = COLORS[sum(map(ord, u.username)) % len(COLORS)]
        reviews = Review.query.filter_by(user_id=u.id).order_by(Review.created_at.desc()).all()
        favs = [db.session.get(Product, f.product_id)
                for f in Favorite.query.filter_by(user_id=u.id).all()]
        favs = [p for p in favs if p]
        sub = (Subscription.query.filter_by(user_id=u.id)
               .filter(Subscription.expires_at > datetime.utcnow())
               .order_by(Subscription.expires_at.desc()).first())
        return render_template_string(PAGE, c1=c1, c2=c2, letter=u.username[:1].upper(),
                                      reviews=reviews, favs=favs, sub=sub)

    @app.route("/profile/rename", methods=["POST"])
    @login_required
    def profile_rename():
        name = request.form.get("username", "").strip()
        if len(name) < 3 or len(name) > 30:
            flash("الاسم لازم يكون بين 3 و30 حرف")
        elif name == current_user.username:
            flash("هاد اسمك الحالي أصلاً")
        elif User.query.filter(User.username == name, User.id != current_user.id).first():
            flash("الاسم مستخدم من قبل، جرّبي غيره")
        else:
            current_user.username = name
            db.session.commit()
            flash("تم تغيير اسمك ✅")
        return redirect(url_for("profile"))