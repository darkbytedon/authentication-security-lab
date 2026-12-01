# Authentication Security Assessment Lab

A practical cybersecurity project investigating API authentication weaknesses, password security, username enumeration, brute-force attacks, session management and authentication remediation using Python and Flask.

## 1. Project Overview

This repository contains two Flask applications demonstrating authentication weaknesses and their remediation.

The intentionally vulnerable application demonstrates:
- Plaintext password storage.
- Username enumeration.
- Absence of login rate limiting.
- Hardcoded Flask secret configuration.

The corrected application implements password hashing, generic authentication errors, login rate limiting, environment-based secret configuration and session management.

Both applications use fictional training accounts and are intended for local educational testing.

## 2. Project Objectives

- Investigate authentication security weaknesses.
- Demonstrate username enumeration.
- Understand secure password storage.
- Demonstrate unrestricted login attempts.
- Implement login rate limiting.
- Configure secure authentication sessions.
- Test logout behaviour.
- Automate authentication security assessments.
- Document remediation and limitations.

## 3. Project Structure

| File or directory | Purpose |
|---|---|
| `app.py` | Corrected Flask authentication application |
| `vulnerable-demo/app.py` | Intentionally vulnerable demonstration |
| `test_auth.py` | Original authentication regression tests |
| `test_auth_assessment.py` | Additional vulnerable-versus-corrected tests |
| `DAY20-AUTHENTICATION-SECURITY-REPORT.md` | Day 20 security investigation report |
| `evidence/` | Captured automated test results |
| `requirements.txt` | Python dependencies |
| `.gitignore` | Excluded local and generated files |

## 4. Technologies

- Python
- Flask
- Flask-Limiter
- Werkzeug password hashing
- Flask sessions
- pytest
- Python unittest
- Git and GitHub Actions

## 5. Authentication Vulnerabilities Demonstrated

### 5.1 Plaintext Password Storage

The vulnerable application stores fictional user passwords directly in memory.

The corrected application uses Werkzeug's `generate_password_hash()` and `check_password_hash()` functions.

Password hashes are verified rather than decrypted.

### 5.2 Username Enumeration

The vulnerable application returns different errors for unknown usernames and incorrect passwords.

The corrected application uses the same authentication failure response:

`Invalid username or password`

Both failure conditions return HTTP 401.

### 5.3 Brute-Force Protection

The vulnerable application has no login rate limit.

The corrected application uses Flask-Limiter:

`@limiter.limit("5 per minute")`

The tested behaviour is five failed attempts returning HTTP 401, followed by HTTP 429 on the sixth attempt.

### 5.4 Secret Management

The vulnerable demonstration uses a hardcoded development secret.

The corrected application obtains its Flask secret from the `FLASK_SECRET_KEY` environment variable.

### 5.5 Session Management

The corrected application implements:
- Session creation after successful authentication.
- Authenticated profile access.
- Logout using `session.clear()`.
- A 30-minute permanent session lifetime.
- HttpOnly cookies.
- SameSite=Lax cookie configuration.

## 6. Demo Accounts

The corrected application contains fictional training accounts:

| Username | Password |
|---|---|
| alice | alice123 |
| bob | bob123 |

These credentials are for local educational testing only. Never reuse them in production.

## 7. Installation

Clone the repository:

`git clone https://github.com/darkbytedon/authentication-security-lab.git`

Enter the project directory:

`cd authentication-security-lab`

Create a virtual environment:

`python3 -m venv .venv`

Activate it on Ubuntu:

`source .venv/bin/activate`

Install dependencies:

`python -m pip install -r requirements.txt`

## 8. Configuration

The corrected application requires a Flask secret key.

Generate a temporary local development secret:

`export FLASK_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"`

Do not commit real secret keys to GitHub.

## 9. Running the Applications

### Corrected application

Start the corrected application:

`python app.py`

Default local address:

`http://127.0.0.1:5002`

### Vulnerable demonstration

Open another terminal, activate the virtual environment and run:

`python vulnerable-demo/app.py`

Default local address:

`http://127.0.0.1:5003`

The vulnerable demonstration must remain restricted to localhost and must never be deployed publicly.

## 10. Automated Security Testing

The repository contains two test suites.

### Original authentication regression tests

Run:

`python -m pytest -v test_auth.py`

Recorded local result: **7/7 tests passed.**

Tests cover:
- Successful login.
- Incorrect password.
- Unknown username.
- Unauthenticated profile access.
- Authenticated profile access.
- Logout.
- Login rate limiting.

### Additional authentication assessment

Run:

`python -m unittest -v test_auth_assessment.py`

Recorded local result: **8/8 tests passed.**

Tests cover:
- Plaintext password storage in the vulnerable demonstration.
- Hardcoded secret in the vulnerable demonstration.
- Username enumeration.
- Absence of login rate limiting.
- Corrected password hashing and secret configuration.
- Generic authentication failure responses.
- Corrected login rate limiting.
- Session cookie configuration.

**Combined recorded local result: 15/15 tests passed.**

## 11. Evidence and Security Report

The `evidence/` directory contains:

- `auth-original-tests.txt`
- `auth-assessment-tests.txt`

See [DAY20-AUTHENTICATION-SECURITY-REPORT.md](DAY20-AUTHENTICATION-SECURITY-REPORT.md) for the investigation methodology, findings, remediation, test results and production considerations.

## 12. Security Limitations

This is an educational authentication application, not a production-ready identity-management system.

Important limitations include:

- User accounts are stored in application memory.
- Flask-Limiter uses in-memory storage. Production deployments should use a shared persistent backend such as Redis.
- IP-based rate limiting alone does not prevent distributed attacks.
- The Secure cookie flag is disabled for the local HTTP training environment. Production requires HTTPS and Secure cookies.
- Flask's default session cookies are signed, not encrypted.
- Clearing a session cookie does not automatically revoke a previously copied valid cookie.
- Server-side session storage and revocation are additional production considerations.
- CSRF protection is not implemented.
- The Flask development server is not suitable for production deployment.

Passing the documented tests verifies the specific behaviours exercised. It does not establish that every possible authentication vulnerability has been eliminated.

## 13. Disclaimer

This is an educational cybersecurity portfolio project using fictional accounts and locally controlled applications.

The intentionally vulnerable demonstration must remain restricted to localhost.

This project is not a client engagement or a production penetration-testing report.

---

**Programme:** 60 Days of Cybersecurity Learning
**Project:** API Authentication and Session Management Security
