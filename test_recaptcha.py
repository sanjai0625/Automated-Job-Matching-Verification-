import os

# Test reCAPTCHA functionality
print("Testing reCAPTCHA integration...")

# Check if environment variables are set
recaptcha_enabled = os.environ.get('ENABLE_RECAPTCHA', '0') == '1'
site_key = os.environ.get('RECAPTCHA_SITE_KEY', '')
secret_key = os.environ.get('RECAPTCHA_SECRET_KEY', '')

print(f"reCAPTCHA Enabled: {recaptcha_enabled}")
print(f"Site Key Set: {bool(site_key)}")
print(f"Secret Key Set: {bool(secret_key)}")

if recaptcha_enabled and site_key and secret_key:
    print("✅ reCAPTCHA is properly configured!")
    print("\nTo test manually:")
    print("1. Visit http://127.0.0.1:5000/login")
    print("2. You should see a reCAPTCHA widget on the login form")
    print("3. Try logging in without completing reCAPTCHA - should show error")
    print("4. Complete reCAPTCHA and login - should work normally")
    print("\nSite Key:", site_key)
else:
    print("❌ reCAPTCHA configuration incomplete")

print("\nNote: Using Google's test keys - reCAPTCHA will always pass for testing.")
print("For production, get your own keys from: https://www.google.com/recaptcha/admin")