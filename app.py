from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)

# Azure-ready: uses DATABASE_URL env var if set, else local SQLite
db_url = os.environ.get("DATABASE_URL", "sqlite:///expenses.db")
app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ---------- Model ----------
class Expense(db.Model):
    id         = db.Column(db.Integer, primary_key=True)
    title      = db.Column(db.String(120), nullable=False)
    amount     = db.Column(db.Float, nullable=False)
    category   = db.Column(db.String(60), nullable=False)
    date       = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    note       = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":       self.id,
            "title":    self.title,
            "amount":   self.amount,
            "category": self.category,
            "date":     self.date.strftime("%Y-%m-%d"),
            "note":     self.note or "",
        }

# ---------- Routes ----------
@app.route("/")
def index():
    expenses  = Expense.query.order_by(Expense.date.desc()).all()
    total     = sum(e.amount for e in expenses)
    return render_template("index.html", expenses=expenses, total=total)

@app.route("/add", methods=["POST"])
def add():
    title    = request.form.get("title", "").strip()
    amount   = request.form.get("amount", "0")
    category = request.form.get("category", "Other")
    date_str = request.form.get("date", "")
    note     = request.form.get("note", "").strip()

    if not title or not amount:
        return redirect(url_for("index"))

    try:
        exp_date = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else datetime.utcnow().date()
        expense  = Expense(
            title=title,
            amount=float(amount),
            category=category,
            date=exp_date,
            note=note,
        )
        db.session.add(expense)
        db.session.commit()
    except Exception:
        db.session.rollback()

    return redirect(url_for("index"))

@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete(expense_id):
    exp = Expense.query.get_or_404(expense_id)
    db.session.delete(exp)
    db.session.commit()
    return redirect(url_for("index"))

@app.route("/api/summary")
def summary():
    expenses = Expense.query.all()
    by_cat   = {}
    for e in expenses:
        by_cat[e.category] = by_cat.get(e.category, 0) + e.amount
    return jsonify(by_cat)

# ---------- Init ----------
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port, debug=False)
