# Portfolio Showcase: AI Healthcare Risk Analyser

## Overview

This project demonstrates rapid full-stack development capabilities, security-conscious coding, and domain expertise in healthcare analytics. Built in approximately 30 minutes using AI assistance to showcase modern development workflows.

## What This Demonstrates

### Technical Skills

**Backend Development**

- FastAPI application architecture
- RESTful API design
- Data processing with pandas
- File upload handling
- Error handling and validation

**Frontend Development**

- Responsive web design
- Vanilla JavaScript (no framework bloat)
- Dynamic data visualisation
- File handling and downloads

**Security Engineering**

- Input validation and sanitisation
- Path traversal protection
- CORS configuration
- Security headers (CSP, XSS protection)
- File upload security
- Automated security scanning (Bandit)

**DevOps/CI/CD**

- GitHub Actions workflows
- Automated security scanning
- Dependency management
- Production-ready configuration

**Data Science/Analytics**

- Risk scoring algorithms
- Pattern detection
- Statistical aggregation
- Correlation analysis

### Soft Skills

**Domain Understanding**

- Healthcare/medical claims knowledge
- Risk management concepts
- Regulatory awareness (HIPAA references)
- Business analytics perspective

**Communication**

- Clear documentation
- Code comments where needed
- User-facing messaging
- Technical writing

**Problem Solving**

- Efficient algorithms
- Memory-conscious design
- Scalability considerations

## Key Features for Review

1. **Clean Code** - Readable, maintainable, well-structured
2. **Security First** - Production-grade security from the start
3. **Complete Solution** - Not just code, but full documentation
4. **Practical Application** - Real-world business problem
5. **Modern Stack** - Current best practices and tools

## Running Locally

```bash
# Quick start
pip install -r requirements.txt
uvicorn app:app --reload

# Visit http://localhost:8000
# Click "Use sample data" and "Analyse"
```

## Code Highlights to Review

- `app.py:141-160` - File upload security validation
- `app.py:273-304` - Risk scoring algorithm
- `app.py:464-502` - Path traversal protection
- `app.py:120-135` - Security headers middleware
- `static/index.html:276-342` - Clean async JavaScript

## Architecture Decisions

**Why FastAPI?** Modern, fast, automatic API docs, type hints

**Why Pandas?** Industry-standard for data analytics

**Why Vanilla JS?** Demonstrates core skills without framework dependency

**Why Single File Backend?**

- Appropriate for project scope (503 lines, well-organized)
- Easy to review and understand quickly
- Shows pragmatic decision-making (not over-engineering)
- For production, I'd refactor into modules (services/, models/, api/, utils/)
- Demonstrates understanding of when to optimise vs when to ship

## Time Breakdown (Approximate)

- **10 min** - Core analytics logic and risk algorithms
- **8 min** - API endpoints and file handling
- **7 min** - Frontend UI and interaction
- **5 min** - Security hardening and validation

## What's Next? (If This Were Real)

- Database integration (PostgreSQL)
- User authentication (JWT)
- Advanced visualisations (D3.js/Chart.js)
- API rate limiting
- Caching layer (Redis)
- Containerisation (Docker)
- Cloud deployment (AWS/GCP/Azure)

## Questions I Can Answer

Feel free to ask about:

- Any technical decision made
- How I'd scale this
- Security trade-offs
- Alternative approaches
- What I'd do differently with more time

---

**Contact:** [Your contact info]
**LinkedIn:** [Your LinkedIn]
**Portfolio:** [Your portfolio URL]
