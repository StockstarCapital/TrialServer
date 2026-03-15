"""
Simple Brevo Email Test (No Django Required)
Tests OTP email sending using Brevo API directly
"""

import os
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException
import random
import string


def generate_test_otp(length=6):
    """Generate a test OTP code"""
    return ''.join(random.choices(string.digits, k=length))


def test_brevo_email():
    """Test sending OTP email via Brevo"""

    print("=" * 70)
    print("BREVO EMAIL OTP TEST (Standalone)")
    print("=" * 70)

    # Get Brevo configuration from environment (injected by Doppler)
    brevo_api_key = os.getenv('BREVO_API_KEY')
    brevo_sender_email = os.getenv('BREVO_SENDER_EMAIL')
    brevo_sender_name = os.getenv('BREVO_SENDER_NAME')
    otp_expiry_minutes = os.getenv('OTP_EXPIRY_MINUTES', '10')

    # Test configuration
    recipient_email = "jayytsali@gmail.com"
    test_otp = generate_test_otp()
    user_name = "Test User"

    print(f"\n📧 Test Details:")
    print(f"   Recipient: {recipient_email}")
    print(f"   OTP Code: {test_otp}")
    print(f"   User Name: {user_name}")

    print(f"\n🔧 Brevo Configuration:")
    print(f"   API Key: {'✓ Set (' + brevo_api_key[:20] + '...)' if brevo_api_key else '✗ Not Set'}")
    print(f"   Sender Email: {brevo_sender_email or '✗ Not Set'}")
    print(f"   Sender Name: {brevo_sender_name or '✗ Not Set'}")
    print(f"   OTP Expiry: {otp_expiry_minutes} minutes")

    if not brevo_api_key:
        print("\n❌ ERROR: BREVO_API_KEY is not set!")
        print("   Make sure you're running with: doppler run -- python test_brevo_simple.py")
        return False

    # Configure Brevo API
    configuration = sib_api_v3_sdk.Configuration()
    configuration.api_key['api-key'] = brevo_api_key
    api_instance = sib_api_v3_sdk.TransactionalEmailsApi(
        sib_api_v3_sdk.ApiClient(configuration)
    )

    # Create email content
    subject = "Verify Your StockstarCapital Account - TEST"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                color: #333;
            }}
            .container {{
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f9f9f9;
            }}
            .header {{
                background-color: #2c3e50;
                color: white;
                padding: 20px;
                text-align: center;
                border-radius: 5px 5px 0 0;
            }}
            .content {{
                background-color: white;
                padding: 30px;
                border-radius: 0 0 5px 5px;
            }}
            .otp-box {{
                background-color: #ecf0f1;
                border: 2px dashed #3498db;
                padding: 20px;
                text-align: center;
                font-size: 32px;
                font-weight: bold;
                letter-spacing: 8px;
                color: #2c3e50;
                margin: 20px 0;
                border-radius: 5px;
            }}
            .warning {{
                background-color: #fff3cd;
                border-left: 4px solid #ffc107;
                padding: 12px;
                margin: 20px 0;
            }}
            .test-badge {{
                background-color: #e74c3c;
                color: white;
                padding: 10px;
                text-align: center;
                font-weight: bold;
                margin-bottom: 20px;
                border-radius: 5px;
            }}
            .footer {{
                text-align: center;
                color: #7f8c8d;
                font-size: 12px;
                margin-top: 20px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="test-badge">
                🧪 THIS IS A TEST EMAIL - BREVO INTEGRATION TEST
            </div>
            <div class="header">
                <h1>StockstarCapital</h1>
            </div>
            <div class="content">
                <h2>Hello {user_name},</h2>
                <p>This is a <strong>test email</strong> to verify that your Brevo email integration is working correctly.</p>
                <p>Below is your test OTP code:</p>

                <div class="otp-box">
                    {test_otp}
                </div>

                <div class="warning">
                    <strong>⚠️ Test Configuration:</strong>
                    <ul style="margin: 5px 0;">
                        <li>This OTP is valid for {otp_expiry_minutes} minutes</li>
                        <li>Sender: {brevo_sender_name} &lt;{brevo_sender_email}&gt;</li>
                        <li>This is a TEST - no action required</li>
                    </ul>
                </div>

                <p>If you received this email, your Brevo integration is working perfectly! ✅</p>

                <p>Best regards,<br>
                <strong>The StockstarCapital Team</strong></p>
            </div>
            <div class="footer">
                <p>This is an automated test email from StockstarCapital Backend</p>
                <p>&copy; 2024 StockstarCapital. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """

    # Prepare email
    send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
        to=[{"email": recipient_email, "name": user_name}],
        sender={
            "email": brevo_sender_email,
            "name": brevo_sender_name
        },
        subject=subject,
        html_content=html_content
    )

    # Send email
    print(f"\n📤 Sending test OTP email via Brevo API...")
    try:
        api_response = api_instance.send_transac_email(send_smtp_email)

        print(f"\n✅ SUCCESS! OTP email sent successfully!")
        print(f"   Message ID: {api_response.message_id}")
        print(f"\n📬 Check the inbox of: {recipient_email}")
        print(f"   Subject: '{subject}'")
        print(f"   OTP Code in email: {test_otp}")
        print(f"   From: {brevo_sender_name} <{brevo_sender_email}>")
        print(f"\n💡 Tips:")
        print(f"   - Check spam/junk folder if not in inbox")
        print(f"   - Email may take 1-2 minutes to arrive")
        print(f"   - Look for the red 'TEST EMAIL' badge at the top")
        return True

    except ApiException as e:
        print(f"\n❌ FAILED: Brevo API Error!")
        print(f"   Error: {str(e)}")
        if "401" in str(e):
            print(f"   → Invalid API Key. Check your BREVO_API_KEY")
        elif "400" in str(e):
            print(f"   → Bad request. Check sender email is verified in Brevo")
        return False

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        print("\n" + "=" * 70)


if __name__ == "__main__":
    import sys
    success = test_brevo_email()
    sys.exit(0 if success else 1)
