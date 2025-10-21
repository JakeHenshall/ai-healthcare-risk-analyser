# AI Healthcare Risk Analyser 🏥📊

> **Built in 30 minutes using AI assistance** - A demonstration of rapid healthcare analytics prototyping

## What is this?

This is a healthcare claims analytics tool that identifies risk patterns and hotspots across medical institutions, practitioners, and devices. It was built from scratch in approximately 30 minutes using AI assistance to showcase the power of modern AI-driven development.

## 🚀 Features

- **Risk Hotspot Analysis**: Identifies high-risk consultants, hospitals, and medical devices
- **Consultant-Hospital Pair Analysis**: Finds problematic combinations of practitioners and institutions
- **Device-Issue Correlation Matrix**: Maps medical devices to their common failure modes
- **Interactive Web Interface**: Clean, responsive UI for data upload and visualisation
- **CSV Export**: Download detailed reports for further analyses
- **Sample Data**: Built-in demo data for immediate testing

## 🎯 Use Cases

- **Healthcare Risk Management**: Identify patterns in medical malpractice claims
- **Insurance Analytics**: Assess risk factors for premium calculations
- **Quality Assurance**: Monitor healthcare provider performance
- **Device Safety**: Track medical device failure patterns
- **Regulatory Compliance**: Generate reports for healthcare oversight

## 📊 Analytics Methodology

The tool calculates a **Risk Score** for each entity using:

- **35%** Total claims volume (normalised)
- **30%** Recent activity (last 12 months)
- **20%** Average severity score
- **15%** Adverse outcome rate

### Key Metrics

- **Total Claims**: Number of claims associated with the entity
- **Recent Activity**: Claims in the last 12 months
- **Average Severity**: Mean severity score (1-5 scale)
- **Adverse Rate**: Percentage of claims with adverse outcomes
- **Risk Score**: Composite risk indicator (0-1 scale)

## 🛠️ Installation & Setup

### Prerequisites

- Python 3.8+
- pip

### Quick Start (Development)

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd ai-healthcare-risk-analyser
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**

   ```bash
   # Development mode
   python3 -m uvicorn app:app --reload

   # Or simply (if uvicorn is in PATH)
   uvicorn app:app --reload

   # Production mode
   python3 production.py
   ```

4. **Open your browser**
   Navigate to `http://localhost:8000`

### Production Deployment

For production use, the application includes security hardening:

- **File Upload Validation**: Size limits, type checking, extension validation
- **Path Traversal Protection**: Secure file download endpoints
- **CORS Restrictions**: Configurable allowed origins (no wildcards)
- **Security Headers**: XSS protection, content type validation, CSP
- **Input Validation**: Comprehensive data validation and sanitisation
- **Error Handling**: Secure error messages without information leakage

Set environment variables:

```bash
export ENVIRONMENT=production
export PORT=8000
export WORKERS=4
```

### Security Testing

The application has been thoroughly tested with security tools:

```bash
# Install security scanner
pip install bandit

# Run security scan
bandit -r app.py production.py

# Results: ✅ No security issues found
```

## 📁 Data Format

Upload a CSV file with the following columns:

| Column       | Description               | Example                  |
| ------------ | ------------------------- | ------------------------ |
| `claim_id`   | Unique claim identifier   | C-1001                   |
| `date`       | Claim date (YYYY-MM-DD)   | 2024-03-12               |
| `hospital`   | Hospital/institution name | North West General       |
| `consultant` | Practitioner name         | Dr Alice Smith           |
| `device`     | Medical device (optional) | AcmeHip-Plus             |
| `issue_type` | Type of issue/claim       | Implant failure          |
| `outcome`    | Claim outcome             | settled/won/lost/ongoing |
| `severity`   | Severity score (1-5)      | 4                        |

### Sample Data

The application includes built-in sample data covering:

- Multiple hospitals and consultants
- Various medical devices (hip implants, pumps, stents)
- Different issue types and outcomes
- Severity scores and dates spanning 2+ years

## 🎨 Interface

- **Upload Section**: CSV file upload or use sample data
- **Configuration**: Adjustable minimum claims threshold
- **Results Dashboard**: Four main analysis views:
  - High-Risk Consultants
  - High-Risk Hospitals
  - High-Risk Devices
  - High-Risk Consultant-Hospital Combinations
- **Export Options**: Download full CSV reports for each analysis

## 🏗️ Architecture

### Backend (FastAPI)

- **Data Processing**: Pandas for analytics and aggregation
- **API Endpoints**: RESTful endpoints for upload and analysis
- **File Management**: Automatic report generation and storage
- **Error Handling**: Robust validation and error responses

### Frontend (Vanilla JS)

- **Responsive Design**: Mobile-friendly grid layout
- **Interactive Tables**: Scrollable data views with sticky headers
- **Real-time Updates**: Dynamic content loading
- **File Downloads**: Direct CSV export links

### Key Files

- `app.py` - Main FastAPI application with analytics logic
- `production.py` - Production deployment configuration
- `static/index.html` - Single-page web interface
- `requirements.txt` - Python dependencies with pinned versions
- `pattern_reports/` - Generated CSV reports (auto-created)
- `.github/workflows/` - GitHub Actions CI/CD pipelines
- `.bandit` - Security scanner configuration
- `SHOWCASE.md` - Portfolio highlights for recruiters
- `DEMO.md` - Demo documentation and screenshots
- `TOPICS.md` - GitHub repository topics for discoverability

## 🔧 Customization

### Risk Scoring Weights

Modify the risk calculation in `app.py`:

```python
# Current weights: volume=35%, recent=30%, severity=20%, adverse=15%
agg["risk_score"] = (0.35 * n_total) + (0.30 * n_recent) + (0.20 * n_sev) + (0.15 * n_adv)
```

### Adverse Outcomes

Define what constitutes an adverse outcome:

```python
ADVERSE_OUTCOMES = {"lost"}  # Add more as needed (e.g., "dismissed")
```

### Time Windows

Adjust the recent activity window:

```python
RECENT_WINDOW_MONTHS = 18  # Change from 12 to 18 months
```

## 📈 Example Output

### Consultant Hotspots

| Entity         | Total Claims | Last 12m | Avg. Severity | Risk Score |
| -------------- | ------------ | -------- | ------------- | ---------- |
| Dr Alice Smith | 5            | 2        | 4.2           | 0.89       |
| Dr Ben Zhao    | 7            | 3        | 2.9           | 0.76       |

### Device-Issue Matrix

|              | Implant Failure | Battery Failure | Stent Migration |
| ------------ | --------------- | --------------- | --------------- |
| AcmeHip-Plus | 8               | 0               | 0               |
| MediPump-X   | 0               | 2               | 0               |
| StentLite    | 0               | 0               | 5               |

## 🚀 The 30-Minute Build Story

This application was built from concept to completion in approximately 30 minutes using AI assistance, demonstrating:

- **Rapid Prototyping**: From idea to working application
- **AI-Driven Development**: Leveraging AI for code generation and optimisation
- **Modern Web Stack**: FastAPI + Vanilla JS for simplicity and performance
- **Healthcare Domain**: Real-world applicable analytics
- **Production Ready**: Includes proper error handling, validation, and documentation

> **Note:** This is a portfolio/demonstration project showcasing rapid development capabilities and best practices. See [SHOWCASE.md](SHOWCASE.md) for technical highlights and key features.

### What was accomplished:

1. ✅ **Backend API** - Complete FastAPI application with multiple endpoints
2. ✅ **Analytics Engine** - Sophisticated risk scoring and pattern detection
3. ✅ **Web Interface** - Responsive, interactive frontend
4. ✅ **Data Processing** - CSV upload, validation, and export
5. ✅ **Sample Data** - Realistic healthcare claims dataset
6. ✅ **Documentation** - Comprehensive README and code comments

## 🤝 Contributing

This is a demonstration project, but contributions are welcome! Areas for enhancement:

- Additional analytics algorithms
- More sophisticated UI components
- Database integration
- Authentication and user management
- Advanced visualisation (charts, graphs)
- API rate limiting and caching

## 📄 License

MIT License - Feel free to use this code for learning, demonstration, or as a starting point for your own projects.

## 🔒 Security Features

This application includes production-ready security measures:

### Input Validation & Sanitisation

- File size limits (10MB max)
- File type validation (CSV only)
- Row count limits (50,000 max) to prevent memory exhaustion
- Data validation with comprehensive error handling
- XSS protection via proper output encoding
- Date and numeric field validation

### Access Control & Network Security

- CORS policy restrictions (no wildcard origins)
- Trusted host middleware
- Security headers (CSP, XSS protection, content type validation)
- Path traversal protection for file downloads
- Input parameter validation and limits

### Data Protection

- No sensitive data logging
- Secure temporary file handling
- Automatic cleanup of generated reports
- Memory usage limits to prevent DoS

## ⚠️ Disclaimer

This tool is for demonstration purposes. In production healthcare environments:

- Ensure compliance with relevant regulations (HIPAA, GDPR, etc.)
- Implement additional authentication and authorisation
- Use HTTPS/TLS encryption
- Regular security audits and penetration testing
- Proper logging and monitoring

---

_Built with ❤️ and AI assistance in 30 minutes_
