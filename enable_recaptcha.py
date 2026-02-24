import os

# Enable reCAPTCHA for login verification
# Using Google's test keys for development
# In production, replace with your actual reCAPTCHA keys from https://www.google.com/recaptcha/admin

os.environ['ENABLE_RECAPTCHA'] = '1'
os.environ['RECAPTCHA_SITE_KEY'] = '6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI'  # Test site key
os.environ['RECAPTCHA_SECRET_KEY'] = '6LeIxAcTAAAAAGG-vFI1TnRWxMZNFuojJ4WifJWe'  # Test secret key

print("reCAPTCHA enabled for login verification!")
print("Site Key:", os.environ['RECAPTCHA_SITE_KEY'])
print("Note: Using Google's test keys. For production, get your own keys from https://www.google.com/recaptcha/admin")
print("To disable reCAPTCHA, set ENABLE_RECAPTCHA=0")