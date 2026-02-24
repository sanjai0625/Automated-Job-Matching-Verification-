"""Run this to see the exact startup error."""
import traceback
try:
    from web_app import create_app
    app = create_app()
    print("\n✅ App created successfully — no startup errors!\n")
except Exception:
    print("\n❌ STARTUP ERROR:\n")
    traceback.print_exc()
