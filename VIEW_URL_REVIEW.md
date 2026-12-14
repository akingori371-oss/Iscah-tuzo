# Views and URL review

## Errors found and fixed

- The password reset request, OTP verification, and password update views had no URL patterns. Added `password-reset/`, `password-reset/verify/`, and `password-reset/confirm/` under the existing `/api/auth/` prefix.
- OTP verification attempted to create a user and then call `.first()` on the returned user instance. It now looks up the existing account by email and returns a client error when no outstanding reset exists.
- OTP verification could dereference a missing reset record. It now handles that case and invalidates expired OTP records.
- Password update queried with undefined `user` and `reset` variables instead of the IDs in the signed token. It now uses those IDs, validates token contents, handles a missing reset record, and calls `timezone.now()` correctly.
- Password reset email omitted `from_email` and `recipient_list`, so delivery could fail. The call now provides the account email as recipient.
- SMTP configuration was stored in a `MAILERS` structure Django does not use. Replaced it with Django's `EMAIL_*` settings so the reset email can use the configured SMTP backend.
- New reset requests now invalidate older outstanding OTPs for the same account.

## Verification

- Python compilation succeeded for `accounts/views.py` and `accounts/urls.py`.
- `python manage.py check` completed with no issues.
- The test suite was not run.
