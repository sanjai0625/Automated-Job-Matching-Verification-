import sys
import os

print("--- Starting Module Diagnosis ---")

# Add the current directory to the path so we can import 'web_app'
# This simulates how Flask locates your application module.
sys.path.append(os.getcwd())

try:
    print("1. Attempting to import web_app.config...")
    import web_app.config
    print("   -> config imported successfully.")

    print("2. Attempting to import web_app.login_system...")
    import web_app.login_system
    print("   -> login_system imported successfully.")

    print("3. Attempting to import web_app.job_listing_system...")
    import web_app.job_listing_system
    print("   -> job_listing_system imported successfully.")

    print("\nSUCCESS: All critical modules loaded without error.")
    print("If your web app still shows a 500 error, the issue is likely in your Jinja2 templates (.html files) or a misconfigured environment variable.")

except Exception as e:
    print("\n!!! CRITICAL IMPORT FAILURE !!!")
    print("The crash is happening because of the following error:")
    # This will print the full error traceback
    import traceback
    traceback.print_exc()

print("--- Diagnosis Complete ---")