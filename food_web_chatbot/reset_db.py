import os
from app import app, db

def reset_database():
    with app.app_context():
        print("🔄 Resetting database...")
        try:
            # Delete existing database
            if os.path.exists('website.db'):
                os.remove('website.db')
                print("✅ Old database removed")
            
            # Create new tables
            db.create_all()
            print("✅ New database created")
            
            print("🎉 Database reset complete! Run: python app.py")
            
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == '__main__':
    reset_database()