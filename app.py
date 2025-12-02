
import os, decimal
from flask import Flask, render_template, redirect, url_for, request, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-change')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///data.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='customer')  # admin or customer

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120))
    description = db.Column(db.Text)
    image_url = db.Column(db.String(512))
    price = db.Column(db.Numeric(10,2), default=0.00)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.before_first_request
def create_tables_and_seed():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', role='admin')
        admin.set_password('admin123')  # change immediately in prod
        db.session.add(admin)
        db.session.commit()
    # seed products if none
    if Product.query.count() == 0:
        samples = [
            {"title":"Robo Helper","description":"Smart home robot","image_url":"https://i.imgur.com/E3r7VQ1.jpeg","price":"199.99"},
            {"title":"Industrial Bot","description":"Heavy duty industrial robot","image_url":"https://i.imgur.com/3ZQ3vfm.jpeg","price":"2499.00"},
            {"title":"Laptop Pro 14","description":"Powerful laptop","image_url":"https://i.imgur.com/5fK4yVn.jpeg","price":"1299.00"},
            {"title":"LapBook Air","description":"Lightweight laptop","image_url":"https://i.imgur.com/SvRrZd2.jpeg","price":"899.00"},
            {"title":"Nano Bot 2","description":"Mini assistant robot","image_url":"https://i.imgur.com/2s9Yb9N.jpeg","price":"149.00"},
            {"title":"Gaming Laptop X","description":"High performance gaming laptop","image_url":"https://i.imgur.com/7VQb0gG.jpeg","price":"2199.00"}
        ]
        for p in samples:
            prod = Product(title=p['title'], description=p['description'], image_url=p['image_url'], price=p['price'])
            db.session.add(prod)
        db.session.commit()

@app.route('/')
def index():
    products = Product.query.all()
    return render_template('index.html', products=products)

# AUTH
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        if not username or not password:
            flash('Username and password required', 'warning')
            return redirect(url_for('register'))
        if User.query.filter_by(username=username).first():
            flash('Username taken', 'warning'); return redirect(url_for('register'))
        user = User(username=username)
        user.set_password(password)
        db.session.add(user); db.session.commit()
        flash('Account created, please log in', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        username = request.form['username'].strip()
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(password):
            flash('Invalid credentials', 'danger'); return redirect(url_for('login'))
        login_user(user)
        flash('Logged in', 'success')
        return redirect(url_for('admin_dashboard') if user.role=='admin' else url_for('customer_dashboard'))
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user(); flash('Logged out', 'info'); return redirect(url_for('index'))

# CUSTOMER
@app.route('/customer_dashboard')
@login_required
def customer_dashboard():
    if current_user.role != 'customer': return redirect(url_for('admin_dashboard'))
    products = Product.query.all()
    cart = session.get('cart', {})
    # compute total
    total = sum(decimal.Decimal(str(p['price']))*q for p,q in [( {'price':float(Product.query.get(int(k)).price)}, v) for k,v in cart.items()]) if cart else 0
    return render_template('customer_dashboard.html', products=products, cart=cart, total=total)

# CART endpoints (session-based)
@app.route('/cart/add/<int:product_id>', methods=['POST'])
@login_required
def cart_add(product_id):
    cart = session.get('cart', {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    session['cart'] = cart
    flash('Added to cart', 'success')
    return redirect(request.referrer or url_for('customer_dashboard'))

@app.route('/cart/remove/<int:product_id>', methods=['POST'])
@login_required
def cart_remove(product_id):
    cart = session.get('cart', {})
    key = str(product_id)
    if key in cart:
        del cart[key]
        session['cart'] = cart
    flash('Removed from cart', 'info')
    return redirect(request.referrer or url_for('customer_dashboard'))

# ADMIN
@app.route('/admin_dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin': flash('Unauthorized','danger'); return redirect(url_for('index'))
    users = User.query.all(); products = Product.query.all()
    return render_template('admin_dashboard.html', users=users, products=products)

@app.route('/admin/product/new', methods=['GET','POST'])
@login_required
def admin_new_product():
    if current_user.role != 'admin': return redirect(url_for('index'))
    if request.method=='POST':
        title = request.form['title']; desc = request.form['description']; img = request.form['image_url']; price = request.form['price'] or "0.00"
        prod = Product(title=title, description=desc, image_url=img, price=price)
        db.session.add(prod); db.session.commit(); flash('Product added','success'); return redirect(url_for('admin_dashboard'))
    return render_template('admin_product_form.html')

@app.route('/admin/product/edit/<int:pid>', methods=['GET','POST'])
@login_required
def admin_edit_product(pid):
    if current_user.role != 'admin': return redirect(url_for('index'))
    prod = Product.query.get_or_404(pid)
    if request.method=='POST':
        prod.title = request.form['title']; prod.description = request.form['description']; prod.image_url = request.form['image_url']; prod.price = request.form['price'] or 0
        db.session.commit(); flash('Product updated','success'); return redirect(url_for('admin_dashboard'))
    return render_template('admin_product_form.html', product=prod)

@app.route('/admin/product/delete/<int:pid>', methods=['POST'])
@login_required
def admin_delete_product(pid):
    if current_user.role != 'admin': return redirect(url_for('index'))
    prod = Product.query.get_or_404(pid); db.session.delete(prod); db.session.commit(); flash('Product deleted','info'); return redirect(url_for('admin_dashboard'))

# Health
@app.route('/_health')
def health():
    return 'ok', 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)), debug=True)
