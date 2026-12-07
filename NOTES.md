# Engineering Notes
- Fixed case-insensitive city normalization and city aliases.
- Fixed experience parsing to select the lowest number in a range.
- Fixed duplicate detection to ignore case and common tracking parameters.
- Preserved the original dataset and test files.
- Added fresher-only search with optional city and title filters.
- Added a GET /jobs HTTP endpoint returning JSON.
- Sorted search results by posting date, newest first.
- Used Python standard-library HTTP server; no external framework.
- No test files were modified.
