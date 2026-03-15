"""
Test Script for Brevo OTP Email Functionality
This script tests if OTP emails can be sent successfully using Brevo
"""

import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stockstar_backend.settings')
django.setup()

from stockstarauthversionone.utils import BrevoEmailService
import random
import string


def generate_test_otp(length=6):
    """Generate a test OTP code"""
    return ''.join(random.choices(string.digits, k=length))


def test_brevo_email():
    """Test sending OTP email via Brevo"""

    print("=" * 60)
    print("BREVO EMAIL OTP TEST")
    print("=" * 60)

    # Test configuration
    recipient_email = "jayytsali@gmail.com"
    test_otp = generate_test_otp()
    user_name = "Test User"

    print(f"\n📧 Test Details:")
    print(f"   Recipient: {recipient_email}")
    print(f"   OTP Code: {test_otp}")
    print(f"   User Name: {user_name}")

    # Check Brevo configuration
    from django.conf import settings
    print(f"\n🔧 Brevo Configuration:")
    print(f"   API Key: {'✓ Set' if settings.BREVO_API_KEY else '✗ Not Set'}")
    print(f"   Sender Email: {settings.BREVO_SENDER_EMAIL}")
    print(f"   Sender Name: {settings.BREVO_SENDER_NAME}")

    if not settings.BREVO_API_KEY:
        print("\n❌ ERROR: BREVO_API_KEY is not set!")
        print("   Make sure you're running with: doppler run -- python test_brevo_email.py")
        return False

    # Initialize email service
    print(f"\n📤 Initializing Brevo Email Service...")
    email_service = BrevoEmailService()

    # Send test email
    print(f"📨 Sending test OTP email...")
    try:
        result = email_service.send_otp_email(
            recipient_email=recipient_email,
            otp_code=test_otp,
            user_name=user_name
        )

        if result:
            print(f"\n✅ SUCCESS! OTP email sent successfully!")
            print(f"\n📬 Check the inbox of: {recipient_email}")
            print(f"   Subject: 'Verify Your StockstarCapital Account'")
            print(f"   OTP Code in email: {test_otp}")
            print(f"   From: {settings.BREVO_SENDER_NAME} <{settings.BREVO_SENDER_EMAIL}>")
            print(f"\n💡 Note: Check spam folder if not in inbox")
            return True
        else:
            print(f"\n❌ FAILED: Email sending failed!")
            print(f"   Check the error logs above for details")
            return False

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print(f"   Full error details:")
        import traceback
        traceback.print_exc()
        return False

    finally:
        print("\n" + "=" * 60)


if __name__ == "__main__":
    success = test_brevo_email()
    sys.exit(0 if success else 1)
