# Local demonstration security

The browser admin mode is a UI demonstration only, not authentication. Any non-empty demo value enables it. Do not deploy as an authenticated service. The previous hardcoded password remains in Git history; rotate it anywhere it was reused. Runtime SQLite files are ignored; preserve any local database before switching branches. Initialize a fresh database using the existing initialization code after resolving backend startup issues. No production data should be used.
