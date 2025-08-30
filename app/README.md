# JusticeGang Frontend

A modern Next.js application built with TypeScript, Tailwind CSS, and Supabase for authentication and data management.

## 🚀 Features

- **Next.js 15** with App Router
- **TypeScript** for type safety
- **Tailwind CSS** for styling with custom design system
- **Supabase** for authentication and backend services
- **Radix UI** components for accessible UI primitives
- **Dark/Light theme** support
- **Responsive design** with mobile-first approach
- **ESLint & Prettier** for code quality
- **Jest** for testing

## 📋 Prerequisites

- **Node.js** 18.17 or later
- **npm**, **yarn**, or **pnpm** package manager
- **Git** for version control

## 🛠️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/dominicddl/JusticeGang
cd JusticeGang/app
```

### 2. Install dependencies

```bash
npm install
# or
yarn install
# or
pnpm install
```

### 3. Environment Configuration

Create a `.env.local` file in the root directory:

```bash
cp env.example .env.local
```

Fill in your environment variables:

```env
NEXT_PUBLIC_SUPABASE_URL=your_supabase_project_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key

NEXT_PUBLIC_BACKEND_URL=your_backend_url
```

### 4. Start the development server

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser to see the application.

## 🏗️ Project Structure

```
app/
├── public/                 # Static assets
├── src/
│   ├── app/               # App Router pages and layouts
│   │   ├── analytics/     # Analytics page
│   │   ├── chat/          # Chat functionality
│   │   ├── login/         # Authentication
│   │   ├── repositories/  # Repository management
│   │   ├── reviews/       # Review system
│   │   ├── settings/      # User settings
│   │   ├── globals.css    # Global styles
│   │   ├── layout.tsx     # Root layout
│   │   └── page.tsx       # Home page
│   ├── components/        # Reusable UI components
│   │   ├── ui/            # Base UI components (shadcn/ui)
│   │   ├── Navigation.tsx # Main navigation
│   │   └── theme-provider.tsx # Theme management
│   └── lib/               # Utility functions and configurations
│       ├── auth.ts        # Authentication utilities
│       ├── supabase.ts    # Supabase client configuration
│       └── utils.ts       # Helper functions
├── package.json           # Dependencies and scripts
├── next.config.js         # Next.js configuration
├── tailwind.config.js     # Tailwind CSS configuration
└── tsconfig.json          # TypeScript configuration
```

## 🎨 Styling & Design System

The application uses **Tailwind CSS** with a custom design system built on CSS variables for consistent theming.

### Color Palette

- **Primary**: Brand colors for buttons and links
- **Secondary**: Supporting UI elements
- **Accent**: Highlight colors for special elements
- **Muted**: Subtle background and text colors
- **Destructive**: Error and warning states

### Component Library

Built with **Radix UI** primitives and custom components:

- Buttons, inputs, and form elements
- Cards and containers
- Navigation components
- Progress indicators and badges
- Avatar and dialog components

## 🔧 Available Scripts

```bash
# Development
npm run dev          # Start development server
npm run build        # Build for production
npm run start        # Start production server

# Code Quality
npm run lint         # Run ESLint
npm run lint:fix     # Fix ESLint issues
npm run format       # Format code with Prettier
npm run format:check # Check code formatting

# Testing
npm run test         # Run tests
npm run test:watch   # Run tests in watch mode

# Maintenance
npm run clean        # Clean build artifacts and dependencies
```

## 🌐 Environment Variables

| Variable                        | Description            | Required |
| ------------------------------- | ---------------------- | -------- |
| `NEXT_PUBLIC_SUPABASE_URL`      | Supabase project URL   | Yes      |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase anonymous key | Yes      |
| `NEXT_PUBLIC_BACKEND_URL`       | Backend API URL        | Yes      |

## 📱 Responsive Design

The application is built with a mobile-first approach and includes:

- Responsive breakpoints for all screen sizes
- Touch-friendly interactions
- Optimized layouts for mobile devices
- Progressive enhancement for larger screens

## 🧪 Testing

The project includes Jest and React Testing Library for comprehensive testing:

```bash
# Run all tests
npm run test

# Run tests in watch mode
npm run test:watch
```

## 🚀 Deployment

### Vercel (Recommended)

1. Connect your GitHub repository to Vercel
2. Set environment variables in Vercel dashboard
3. Deploy automatically on push to main branch

### Other Platforms

Build the application and deploy the `out` directory:

```bash
npm run build
npm run start
```

## 🔒 Security

- Environment variables are properly configured
- Supabase authentication with secure session management
- Input validation and sanitization
- HTTPS enforcement in production

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📚 Additional Resources

- [Next.js Documentation](https://nextjs.org/docs)
- [Tailwind CSS Documentation](https://tailwindcss.com/docs)
- [Supabase Documentation](https://supabase.com/docs)
- [Radix UI Documentation](https://www.radix-ui.com/)

## 🐛 Troubleshooting

### Common Issues

**Port already in use:**

```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9
```

**Build errors:**

```bash
# Clear Next.js cache
rm -rf .next
npm run build
```

**TypeScript errors:**

```bash
# Restart TypeScript server in your editor
# Or clear TypeScript cache
rm -rf node_modules/.cache
```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
