# Security Policy

## Public Repository Hygiene

This repository is prepared for public sharing. Before publishing, the following items are intentionally excluded:

- `.env` runtime files
- local API keys and model-provider credentials
- `node_modules/`, frontend `dist/`, Python `__pycache__/`
- local zip packages and temporary artifacts

## Runtime Configuration

Configure secrets with environment variables:

```env
DASHSCOPE_API_KEY=your_dashscope_api_key_here
QWEN_MODEL=qwen-turbo
SECRET_KEY=replace-with-a-strong-random-secret
CORS_ORIGINS=http://localhost:3001
```

## Privacy-Oriented Design Notes

- Knowledge-grounded answers are generated from retrieved triples rather than full raw documents where possible.
- User APIs are protected by JWT, and user profile responses do not return password hashes.
- CORS origins are configurable instead of hard-coded to wildcard defaults.
- Demo users and JSON-backed user storage are for prototypes only; production deployments should use a database, HTTPS, proper key rotation, and bcrypt/Argon2 password hashing.

## Reporting Issues

Please open a GitHub issue if you find exposed credentials, unsafe defaults, or privacy-sensitive sample data in the public package.
