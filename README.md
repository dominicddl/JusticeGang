# Regeolation - AI-Powered Compliance Detection

An AI-powered agentic application that utilizes LLM capabilities to flag features that require geo-specific compliance logic, turning regulatory detection from a blind spot into a traceable, auditable output.

## 🏗️ Architecture

This monorepo contains two main applications:

- **`app/`** - Next.js frontend application with Supabase authentication
- **`backend_python`** - Express.js backend with LangChain-powered compliance analysis

An example of the output can be seen at `/sample.csv`

## 🚀 Quick Start

### Prerequisites

- Node.js 18+
- pnpm 9+
- Supabase account
- OpenAI API key

### Environment Setup

1. **Clone and install dependencies:**

```bash
git clone https://github.com/dominicddl/Regeolation
```

Follow the specific readme for specifics on how to set up each component.

- [Frontend Readme](app/README.md)
- [Backend Readme](backend-python/README.md)

2. **Set up environment variables:**

Copy the example files and add your credentials:

```bash
cp app/env.example app/.env.local
cp backend-python/env.example backend-python/.env
```

Add your actual credentials to the `.env` files:

- Supabase URL and keys
- OpenAI API key

3. **Set up the database:**

Copy and paste the contents of `supabase-schema.sql` into your Supabase SQL Editor to create the database schema.

Do also enable the github OAuth on the developer page and key in the credentials to your supabase authentication.

### Development

Start both the frontend and backend individually

```bash
# Web frontend (Run from app/) (http://localhost:3000)
pnpm run dev

# Agentic backend (Run from backend-python) (http://localhost:8000)
python run.py
```

### Building for Production

```bash
# Build individually
pnpm web:build
```

## 🔧 Technology Stack

### Frontend (`app/`)

- **Framework**: Next.js 15
- **UI**: Radix UI + Tailwind CSS + shadcn/ui
- **Auth**: Supabase
- **State**: Zustand
- **File Upload**: react-dropzone
- **CSV Processing**: papaparse

### Backend (`backend-python/`)

- **Runtime**: Python + FastAPI
- **AI**: LangChain + OpenAI
- **Vector Database**: ChromaDb
- **Database**: Supabase
- **Validation**: Pydantic

## 🎯 Core Functionality

### 1. User Authentication & Onboarding

- Supabase authentication with Google, GitHub, and email/password
- Automatic jurisdiction selection during onboarding.
- User profile management with location tracking

### 2. Feature Analysis Pipeline

- Feature submission form with document upload support
- AI-powered compliance analysis using fine-tuned LLMs
- Support for internal jargon and domain-specific terminology
- Document processing (PDF, DOCX, TXT, MD) for vector database

### 3. Compliance Detection

- Analyzes features against geo-specific regulatory frameworks
- Supports multiple jurisdictions (US, EU, UK, Canada, etc.)
- Built-in regulatory knowledge base (GDPR, CCPA, COPPA, etc.)
- Confidence scoring and detailed reasoning

### 4. Results & Export

- Dashboard for viewing analysis results
- CSV export functionality for audit trails
- Detailed compliance reports with recommendations

## 📊 Database Schema

The application uses a comprehensive database schema including:

- **Users**: Profile, jurisdiction, credits, plan tiers
- **Features**: Submitted features with analysis results
- **Regulatory Frameworks**: Built-in knowledge of compliance requirements
- **Jargon Dictionary**: Internal terminology for better AI understanding
- **Compliance Analysis**: Detailed breakdown of regulatory requirements

## 🧠 AI Analysis Examples

The system can identify compliance requirements\* like:

✅ **"Feature reads user location to enforce France's copyright rules (download blocking)"**

- Result: `compliance_flag: "required"`
- Reasoning: Location-based content filtering requires GDPR compliance

✅ **"Requires age gates specific to Indonesia's Child Protection Law"**

- Result: `compliance_flag: "required"`
- Reasoning: Age verification mechanisms needed for child safety compliance

* Ability to identify is dependent on the quality of documents used for regulation policies.

## 🔐 Security & Privacy

- Row Level Security (RLS) policies in Supabase
- Secure file upload with type validation
- API key management through environment variables
- Input sanitization and validation

## 📈 Development Workflow

1. **Feature Development**: Create feature branches for new functionality
2. **Testing**: Run `pnpm test` for unit tests
3. **Building**: Ensure `pnpm build` passes before deployment
4. **Linting**: Use `pnpm lint` and `pnpm format` for code quality

## 📚 Detailed Documentation

For comprehensive technical documentation, please refer to:

- **[Frontend Architecture Documentation](docs/FRONTEND_ARCHITECTURE.md)** - Complete frontend architecture, analytics platform, and user experience design
- **[Backend Architecture Documentation](docs/BACKEND_ARCHITECTURE.md)** - Multi-agent framework, RAG database, AI training models, and GitHub integration

These documents provide in-depth technical details about the system architecture, implementation patterns, and development workflows.
