# MazuriTech Data Security & Compliance Standards

## 1. Regulatory Frameworks
MazuriTech complies with SOC 2 Type II, ISO/IEC 27001, and General Data Protection Regulation (GDPR) standards. All customer data classified as Personally Identifiable Information (PII) or Protected Health Information (PHI) is isolated within multi-tenant logically partitioned boundaries.

## 2. Encryption Standards
- Data at Rest: All production databases, object storage buckets (S3), and block storage volumes (EBS) are encrypted using AES-256 with keys managed through AWS KMS with automatic annual key rotation.
- Data in Transit: All external and internal communications require TLS 1.3 encryption with HTTP Strict Transport Security (HSTS) enabled. Weak cipher suites and legacy protocols (TLS 1.0, 1.1) are permanently disabled at the API gateway layer.

## 3. Data Retention and Disposal
- Customer Data: Retained for the duration of the active subscription agreement plus 30 calendar days following termination, after which it is cryptographically sanitized.
- Application & Audit Logs: Retained in immutable, append-only cold storage for 365 days for compliance audits, after which automated lifecycle rules purge older archives.
- Device Disposal: All decommissioned company laptops and storage media undergo NIST SP 800-88 compliant degaussing and physical shredding with certified destruction logs.
