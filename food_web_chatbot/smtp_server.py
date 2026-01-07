import asyncio
from aiosmtpd.controller import Controller

class CustomHandler:
    async def handle_DATA(self, server, session, envelope):
        print("=" * 50)
        print("📧 NEW EMAIL RECEIVED")
        print("=" * 50)
        print(f"From: {envelope.mail_from}")
        print(f"To: {envelope.rcpt_tos}")
        print(f"Data:\n{envelope.content.decode('utf8', errors='replace')}")
        print("=" * 50)
        return '250 Message accepted for delivery'

if __name__ == '__main__':
    handler = CustomHandler()
    controller = Controller(handler, hostname='localhost', port=1025)
    controller.start()
    print("✅ SMTP Server running on localhost:1025")
    print("📧 All emails will be displayed here")
    print("Press Ctrl+C to stop")
    
    try:
        asyncio.get_event_loop().run_forever()
    except KeyboardInterrupt:
        controller.stop()