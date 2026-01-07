from flask import Blueprint, jsonify, render_template
from models import db, Cart, CartItem, FoodItem, User
from datetime import datetime, timedelta
from flask_login import login_required, current_user
import random

order_bp = Blueprint('order', __name__)

class OrderStatus:
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class OrderTracking:
    def __init__(self, db):
        self.db = db
        self.orders = {}
    
    def create_order(self, cart_id, user_id):
        order_id = f"ORD{random.randint(10000, 99999)}"
        order = {
            'id': order_id,
            'cart_id': cart_id,
            'user_id': user_id,
            'status': OrderStatus.PENDING,
            'created_at': datetime.utcnow(),
            'estimated_delivery': datetime.utcnow() + timedelta(minutes=45),
            'status_updates': [
                {
                    'status': OrderStatus.PENDING,
                    'timestamp': datetime.utcnow(),
                    'message': 'Order received'
                }
            ]
        }
        self.orders[order_id] = order
        return order_id
    
    def update_order_status(self, order_id, status, message=None):
        if order_id in self.orders:
            order = self.orders[order_id]
            order['status'] = status
            status_update = {
                'status': status,
                'timestamp': datetime.utcnow(),
                'message': message or self.get_status_message(status)
            }
            order['status_updates'].append(status_update)
            return True
        return False
    
    def get_status_message(self, status):
        messages = {
            OrderStatus.PENDING: "We've received your order",
            OrderStatus.CONFIRMED: "Restaurant has confirmed your order",
            OrderStatus.PREPARING: "Chef is preparing your food",
            OrderStatus.OUT_FOR_DELIVERY: "Your food is on the way!",
            OrderStatus.DELIVERED: "Order delivered! Enjoy your meal!",
            OrderStatus.CANCELLED: "Order has been cancelled"
        }
        return messages.get(status, "Order status updated")
    
    def get_order(self, order_id):
        return self.orders.get(order_id)
    
    def get_user_orders(self, user_id):
        return [order for order in self.orders.values() if order['user_id'] == user_id]

# Initialize order tracking
order_tracker = OrderTracking(db)

@order_bp.route('/track/<order_id>')
@login_required
def track_order(order_id):
    order = order_tracker.get_order(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    return jsonify({
        'order': order,
        'progress': get_order_progress(order['status'])
    })

def get_order_progress(status):
    status_order = [OrderStatus.PENDING, OrderStatus.CONFIRMED, 
                   OrderStatus.PREPARING, OrderStatus.OUT_FOR_DELIVERY, 
                   OrderStatus.DELIVERED]
    current_index = status_order.index(status) if status in status_order else 0
    return {
        'current_step': current_index,
        'total_steps': len(status_order),
        'percentage': (current_index / (len(status_order) - 1)) * 100
    }