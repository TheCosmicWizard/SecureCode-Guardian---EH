# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

We take security seriously. If you discover a security vulnerability in SecureCode Guardian, please report it responsibly.

### How to Report

1. **Email**: Send details to security@securecode.dev
2. **Include**: 
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

### What to Expect

- **Acknowledgment**: Within 24 hours
- **Initial Assessment**: Within 72 hours
- **Regular Updates**: Every 7 days until resolved
- **Resolution Timeline**: 30-90 days depending on complexity

### Security Best Practices

When using SecureCode Guardian:

1. **Environment Variables**: Store secrets in environment variables, not in code
2. **File Permissions**: Ensure upload directories have proper permissions
3. **Network Security**: Use HTTPS in production
4. **Regular Updates**: Keep dependencies updated
5. **Access Control**: Implement proper authentication in production deployments

### Known Security Considerations

- File uploads are restricted to specific types and sizes
- Path traversal protection is implemented
- Input validation is performed on all user inputs
- SQL injection protection through parameterized queries
- CSRF protection should be enabled in production

### Security Features

SecureCode Guardian includes:

- ✅ Input sanitization
- ✅ File type validation
- ✅ Path traversal prevention
- ✅ Size limits on uploads
- ✅ Rate limiting capabilities
- ✅ Secure file handling
- ✅ Error handling without information disclosure

### Responsible Disclosure

We follow responsible disclosure practices:

1. Report received and acknowledged
2. Vulnerability verified and assessed
3. Fix developed and tested
4. Security advisory published
5. Credit given to reporter (if desired)

Thank you for helping keep SecureCode Guardian secure!