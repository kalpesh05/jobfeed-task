# Notes

- **What broke:**
  - `normalize_city` looked up `CITY_ALIASES` before lowercasing, missing `"Bangalore"` and mixed-case aliases.
  - `min_years` took `nums[-1]` (max years) instead of the lowest number, excluding `"0-2 yrs"` and `"1-3 years"` fresher posts.
  - `dedupe` used raw case-sensitive `(company, title, city)` tuples instead of normalizing case, whitespace, and city aliases.
- **What changed:**
  - Fixed `normalize_city`, `min_years`, and `dedupe` in `jobfeed/feed.py` while keeping all existing function names and `tests/test_feed.py` untouched.
  - Added `search(jobs, city=None, role_contains=None, fresher_only=True)` (sorted newest first) and a stdlib `GET /jobs` server in `jobfeed/server.py`, plus tests in `tests/test_search.py`.
- **Threw away:** Nothing; avoided third-party web frameworks to keep the backend dependency-free.
