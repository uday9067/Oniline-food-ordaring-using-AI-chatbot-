#!/usr/bin/env python3
"""
Diagnostic script for FoodBot OTP issues - Fixed version
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_models():
    print("🔍 Checking models.py...")
    try:
        from models import db, OTP, UserAddress, UserPreference
        print("✅ All new models imported successfully")
        
        # Check OTP model structure
        print(f"   OTP columns: {[c.name for c in OTP.__table__.columns]}")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Other error: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_database():
    print("\n🔍 Checking database...")
    try:
        from app import app, db
        # IMPORTANT: Import OTP here inside the function
        from models import OTP
        
        with app.app_context():
            # Check if tables exist
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            print(f"📊 Existing tables: {tables}")
            
            # Try to query OTP table
            try:
                otp_count = db.session.query(OTP).count()
                print(f"✅ OTP table has {otp_count} records")
            except Exception as e:
                print(f"❌ Error querying OTP table: {e}")
                
        return True
    except Exception as e:
        print(f"❌ Database check error: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_routes():
    print("\n🔍 Checking OTP routes in app.py...")
    try:
        # Try different encodings
        encodings = ['utf-8', 'latin-1', 'cp1252']
        content = None
        
        for encoding in encodings:
            try:
                with open('app.py', 'r', encoding=encoding) as f:
                    content = f.read()
                print(f"✅ Successfully read app.py with {encoding} encoding")
                break
            except UnicodeDecodeError:
                continue
        
        if content is None:
            print("❌ Could not read app.py with any encoding")
            return False
            
        # Check for send-otp route
        if '@app.route(\'/api/send-otp\'' in content or "@app.route('/api/send-otp'" in content:
            print("✅ /api/send-otp route found")
        else:
            print("❌ /api/send-otp route not found")
            
        # Check for verify-otp route
        if '@app.route(\'/api/verify-otp\'' in content or "@app.route('/api/verify-otp'" in content:
            print("✅ /api/verify-otp route found")
        else:
            print("❌ /api/verify-otp route not found")
            
        # Check for generate_otp function
        if 'def generate_otp' in content:
            print("✅ generate_otp function found")
        else:
            print("❌ generate_otp function not found")
            
        # Check for OTP import
        if 'from models import' in content and 'OTP' in content:
            print("✅ OTP imported in app.py")
        else:
            print("❌ OTP not imported in app.py")
            
        return True
    except Exception as e:
        print(f"❌ Route check error: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_app_start():
    print("\n🔍 Checking if app starts...")
    try:
        from app import app
        print("✅ Flask app imported successfully")
        
        # Check config
        print(f"   Database URI: {app.config.get('SQLALCHEMY_DATABASE_URI')}")
        print(f"   Secret Key set: {'SECRET_KEY' in app.config}")
        
        return True
    except Exception as e:
        print(f"❌ Error importing app: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("🩺 FoodBot OTP System Diagnostic - Detailed")
    print("=" * 50)
    
    # Check if files exist
    required_files = ['models.py', 'app.py', 'reset_db.py']
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} exists ({os.path.getsize(file)} bytes)")
        else:
            print(f"❌ {file} missing")
    
    # Run checks
    check_models()
    check_database()
    check_routes()
    check_app_start()
    
    print("\n" + "=" * 50)
    print("📋 Immediate fixes to try:")
    print("1. Run: python -c \"import app; print('App imports OK')\"")
    print("2. Run: python reset_db.py")
    print("3. Run: python app.py")
    print("\nIf still having issues, please share:")
    print("   - The FULL error traceback")
    print("   - Your app.py file")
    print("   - What command you ran when error occurred")

if __name__ == '__main__':
    main()