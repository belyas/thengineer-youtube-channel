Saved 2026-12-19
Run: APP_ENV=test python test_shop.py
Why: config.py reads APP_ENV at import and has no default.
