import re
import random
from models import FoodItem, Cart, CartItem, db
from datetime import datetime

class AdvancedFoodChatbot:
    def __init__(self, db):
        self.db = db
        self.menu_items = {}
        self.conversation_context = {}
        
        # Enhanced food attributes for better understanding
        self.food_attributes = {
            'vegetarian': ['vegetarian', 'veg', 'plant-based', 'meat-free'],
            'spicy': ['spicy', 'hot', 'chili', 'pepper', 'spice'],
            'healthy': ['healthy', 'light', 'fresh', 'nutritious'],
            'sweet': ['sweet', 'dessert', 'sugar', 'chocolate'],
            'beverage': ['drink', 'beverage', 'juice', 'soda', 'coffee'],
            'main': ['main', 'entree', 'meal', 'dinner'],
            'quick': ['quick', 'fast', 'ready', 'instant']
        }
        
        # Advanced item synonyms
        self.item_synonyms = {
            'pizza': ['pizza', 'pizzas', 'pie'],
            'burger': ['burger', 'burgers', 'hamburger'],
            'pasta': ['pasta', 'spaghetti', 'noodles'],
            'sushi': ['sushi', 'rolls', 'maki'],
            'salad': ['salad', 'greens', 'bowl'],
            'coffee': ['coffee', 'brew', 'latte', 'cappuccino']
        }
        
        # AI Responses
        self.ai_responses = {
            'greeting': [
                "Hello! I'm your AI food assistant! 🤖 I can help you order food, suggest meals, track orders, and much more!",
                "Hi there! I'm FoodBot AI - ready to help you discover delicious food and manage your orders!",
                "Welcome! I'm an AI-powered food assistant. I can recommend dishes, take orders, and answer your questions!"
            ],
            'recommendation': [
                "Based on your preferences, I'd recommend {items}. These are popular and highly rated!",
                "You might enjoy {items}! They're customer favorites with great reviews.",
                "I suggest trying {items}. They match what you're looking for and are quite delicious!"
            ],
            'help': [
                "I can help you: 🍕 Order food 📊 Track orders ⭐ Give recommendations 🔍 Search menu 🛒 Manage cart",
                "Here's what I can do: - Take food orders - Show menu items - Track your orders - Suggest dishes - Manage your cart - Answer questions"
            ]
        }

    def load_menu_items(self):
        try:
            items = FoodItem.query.filter_by(is_available=True).all()
            self.menu_items = {item.name.lower(): item for item in items}
            print(f"✅ Loaded {len(self.menu_items)} menu items")
        except Exception as e:
            print(f"❌ Error loading menu: {e}")
            self.menu_items = {}

    def understand_intent(self, text):
        text_lower = text.lower()
        
        # CHECK CART FIRST - VERY IMPORTANT!
        cart_phrases = ['cart', 'my cart', 'shopping cart', 'show cart', 'what\'s in my cart', 'view cart', 'see cart']
        if any(phrase in text_lower for phrase in cart_phrases):
            return 'show_cart'
        
        # Then check other intents
        if any(word in text_lower for word in ['hello', 'hi', 'hey', 'greetings']):
            return 'greeting'
        elif any(word in text_lower for word in ['recommend', 'suggest', 'what should', 'idea']):
            return 'recommendation'
        elif any(word in text_lower for word in ['track', 'status', 'where is', 'order status']):
            return 'track_order'
        elif any(word in text_lower for word in ['help', 'what can you', 'how to']):
            return 'help'
        elif any(word in text_lower for word in ['show', 'menu', 'list', 'what do you have']):
            return 'show_menu'
        elif any(word in text_lower for word in ['add', 'order', 'get', 'want', 'i\'d like']):
            return 'add_to_cart'
        elif any(word in text_lower for word in ['remove', 'delete']):
            return 'remove_from_cart'
        elif any(word in text_lower for word in ['thank', 'thanks']):
            return 'thanks'
        else:
            return 'unknown'

    def process_advanced_message(self, user_id, message):
        try:
            intent = self.understand_intent(message)
            # ADD THIS LINE TO DEBUG:
            print(f"🔍 DEBUG: Message='{message}', Detected Intent='{intent}', User ID={user_id}")
            
            if intent == 'greeting':
                return random.choice(self.ai_responses['greeting'])
            elif intent == 'recommendation':
                return self.get_ai_recommendations(message)
            elif intent == 'track_order':
                return self.track_order(user_id)
            elif intent == 'help':
                return random.choice(self.ai_responses['help'])
            elif intent == 'show_menu':
                return self.show_smart_menu(message)
            elif intent == 'add_to_cart':
                return self.add_to_cart(user_id, message)
            elif intent == 'remove_from_cart':
                return self.remove_from_cart(user_id, message)
            elif intent == 'show_cart':
                return self.show_cart(user_id)
            elif intent == 'thanks':
                return "You're welcome! 😊 Is there anything else I can help you with?"
            else:
                return "I'm not sure I understand. Try asking me to 'show menu', 'recommend food', 'track order', or 'help'!"
                    
        except Exception as e:
            print(f"❌ Chatbot error: {e}")
            return "I'm having trouble right now. Please try again!"

    def get_ai_recommendations(self, message):
        # Simple AI recommendation based on message content
        message_lower = message.lower()
        recommendations = []
        
        # Check for dietary preferences
        if any(word in message_lower for word in ['vegetarian', 'veg']):
            recommendations.extend(self.get_items_by_attribute('vegetarian'))
        
        if any(word in message_lower for word in ['spicy', 'hot']):
            recommendations.extend(self.get_items_by_attribute('spicy'))
        
        if any(word in message_lower for word in ['healthy', 'light']):
            recommendations.extend(self.get_items_by_attribute('healthy'))
        
        if any(word in message_lower for word in ['sweet', 'dessert']):
            recommendations.extend(self.get_items_by_attribute('sweet'))
        
        # If no specific preference, recommend popular items
        if not recommendations:
            recommendations = list(self.menu_items.keys())[:3]
        
        if recommendations:
            items_text = ", ".join([item.replace('-', ' ').title() for item in recommendations[:3]])
            return random.choice(self.ai_responses['recommendation']).format(items=items_text)
        else:
            return "I'd recommend trying our Pizza, Burger, or Pasta - they're customer favorites! 🍕"

    def get_items_by_attribute(self, attribute):
        matching_items = []
        for item_name, item in self.menu_items.items():
            if attribute == 'vegetarian' and any(word in item_name for word in ['pizza', 'pasta', 'salad']):
                matching_items.append(item_name)
            elif attribute == 'spicy' and any(word in item_name for word in ['burger', 'pizza']):
                matching_items.append(item_name)
            elif attribute == 'healthy' and any(word in item_name for word in ['salad', 'sushi']):
                matching_items.append(item_name)
            elif attribute == 'sweet' and any(word in item_name for word in ['cake', 'ice']):
                matching_items.append(item_name)
        return matching_items

    def show_smart_menu(self, message):
        message_lower = message.lower()
        
        # Check if user wants specific category
        if any(word in message_lower for word in ['dessert', 'sweet']):
            items = [name for name in self.menu_items.keys() if any(word in name for word in ['cake', 'ice'])]
            category = "desserts"
        elif any(word in message_lower for word in ['drink', 'beverage']):
            items = [name for name in self.menu_items.keys() if any(word in name for word in ['coke', 'coffee'])]
            category = "beverages"
        else:
            items = list(self.menu_items.keys())
            category = "complete"
        
        if not items:
            return "No items found in that category. Here's our full menu:\n\n" + self.format_menu(list(self.menu_items.keys()))
        
        return f"Here are our {category}:\n\n" + self.format_menu(items[:8])

    def format_menu(self, items):
        response = ""
        for item_name in items:
            if item_name in self.menu_items:
                item = self.menu_items[item_name]
                display_name = item_name.replace('-', ' ').title()
                response += f"• **{display_name}** - ${item.price:.2f}\n"
        
        response += "\nSay 'add [item]' to order or ask for recommendations!"
        return response

    def track_order(self, user_id):
        # Simulate order tracking
        statuses = [
            "📦 Your order is being prepared in the kitchen!",
            "👨‍🍳 Chef is working on your order right now!",
            "🚗 Your order is out for delivery!",
            "✅ Your order has been delivered! Enjoy! 🎉"
        ]
        return random.choice(statuses)

    def add_to_cart(self, user_id, message):
        try:
            # Extract items from message
            items = self.extract_items_from_text(message)
            quantities = self.extract_quantities(message)
            
            if not items:
                return "What would you like to order? Try 'add pizza' or 'I want a burger'."
            
            # Get or create cart for user
            cart = Cart.query.filter_by(user_id=user_id).first()
            if not cart:
                cart = Cart(user_id=user_id)
                self.db.session.add(cart)
                self.db.session.commit()
            
            added_items = []
            for i, item_name in enumerate(items):
                if item_name in self.menu_items:
                    food_item = self.menu_items[item_name]
                    quantity = quantities[i] if i < len(quantities) else 1
                    
                    # Check if item already in cart
                    cart_item = CartItem.query.filter_by(
                        cart_id=cart.id, 
                        food_item_id=food_item.id
                    ).first()
                    
                    if cart_item:
                        # Update quantity if item already in cart
                        cart_item.quantity += quantity
                        added_items.append(f"{quantity} more {item_name.replace('-', ' ').title()}")
                    else:
                        # Add new item to cart
                        cart_item = CartItem(
                            cart_id=cart.id,
                            food_item_id=food_item.id,
                            quantity=quantity
                        )
                        self.db.session.add(cart_item)
                        added_items.append(f"{quantity} {item_name.replace('-', ' ').title()}")
            
            if added_items:
                self.db.session.commit()
                items_text = ", ".join(added_items)
                return f"Added to cart: {items_text}! 🛒\nSay 'show cart' to view your cart or 'checkout' to place order."
            else:
                return "I couldn't find those items in our menu. Try 'add pizza' or 'get burger'."
                
        except Exception as e:
            print(f"❌ Error adding to cart: {e}")
            self.db.session.rollback()
            return "Sorry, I encountered an error adding items to your cart. Please try again."

    def remove_from_cart(self, user_id, message):
        try:
            items = self.extract_items_from_text(message)
            
            if not items:
                return "What would you like to remove from your cart? Try 'remove pizza'."
            
            cart = Cart.query.filter_by(user_id=user_id).first()
            if not cart or not cart.items:
                return "Your cart is already empty!"
            
            removed_items = []
            for item_name in items:
                food_item = self.menu_items.get(item_name)
                if food_item:
                    cart_item = CartItem.query.filter_by(
                        cart_id=cart.id,
                        food_item_id=food_item.id
                    ).first()
                    
                    if cart_item:
                        self.db.session.delete(cart_item)
                        removed_items.append(item_name.replace('-', ' ').title())
            
            if removed_items:
                self.db.session.commit()
                items_text = ", ".join(removed_items)
                return f"Removed from cart: {items_text}."
            else:
                return "Those items weren't found in your cart."
                
        except Exception as e:
            print(f"❌ Error removing from cart: {e}")
            self.db.session.rollback()
            return "Sorry, I encountered an error removing items from your cart."

    def show_cart(self, user_id):
        try:
            # Get user's cart
            cart = Cart.query.filter_by(user_id=user_id).first()
            
            if not cart or not cart.items:
                return "Your cart is empty! 🛒 Try 'add pizza' to get started!"
            
            response = "**Your Cart:** 🛒\n\n"
            total = 0
            
            # Get all cart items with their food item details
            cart_items = CartItem.query.filter_by(cart_id=cart.id).all()
            
            for cart_item in cart_items:
                food_item = FoodItem.query.get(cart_item.food_item_id)
                if food_item:
                    item_total = food_item.price * cart_item.quantity
                    total += item_total
                    display_name = food_item.name.replace('-', ' ').title()
                    response += f"• {display_name} x{cart_item.quantity} - ${item_total:.2f}\n"
            
            response += f"\n**Total: ${total:.2f}**\n\n"
            response += "Say 'checkout' to place order or 'remove [item]' to remove items."
            
            return response
            
        except Exception as e:
            print(f"❌ Error showing cart: {e}")
            return "Sorry, I couldn't access your cart right now."

    def extract_items_from_text(self, text):
        text_lower = text.lower()
        found_items = []
        
        # Direct menu item matching
        for item_name in self.menu_items.keys():
            if item_name in text_lower:
                found_items.append(item_name)
        
        # Synonym matching
        for actual_name, synonyms in self.item_synonyms.items():
            if actual_name not in found_items:
                for synonym in synonyms:
                    if synonym in text_lower:
                        found_items.append(actual_name)
                        break
        
        return list(set(found_items))

    def extract_quantities(self, text):
        text_lower = text.lower()
        quantities = []
        
        # Extract numbers
        numbers = re.findall(r'\b(\d+)\b', text_lower)
        for num in numbers:
            quantities.append(int(num))
        
        # Extract word numbers
        word_numbers = {
            'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
            'a': 1, 'an': 1, 'another': 1
        }
        
        for word, number in word_numbers.items():
            if word in text_lower:
                quantities.append(number)
        
        # If no quantities found, assume 1 for each item
        if not quantities:
            # Count how many items we found to assign quantities
            items = self.extract_items_from_text(text)
            quantities = [1] * len(items)
        
        return quantities