# Security Policy — DOCUVEX

## 🔒 Supported Versions

The following versions of DOCUVEX are currently being supported with security updates.

| Version | Supported          |
| ------- | ------------------ |
| 1.0.0   | ✅ Yes             |
| < 1.0.0 | ❌ No              |

## 🐛 Reporting a Vulnerability

We take the security of DOCUVEX seriously. If you believe you've found a security
vulnerability, please report it responsibly.

### How to Report

**Please do NOT open a public issue for security vulnerabilities.**

Instead, report it via:

- **Email**: vetrivelrp2005@gmail.com
- **Private GitHub**: Use the [Security Advisories](https://github.com/VetrivelRavichandiran/DOCUVEX-v1.0.0/security/advisories) feature

### What to Include

Please provide the following information:

- A clear description of the vulnerability
- Steps to reproduce the issue
- Potential impact and severity
- Suggested fix (if you have one)
- Any relevant code snippets or screenshots

### Response Timeline

- **Acknowledgment**: Within 48 hours
- **Status Update**: Within 5 business days
- **Resolution**: We'll work to fix critical issues as quickly as possible

## 🛡️ Security Best Practices

When deploying DOCUVEX:

1. **Never expose the API to the public internet without authentication**
2. **Use HTTPS** in production
3. **Set strong upload limits** via `DOCUVEX_MAX_UPLOAD_MB`
4. **Run in a sandbox** when processing untrusted documents
5. **Keep dependencies updated** — run `pip list --outdated` regularly
6. **Review CORS settings** — restrict `DOCUVEX_CORS_ORIGINS` to trusted domains

## 🤝 Responsible Disclosure

We ask that you:

- Give us reasonable time to fix the issue before public disclosure
- Make a good-faith effort to avoid privacy violations and data destruction
- Refrain from attacking production systems
- Help us understand and resolve the issue

## 🙏 Thank You

Responsible disclosure helps keep DOCUVEX and its users safe. We appreciate
your efforts in making our community more secure!
