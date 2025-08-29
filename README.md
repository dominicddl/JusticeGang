# Justice Gang - AI-Powered Compliance Detection

An AI-powered agentic application that utilizes LLM capabilities to flag features that require geo-specific compliance logic, turning regulatory detection from a blind spot into a traceable, auditable output.

## 🏗️ Architecture

This monorepo contains two main applications:

- **`apps/web`** - Next.js frontend application with Supabase authentication
- **`apps/agents`** - Express.js backend with LangChain-powered compliance analysis

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ 
- pnpm 9+
- Supabase account
- OpenAI API key

### Environment Setup

1. **Clone and install dependencies:**
```bash
git clone <your-repo-url>
cd JusticeGang
pnpm install
```

2. **Set up environment variables:**

Copy the example files and add your credentials:
```bash
cp apps/web/env.example apps/web/.env.local
cp apps/agents/env.example apps/agents/.env
```

Add your actual credentials to the `.env` files:
- Supabase URL and keys
- OpenAI API key

3. **Set up the database:**

Copy and paste the contents of `supabase-schema.sql` into your Supabase SQL Editor to create the database schema.

### Development

Start both applications in development mode:
```bash
pnpm dev
```

Or start them individually:
```bash
# Web frontend (http://localhost:3000)
pnpm web:dev

# Agents backend (http://localhost:8000)
pnpm agents:dev
```

### Building for Production

```bash
# Build all apps
pnpm build

# Build individually
pnpm web:build
pnpm agents:build
```

## 🔧 Technology Stack

### Frontend (`apps/web`)
- **Framework**: Next.js 15
- **UI**: Radix UI + Tailwind CSS + shadcn/ui  
- **Auth**: Supabase
- **State**: Zustand
- **File Upload**: react-dropzone
- **CSV Processing**: papaparse

### Backend (`apps/agents`)
- **Runtime**: Node.js + TypeScript + Express
- **AI**: LangChain + OpenAI
- **Database**: Supabase
- **File Processing**: multer, pdf-parse, mammoth
- **Validation**: Zod

## 🎯 Core Functionality

### 1. User Authentication & Onboarding
- Supabase authentication with Google, GitHub, and email/password
- Jurisdiction selection during onboarding
- User profile management with location tracking

### 2. Feature Analysis Pipeline
- Feature submission form with document upload support
- AI-powered compliance analysis using fine-tuned LLMs
- Support for internal jargon and domain-specific terminology
- Document processing (PDF, DOCX, TXT, MD)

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

The system can identify compliance requirements like:

✅ **"Feature reads user location to enforce France's copyright rules (download blocking)"**
- Result: `compliance_flag: "required"`
- Reasoning: Location-based content filtering requires GDPR compliance

✅ **"Requires age gates specific to Indonesia's Child Protection Law"**  
- Result: `compliance_flag: "required"`
- Reasoning: Age verification mechanisms needed for child safety compliance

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

## 🚀 Deployment

Each app can be deployed independently:
- **Frontend**: Deploy to Vercel, Netlify, or any static hosting
- **Backend**: Deploy to Railway, Render, or any Node.js hosting platform

## 📝 API Endpoints

### Agents Backend (`http://localhost:8000`)

- `GET /api/health` - Health check
- `POST /api/compliance/analyze` - Analyze feature for compliance
- `GET /api/compliance/history/:userId` - Get analysis history  
- `GET /api/compliance/export/:userId` - Export results as CSV

## 🤝 Contributing

1. Install dependencies: `pnpm install`
2. Start development: `pnpm dev`
3. Make your changes
4. Run tests: `pnpm test`
5. Format code: `pnpm format`
6. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details
