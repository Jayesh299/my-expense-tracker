from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from models import db, User, Expense
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key'
# Agar cloud pe DATABASE_URL set hai toh wo use hoga, nahi toh local sqlite
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///expenses.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
@login_required
def index():
    user_expenses = Expense.query.filter_by(user_id=current_user.id).all()
    total = sum(e.amount for e in user_expenses)
    return render_template('index.html', expenses=user_expenses, total=total)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        user = User.query.filter_by(username=username).first()
        if not user:
            # Agar user nahi hai toh naya bana dete hain (Testing ke liye simple rakha hai)
            user = User(username=username, password='password123')
            db.session.add(user)
            db.session.commit()
        
        login_user(user)
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/add', methods=['POST'])
@login_required
def add_expense():
    amount = request.form.get('amount')
    category = request.form.get('category')
    date = request.form.get('date')
    new_exp = Expense(amount=float(amount), category=category, date=date, owner=current_user)
    db.session.add(new_exp)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)