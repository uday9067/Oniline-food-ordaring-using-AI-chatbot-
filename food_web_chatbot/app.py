from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
# Add this line with other imports in app.py
from models import db, User, FoodItem, Cart, CartItem, FavoriteItem, OrderHistory, Review, OTP, UserAddress, UserPreference
from chatbot import AdvancedFoodChatbot
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_mail import Mail, Message
import uuid
import json
from datetime import datetime
import random
import secrets
import string
from datetime import datetime, timedelta

def send_otp_email(email, otp_code, purpose="registration"):
    """Send OTP email to user"""
    try:
        print(f"📧 Attempting to send OTP email to: {email}")
        print(f"🔧 Mail config - Server: {app.config.get('MAIL_SERVER')}")
        print(f"🔧 Mail config - Port: {app.config.get('MAIL_PORT')}")
        print(f"🔧 Mail config - Username: {app.config.get('MAIL_USERNAME')}")
        
        subject = ""
        body = ""
        
        if purpose == "registration":
            subject = "Your FoodBot Registration OTP"
            body = f"""Your OTP code is: {otp_code}. This code will expire in 10 minutes."""
        
        from flask_mail import Message
        msg = Message(
            subject=subject,
            recipients=[email],
            body=body
        )
        
        mail.send(msg)
        print(f"✅ OTP email sent successfully to {email}")
        return True
        
    except Exception as e:
        print(f"❌ ERROR in send_otp_email: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def send_otp_email(email, otp_code, purpose="registration"):
    """Send OTP email to user"""
    try:
        print(f"📧 Preparing to send OTP email to: {email}")
        
        subject = "Your FoodBot OTP Code"
        
        # Simple plain text email
        body = f"""
        FoodBot OTP Verification
        
        Your OTP code is: {otp_code}
        
        This code will expire in 10 minutes.
        
        If you didn't request this, please ignore this email.
        
        --
        FoodBot Team
        """
        
        from flask_mail import Message
        msg = Message(
            subject=subject,
            recipients=[email],
            body=body
        )
        
        mail.send(msg)
        print(f"✅ Email sent successfully to {email}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return False

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secure-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///website.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

chatbot = AdvancedFoodChatbot(db)


# Configure email
# Email Configuration - SIMPLIFIED FOR TESTING
# Email Configuration for Gmail
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'bytebots0@gmail.com'  # Your Gmail address
app.config['MAIL_PASSWORD'] = 'pqor urej ccqj zixz'     # App password (NOT regular password)
app.config['MAIL_DEFAULT_SENDER'] = 'bytebots0@gmail.com'
app.config['MAIL_DEBUG'] = True  # Helps with debugging

from flask_mail import Mail
mail = Mail(app)
# Update send_otp function:
def send_otp_via_email(email, otp_code):
    msg = Message(
        'Your FoodBot OTP Code',
        sender='bytebots0@gmail.com',
        recipients=[email]
    )
    msg.body = f'Your OTP code is: {otp_code}. It expires in 10 minutes.'
    mail.send(msg)
def init_advanced_data():
    with app.app_context():
        try:
            # Create all tables
            db.create_all()
            
            # Admin user
            admin = User.query.filter_by(username='admin').first()
            if not admin:
                admin = User(username='admin', email='admin@foodbot.com', is_admin=True)
                admin.set_password('admin123')
                db.session.add(admin)

            # Demo user
            demo_user = User.query.filter_by(username='uday').first()
            if not demo_user:
                demo_user = User(username='uday', email='uday@foodbot.com')
                demo_user.set_password('Uday123')
                db.session.add(demo_user)
            
            # Advanced menu with more items
            menu_items = [
                FoodItem(name="margherita-pizza", description="Classic pizza with fresh tomatoes and mozzarella", 
                        price=12.99, category="main", image_url="https://images.unsplash.com/photo-1513104890138-7c749659a591?w=400", created_by=1),
                FoodItem(name="cheeseburger", description="Juicy beef burger with cheese and vegetables", 
                        price=9.99, category="main", image_url="https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400", created_by=1),
                FoodItem(name="creamy-pasta", description="Pasta in rich cream sauce with mushrooms", 
                        price=11.99, category="main", image_url="https://images.unsplash.com/photo-1555949258-eb67b1ef0ceb?w=400", created_by=1),
                FoodItem(name="salmon-sushi", description="Fresh salmon sushi rolls with avocado", 
                        price=14.99, category="main", image_url="https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?w=400", created_by=1),
                FoodItem(name="caesar-salad", description="Fresh salad with caesar dressing and croutons", 
                        price=8.99, category="main", image_url="https://images.unsplash.com/photo-1546793665-c74683f339c1?w=400", created_by=1),
                FoodItem(name="chocolate-cake", description="Rich chocolate cake with chocolate ganache", 
                        price=6.99, category="dessert", image_url="https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=400", created_by=1),
                FoodItem(name="vanilla-icecream", description="Creamy vanilla ice cream with toppings", 
                        price=4.99, category="dessert", image_url="https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=400", created_by=1),
                FoodItem(name="coke", description="Cold refreshing Coca-Cola", 
                        price=1.99, category="beverage", image_url="https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=400", created_by=1),
                FoodItem(name="coffee", description="Freshly brewed coffee", 
                        price=2.99, category="beverage", image_url="https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=400", created_by=1),
            ]
            
            for item in menu_items:
                if not FoodItem.query.filter_by(name=item.name).first():
                    db.session.add(item)
            
            db.session.commit()
            chatbot.load_menu_items()
            print("✅ Advanced FoodBot initialized!")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
            db.session.rollback()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.before_request
def before_request():
    if not current_user.is_authenticated and 'guest_user_id' not in session:
        try:
            guest_username = f'guest_{uuid.uuid4().hex[:8]}'
            guest_user = User(username=guest_username, email=f'{guest_username}@foodbot.com')
            guest_user.set_password('guest')
            db.session.add(guest_user)
            db.session.commit()
            session['guest_user_id'] = guest_user.id
        except Exception as e:
            session['guest_user_id'] = f'temp_{uuid.uuid4().hex[:8]}'

# ========== AUTHENTICATION ROUTES ==========
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'GET':
        return render_template('otp_register.html')  # Use the new OTP template
        
    if request.method == 'POST':
        try:
            data = request.get_json()
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
            phone = data.get('phone')
            
            if User.query.filter_by(username=username).first():
                return jsonify({'success': False, 'message': 'Username already exists!'})
            
            if User.query.filter_by(email=email).first():
                return jsonify({'success': False, 'message': 'Email already registered!'})
            
            # Verify OTP was used (check in OTP table)
            otp_used = OTP.query.filter_by(
                email=email, 
                purpose='registration', 
                is_used=True
            ).first()
            
            if not otp_used:
                return jsonify({'success': False, 'message': 'Please verify your email with OTP first!'})
            
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            # Create default preferences
            preferences = UserPreference(user_id=user.id)
            db.session.add(preferences)
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Registration successful!'})
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)})

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('Login successful!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

# ========== MAIN ROUTES ==========
@app.route('/')
def index():
    try:
        menu_items = FoodItem.query.filter_by(is_available=True).all()
        
        user_favorites = []
        if current_user.is_authenticated:
            favorites = FavoriteItem.query.filter_by(user_id=current_user.id).all()
            user_favorites = [fav.food_item_id for fav in favorites]
        
        return render_template('index.html', 
                             menu_items=menu_items, 
                             user_favorites=user_favorites)
        
    except Exception as e:
        print(f"❌ Error in index: {e}")
        return render_template('index.html', menu_items=[], user_favorites=[])

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/cart')
def cart_page():
    try:
        user_id = current_user.id if current_user.is_authenticated else session.get('guest_user_id')
        
        if not user_id:
            return render_template('cart.html', cart_items=[], total=0)
        
        cart = Cart.query.filter_by(user_id=user_id).first()
        if not cart:
            cart = Cart(user_id=user_id)
            db.session.add(cart)
            db.session.commit()
        
        cart_items = CartItem.query.filter_by(cart_id=cart.id).all()
        total = sum(item.food_item.price * item.quantity for item in cart_items) if cart_items else 0
        
        return render_template('cart.html', cart_items=cart_items, total=total)
    except Exception as e:
        print(f"❌ Error loading cart: {e}")
        return render_template('cart.html', cart_items=[], total=0)

# ========== API ROUTES ==========
@app.route('/api/chat', methods=['POST'])
def chat_api():
    try:
        user_message = request.json.get('message', '').strip()
        print(f"📨 Received chat message: '{user_message}'")
        
        if not user_message:
            return jsonify({'response': 'Please type a message!', 'cart': {'total_items': 0, 'total_price': 0, 'items': []}})
        
        user_id = current_user.id if current_user.is_authenticated else session.get('guest_user_id')
        
        if not user_id:
            return jsonify({'response': 'Please refresh the page and try again.', 'cart': {'total_items': 0, 'total_price': 0, 'items': []}})
        
        bot_response = chatbot.process_advanced_message(user_id, user_message)
        print(f"🤖 Bot response: {bot_response}")
        
        cart = Cart.query.filter_by(user_id=user_id).first()
        cart_data = {
            'total_items': 0,
            'total_price': 0,
            'items': []
        }
        
        if cart:
            cart_items = CartItem.query.filter_by(cart_id=cart.id).all()
            cart_data['total_items'] = sum(item.quantity for item in cart_items)
            cart_data['total_price'] = sum(item.food_item.price * item.quantity for item in cart_items)
            cart_data['items'] = [{
                'name': item.food_item.name,
                'quantity': item.quantity,
                'price': item.food_item.price
            } for item in cart_items]
        
        return jsonify({
            'response': bot_response,
            'cart': cart_data
        })
        
    except Exception as e:
        print(f"❌ Chat API error: {str(e)}")
        return jsonify({
            'response': 'I encountered an error. Please try again in a moment.',
            'cart': {'total_items': 0, 'total_price': 0, 'items': []}
        })

@app.route('/api/cart')
def get_cart():
    try:
        user_id = current_user.id if current_user.is_authenticated else session.get('guest_user_id')
        if not user_id:
            return jsonify({'items': [], 'total': 0})
            
        cart = Cart.query.filter_by(user_id=user_id).first()
        if cart:
            cart_items = CartItem.query.filter_by(cart_id=cart.id).all()
            cart_data = []
            for item in cart_items:
                cart_data.append({
                    'id': item.id,
                    'name': item.food_item.name,
                    'quantity': item.quantity,
                    'price': item.food_item.price,
                    'total': item.food_item.price * item.quantity
                })
            total = sum(item['total'] for item in cart_data)
        else:
            cart_data = []
            total = 0
        
        return jsonify({
            'items': cart_data,
            'total': total
        })
    except Exception as e:
        print(f"❌ Error getting cart: {e}")
        return jsonify({'items': [], 'total': 0})

# ========== FAVORITES ROUTES ==========
@app.route('/favorites')
@login_required
def favorites():
    try:
        favorites = db.session.query(FavoriteItem, FoodItem).join(
            FoodItem, FavoriteItem.food_item_id == FoodItem.id
        ).filter(FavoriteItem.user_id == current_user.id).all()
        
        favorite_items = []
        for fav, food_item in favorites:
            favorite_items.append({
                'food_item': food_item,
                'id': fav.id
            })
        
        return render_template('favorites.html', favorites=favorite_items)
    except Exception as e:
        print(f"❌ Error loading favorites: {e}")
        return render_template('favorites.html', favorites=[])

@app.route('/api/favorite/<item_name>', methods=['POST'])
@login_required
def toggle_favorite(item_name):
    try:
        food_item = FoodItem.query.filter_by(name=item_name).first()
        if not food_item:
            return jsonify({'success': False, 'message': 'Item not found'}), 404
        
        existing = FavoriteItem.query.filter_by(
            user_id=current_user.id,
            food_item_id=food_item.id
        ).first()
        
        if existing:
            db.session.delete(existing)
            action = 'removed'
            message = 'Item removed from favorites'
        else:
            favorite = FavoriteItem(
                user_id=current_user.id,
                food_item_id=food_item.id
            )
            db.session.add(favorite)
            action = 'added'
            message = 'Item added to favorites'
        
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': message,
            'action': action,
            'item_name': item_name
        })
        
    except Exception as e:
        print(f"❌ Error toggling favorite: {e}")
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

# ========== ORDERS ROUTES ==========
@app.route('/orders')
@login_required
def order_history():
    try:
        orders = OrderHistory.query.filter_by(user_id=current_user.id).order_by(
            OrderHistory.created_at.desc()
        ).all()
        
        for order in orders:
            try:
                order.items_json = json.loads(order.items) if order.items else []
            except:
                order.items_json = []
                
        return render_template('orders.html', orders=orders)
    except Exception as e:
        print(f"❌ Error loading orders: {e}")
        return render_template('orders.html', orders=[])

@app.route('/api/process_order', methods=['POST'])
def process_order():
    try:
        user_id = current_user.id if current_user.is_authenticated else session.get('guest_user_id')
        
        if not user_id:
            return jsonify({'success': False, 'message': 'User not found'})
        
        cart = Cart.query.filter_by(user_id=user_id).first()
        if not cart:
            return jsonify({'success': False, 'message': 'Cart is empty'})
            
        cart_items = CartItem.query.filter_by(cart_id=cart.id).all()
        if not cart_items:
            return jsonify({'success': False, 'message': 'Cart is empty'})
        
        total_amount = sum(item.food_item.price * item.quantity for item in cart_items)
        delivery_fee = 2.99 if total_amount < 25 else 0
        total_amount += delivery_fee
        
        import random
        order_id = f"ORD{random.randint(10000, 99999)}"
        
        items_data = []
        for item in cart_items:
            items_data.append({
                'name': item.food_item.name,
                'quantity': item.quantity,
                'price': float(item.food_item.price)
            })
        
        if current_user.is_authenticated:
            order_history = OrderHistory(
                user_id=user_id,
                order_id=order_id,
                items=json.dumps(items_data),
                total_amount=total_amount,
                status='confirmed',
                delivery_fee=delivery_fee
            )
            db.session.add(order_history)
        
        for item in cart_items:
            item.food_item.popularity_score = (item.food_item.popularity_score or 0) + item.quantity
        
        for item in cart_items:
            db.session.delete(item)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Order placed successfully!',
            'order_id': order_id,
            'total_amount': total_amount
        })
        
    except Exception as e:
        print(f"❌ Error processing order: {e}")
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error processing order: {str(e)}'})

# ========== AI FEATURES ==========
@app.route('/api/ai-recommendations')
@login_required
def ai_recommendations():
    try:
        user_orders = OrderHistory.query.filter_by(user_id=current_user.id).all()
        
        if user_orders:
            ordered_categories = set()
            for order in user_orders:
                items_data = json.loads(order.items)
                for item_data in items_data:
                    item = FoodItem.query.filter_by(name=item_data['name']).first()
                    if item:
                        ordered_categories.add(item.category)
            
            recommended_items = FoodItem.query.filter(
                FoodItem.category.in_(list(ordered_categories))
            ).order_by(FoodItem.popularity_score.desc()).limit(4).all()
        else:
            recommended_items = FoodItem.query.order_by(FoodItem.popularity_score.desc()).limit(4).all()
        
        recommendations = [{
            'id': item.id,
            'name': item.name,
            'description': item.description,
            'price': item.price,
            'image_url': item.image_url,
            'category': item.category,
            'reason': 'Popular choice' if not user_orders else 'Based on your preferences'
        } for item in recommended_items]
        
        return jsonify({
            'success': True,
            'recommendations': recommendations,
            'is_personalized': len(user_orders) > 0
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/advanced-chat', methods=['POST'])
def advanced_chat():
    try:
        user_message = request.json.get('message', '').strip()
        user_id = current_user.id if current_user.is_authenticated else session.get('guest_user_id')
        
        if not user_message:
            return jsonify({'response': 'Please type a message!'})
        
        bot_response = chatbot.process_advanced_message(user_id, user_message)
        
        return jsonify({
            'response': bot_response,
            'is_ai_powered': True,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'response': 'I encountered an error. Please try again!', 'error': str(e)})

@app.route('/api/smart-search')
def smart_search():
    query = request.args.get('q', '').lower()
    category = request.args.get('category', 'all')
    
    try:
        base_query = FoodItem.query.filter_by(is_available=True)
        
        if query:
            base_query = base_query.filter(
                db.or_(
                    FoodItem.name.ilike(f'%{query}%'),
                    FoodItem.description.ilike(f'%{query}%'),
                    FoodItem.category.ilike(f'%{query}%')
                )
            )
        
        if category != 'all':
            base_query = base_query.filter_by(category=category)
        
        items = base_query.all()
        
        results = []
        for item in items:
            avg_rating = db.session.query(db.func.avg(Review.rating)).filter(
                Review.food_item_id == item.id
            ).scalar() or 0
            
            results.append({
                'id': item.id,
                'name': item.name,
                'description': item.description,
                'price': item.price,
                'category': item.category,
                'image_url': item.image_url,
                'avg_rating': round(float(avg_rating), 1),
                'review_count': Review.query.filter_by(food_item_id=item.id).count()
            })
        
        return jsonify({
            'success': True,
            'results': results,
            'total': len(results)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# ========== ADMIN ROUTES ==========
@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Access denied! Admin only.', 'error')
        return redirect(url_for('index'))
    
    menu_items = FoodItem.query.all()
    users = User.query.all()
    
    total_orders = OrderHistory.query.count()
    total_revenue = db.session.query(db.func.sum(OrderHistory.total_amount)).scalar() or 0
    
    return render_template('admin.html', 
                         menu_items=menu_items, 
                         users=users,
                         total_orders=total_orders,
                         total_revenue=total_revenue)

@app.route('/admin/add_item', methods=['POST'])
@login_required
def add_menu_item():
    if not current_user.is_admin:
        return jsonify({'success': False, 'message': 'Access denied!'})
    
    try:
        name = request.json.get('name')
        description = request.json.get('description')
        price = float(request.json.get('price'))
        category = request.json.get('category')
        image_url = request.json.get('image_url')
        
        if not all([name, description, price, category, image_url]):
            return jsonify({'success': False, 'message': 'All fields are required!'})
        
        if FoodItem.query.filter_by(name=name).first():
            return jsonify({'success': False, 'message': 'Item already exists!'})
        
        item = FoodItem(
            name=name,
            description=description,
            price=price,
            category=category,
            image_url=image_url,
            created_by=current_user.id
        )
        db.session.add(item)
        db.session.commit()
        
        chatbot.load_menu_items()
        
        return jsonify({'success': True, 'message': 'Item added successfully!'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/admin/delete_item/<int:item_id>', methods=['DELETE'])
@login_required
def delete_menu_item(item_id):
    if not current_user.is_admin:
        return jsonify({'success': False, 'message': 'Access denied!'})
    
    try:
        item = FoodItem.query.get_or_404(item_id)
        db.session.delete(item)
        db.session.commit()
        
        chatbot.load_menu_items()
        
        return jsonify({'success': True, 'message': 'Item deleted successfully!'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

# ========== ANALYTICS ==========
@app.route('/analytics')
@login_required
def analytics_dashboard():
    if not current_user.is_admin:
        flash('Admin access required!', 'error')
        return redirect(url_for('index'))
    
    total_orders = OrderHistory.query.count()
    today_orders = OrderHistory.query.filter(
        db.func.date(OrderHistory.created_at) == db.func.date(datetime.utcnow())
    ).count()
    
    total_revenue = db.session.query(db.func.sum(OrderHistory.total_amount)).scalar() or 0
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    
    popular_items = db.session.query(
        FoodItem, db.func.count(CartItem.id).label('order_count')
    ).join(CartItem).group_by(FoodItem.id).order_by(
        db.func.count(CartItem.id).desc()
    ).limit(5).all()
    
    repeat_customers = db.session.query(OrderHistory.user_id).group_by(
        OrderHistory.user_id
    ).having(db.func.count(OrderHistory.id) > 1).count()
    
    return render_template('analytics.html',
                         total_orders=total_orders,
                         today_orders=today_orders,
                         total_revenue=total_revenue,
                         avg_order_value=avg_order_value,
                         popular_items=popular_items,
                         repeat_customers=repeat_customers)

# ========== REVIEW SYSTEM ==========
@app.route('/api/review/<int:item_id>', methods=['POST'])
@login_required
def add_review(item_id):
    try:
        rating = request.json.get('rating')
        comment = request.json.get('comment', '')
        
        if not rating or int(rating) < 1 or int(rating) > 5:
            return jsonify({'success': False, 'message': 'Please provide a valid rating (1-5)'})
        
        existing_review = Review.query.filter_by(
            user_id=current_user.id,
            food_item_id=item_id
        ).first()
        
        if existing_review:
            existing_review.rating = rating
            existing_review.comment = comment
            existing_review.created_at = datetime.utcnow()
        else:
            review = Review(
                user_id=current_user.id,
                food_item_id=item_id,
                rating=rating,
                comment=comment
            )
            db.session.add(review)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Review submitted successfully!'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/api/reviews/<int:item_id>')
def get_reviews(item_id):
    try:
        reviews = Review.query.filter_by(food_item_id=item_id).order_by(
            Review.created_at.desc()
        ).all()
        
        review_data = []
        for review in reviews:
            review_data.append({
                'id': review.id,
                'user_name': review.user.username,
                'rating': review.rating,
                'comment': review.comment,
                'created_at': review.created_at.strftime('%B %d, %Y'),
                'user_initials': review.user.username[:2].upper()
            })
        
        avg_rating = db.session.query(db.func.avg(Review.rating)).filter(
            Review.food_item_id == item_id
        ).scalar() or 0
        
        return jsonify({
            'success': True,
            'reviews': review_data,
            'average_rating': round(float(avg_rating), 1),
            'total_reviews': len(reviews)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


# ========== PROFILE ROUTES ==========
@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@app.route('/api/profile', methods=['PUT'])
@login_required
def update_profile():
    try:
        data = request.json
        user = current_user
        
        # Update phone number
        if 'phone' in data:
            # In a real app, you would update the user's phone field
            pass
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Profile updated successfully'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ========== ADDRESS ROUTES ==========
@app.route('/api/addresses', methods=['GET', 'POST'])
@login_required
def user_addresses():
    if request.method == 'GET':
        addresses = UserAddress.query.filter_by(user_id=current_user.id).order_by(
            UserAddress.is_default.desc(), UserAddress.created_at.desc()
        ).all()
        
        addresses_data = []
        for address in addresses:
            addresses_data.append({
                'id': address.id,
                'label': address.label,
                'address_line1': address.address_line1,
                'address_line2': address.address_line2,
                'city': address.city,
                'state': address.state,
                'zip_code': address.zip_code,
                'country': address.country,
                'contact_number': address.contact_number,
                'is_default': address.is_default,
                'created_at': address.created_at.strftime('%Y-%m-%d')
            })
        
        return jsonify({'success': True, 'addresses': addresses_data})
    
    elif request.method == 'POST':
        try:
            data = request.json
            
            # If setting as default, unset other defaults
            if data.get('is_default'):
                UserAddress.query.filter_by(user_id=current_user.id, is_default=True).update({'is_default': False})
            
            address = UserAddress(
                user_id=current_user.id,
                label=data['label'],
                address_line1=data['address_line1'],
                address_line2=data.get('address_line2', ''),
                city=data['city'],
                state=data['state'],
                zip_code=data['zip_code'],
                country=data.get('country', 'India'),
                contact_number=data['contact_number'],
                is_default=data.get('is_default', False)
            )
            
            db.session.add(address)
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Address added successfully', 'address_id': address.id})
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)})

@app.route('/api/addresses/<int:address_id>', methods=['PUT', 'DELETE'])
@login_required
def manage_address(address_id):
    address = UserAddress.query.filter_by(id=address_id, user_id=current_user.id).first()
    
    if not address:
        return jsonify({'success': False, 'message': 'Address not found'}), 404
    
    if request.method == 'PUT':
        try:
            data = request.json
            
            # If setting as default, unset other defaults
            if data.get('is_default'):
                UserAddress.query.filter_by(user_id=current_user.id, is_default=True).update({'is_default': False})
            
            address.label = data.get('label', address.label)
            address.address_line1 = data.get('address_line1', address.address_line1)
            address.address_line2 = data.get('address_line2', address.address_line2)
            address.city = data.get('city', address.city)
            address.state = data.get('state', address.state)
            address.zip_code = data.get('zip_code', address.zip_code)
            address.contact_number = data.get('contact_number', address.contact_number)
            address.is_default = data.get('is_default', address.is_default)
            
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Address updated successfully'})
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)})
    
    elif request.method == 'DELETE':
        try:
            db.session.delete(address)
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Address deleted successfully'})
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)})

# ========== PASSWORD CHANGE ROUTE ==========
@app.route('/api/change-password', methods=['POST'])
@login_required
def change_password():
    try:
        data = request.json
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        if not current_user.check_password(current_password):
            return jsonify({'success': False, 'message': 'Current password is incorrect'})
        
        current_user.set_password(new_password)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Password changed successfully'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ========== PREFERENCES ROUTES ==========
@app.route('/api/preferences', methods=['GET', 'PUT'])
@login_required
def user_preferences():
    if request.method == 'GET':
        preferences = UserPreference.query.filter_by(user_id=current_user.id).first()
        
        if not preferences:
            preferences = UserPreference(user_id=current_user.id)
            db.session.add(preferences)
            db.session.commit()
        
        return jsonify({
            'success': True,
            'preferences': {
                'email_notifications': preferences.email_notifications,
                'sms_notifications': preferences.sms_notifications,
                'vegetarian_first': preferences.vegetarian_first,
                'default_address_id': preferences.default_address_id
            }
        })
    
    elif request.method == 'PUT':
        try:
            data = request.json
            preferences = UserPreference.query.filter_by(user_id=current_user.id).first()
            
            if not preferences:
                preferences = UserPreference(user_id=current_user.id)
                db.session.add(preferences)
            
            preferences.email_notifications = data.get('email_notifications', preferences.email_notifications)
            preferences.sms_notifications = data.get('sms_notifications', preferences.sms_notifications)
            preferences.vegetarian_first = data.get('vegetarian_first', preferences.vegetarian_first)
            preferences.default_address_id = data.get('default_address_id', preferences.default_address_id)
            preferences.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Preferences updated successfully'})
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)})

# ========== OTP SYSTEM ROUTES ==========
def generate_otp(length=6):
    return ''.join(secrets.choice(string.digits) for _ in range(length))

@app.route('/api/send-otp', methods=['POST'])
def send_otp():
    try:
        data = request.json
        email = data.get('email')
        purpose = data.get('purpose', 'registration')
        
        if not email:
            return jsonify({'success': False, 'message': 'Email is required'})
        
        # Generate OTP
        otp_code = generate_otp()
        
        # Delete existing OTPs for this email and purpose
        OTP.query.filter_by(email=email, purpose=purpose, is_used=False).delete()
        
        # Create new OTP
        otp = OTP(
            email=email,
            otp_code=otp_code,
            purpose=purpose,
            expires_at=datetime.utcnow() + timedelta(minutes=10)
        )
        
        db.session.add(otp)
        db.session.commit()
        
        # Send OTP via email
        email_sent = send_otp_email(email, otp_code, purpose)
        
        if email_sent:
            response = {
                'success': True,
                'message': 'OTP sent to your email successfully'
            }
            
            # For development/testing, include OTP in debug mode
            if app.debug:
                response['otp'] = otp_code
                print(f"📧 DEBUG OTP for {email}: {otp_code}")
            
            return jsonify(response)
        else:
            # Rollback OTP creation if email failed
            db.session.rollback()
            return jsonify({'success': False, 'message': 'Failed to send OTP email'})
        
    except Exception as e:
        print(f"❌ Error in send_otp: {e}")
        return jsonify({'success': False, 'message': str(e)})
@app.route('/api/verify-otp', methods=['POST'])
def verify_otp():
    try:
        data = request.json
        email = data.get('email')
        otp_code = data.get('otp')
        purpose = data.get('purpose', 'registration')
        
        if not email or not otp_code:
            return jsonify({'success': False, 'message': 'Email and OTP are required'})
        
        # Find valid OTP
        otp = OTP.query.filter_by(
            email=email,
            otp_code=otp_code,
            purpose=purpose,
            is_used=False
        ).first()
        
        if not otp:
            return jsonify({'success': False, 'message': 'Invalid OTP'})
        
        if otp.expires_at < datetime.utcnow():
            return jsonify({'success': False, 'message': 'OTP has expired'})
        
        # Mark OTP as used
        otp.is_used = True
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'OTP verified successfully'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})
    

# ========== ENHANCED PAYMENT ROUTES ==========
@app.route('/api/payment-methods', methods=['GET'])
@login_required
def get_payment_methods():
    # In a real app, you would fetch saved payment methods from a payment processor
    return jsonify({
        'success': True,
        'payment_methods': [
            {
                'id': 'card_1',
                'type': 'card',
                'last4': '4242',
                'brand': 'visa',
                'exp_month': 12,
                'exp_year': 2025,
                'is_default': True
            }
        ]
    })

@app.route('/api/create-payment-intent', methods=['POST'])
@login_required
def create_payment_intent():
    try:
        data = request.json
        amount = data.get('amount')
        currency = data.get('currency', 'usd')
        
        if not amount:
            return jsonify({'success': False, 'message': 'Amount is required'})
        
        # In a real app, you would integrate with Stripe/PayPal
        # For demo, we'll return a mock payment intent
        payment_intent = {
            'id': f'pi_{secrets.token_hex(16)}',
            'client_secret': f'pi_{secrets.token_hex(32)}_secret_{secrets.token_hex(16)}',
            'amount': amount,
            'currency': currency,
            'status': 'requires_payment_method'
        }
        
        return jsonify({
            'success': True,
            'payment_intent': payment_intent
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# Update the order processing to include address
@app.route('/api/process_order_with_address', methods=['POST'])
@login_required
def process_order_with_address():
    try:
        data = request.json
        address_id = data.get('address_id')
        
        if not address_id:
            return jsonify({'success': False, 'message': 'Please select a delivery address'})
        
        # Verify address belongs to user
        address = UserAddress.query.filter_by(id=address_id, user_id=current_user.id).first()
        if not address:
            return jsonify({'success': False, 'message': 'Invalid address'})
        
        # Get cart and process order (existing logic)
        cart = Cart.query.filter_by(user_id=current_user.id).first()
        if not cart:
            return jsonify({'success': False, 'message': 'Cart is empty'})
            
        cart_items = CartItem.query.filter_by(cart_id=cart.id).all()
        if not cart_items:
            return jsonify({'success': False, 'message': 'Cart is empty'})
        
        total_amount = sum(item.food_item.price * item.quantity for item in cart_items)
        delivery_fee = 2.99 if total_amount < 25 else 0
        total_amount += delivery_fee
        
        order_id = f"ORD{random.randint(10000, 99999)}"
        
        items_data = []
        for item in cart_items:
            items_data.append({
                'name': item.food_item.name,
                'quantity': item.quantity,
                'price': float(item.food_item.price)
            })
        
        order_history = OrderHistory(
            user_id=current_user.id,
            order_id=order_id,
            items=json.dumps(items_data),
            total_amount=total_amount,
            status='confirmed',
            delivery_fee=delivery_fee,
            # Add address info to order
            delivery_address=json.dumps({
                'label': address.label,
                'address_line1': address.address_line1,
                'address_line2': address.address_line2,
                'city': address.city,
                'state': address.state,
                'zip_code': address.zip_code,
                'contact_number': address.contact_number
            })
        )
        db.session.add(order_history)
        
        for item in cart_items:
            item.food_item.popularity_score = (item.food_item.popularity_score or 0) + item.quantity
        
        for item in cart_items:
            db.session.delete(item)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Order placed successfully!',
            'order_id': order_id,
            'total_amount': total_amount,
            'delivery_address': {
                'label': address.label,
                'address': f"{address.address_line1}, {address.city}, {address.state}"
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error processing order: {str(e)}'})




if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        init_advanced_data()
    app.run(debug=True, port=5000)