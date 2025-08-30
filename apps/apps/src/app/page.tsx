import { Shield, Globe, FileText, BarChart3 } from 'lucide-react'

export default function HomePage() {
  return (
    <div className="flex flex-col min-h-screen">
      {/* Header */}
      <header className="border-b border-border">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Shield className="h-8 w-8 text-primary" />
            <span className="text-2xl font-bold">Justice Gang</span>
          </div>
          <div className="flex items-center gap-4">
            <button className="text-muted-foreground hover:text-foreground">
              Sign In
            </button>
            <button className="bg-primary text-primary-foreground px-4 py-2 rounded-md hover:bg-primary/90">
              Get Started
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <main className="flex-1">
        <section className="container mx-auto px-4 py-16 text-center">
          <h1 className="text-4xl md:text-6xl font-bold mb-6">
            AI-Powered
            <br />
            <span className="text-primary">Compliance Detection</span>
          </h1>
          <p className="text-xl text-muted-foreground mb-8 max-w-2xl mx-auto">
            Turn regulatory detection from a blind spot into a traceable, auditable output. 
            Our AI analyzes your features against geo-specific compliance requirements.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <button className="bg-primary text-primary-foreground px-8 py-3 rounded-md text-lg hover:bg-primary/90">
              Start Analysis
            </button>
            <button className="border border-border px-8 py-3 rounded-md text-lg hover:bg-accent">
              View Demo
            </button>
          </div>
        </section>

        {/* Features Section */}
        <section className="bg-muted/50 py-16">
          <div className="container mx-auto px-4">
            <h2 className="text-3xl font-bold text-center mb-12">
              How Justice Gang Works
            </h2>
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              <div className="text-center">
                <Globe className="h-12 w-12 text-primary mx-auto mb-4" />
                <h3 className="text-xl font-semibold mb-2">Location-Based Analysis</h3>
                <p className="text-muted-foreground">
                  Analyze features against specific jurisdictional requirements
                </p>
              </div>
              <div className="text-center">
                <FileText className="h-12 w-12 text-primary mx-auto mb-4" />
                <h3 className="text-xl font-semibold mb-2">Document Processing</h3>
                <p className="text-muted-foreground">
                  Upload PRDs, TRDs, and other feature documentation
                </p>
              </div>
              <div className="text-center">
                <Shield className="h-12 w-12 text-primary mx-auto mb-4" />
                <h3 className="text-xl font-semibold mb-2">AI-Powered Detection</h3>
                <p className="text-muted-foreground">
                  Advanced LLM analysis with domain-specific fine-tuning
                </p>
              </div>
              <div className="text-center">
                <BarChart3 className="h-12 w-12 text-primary mx-auto mb-4" />
                <h3 className="text-xl font-semibold mb-2">Actionable Reports</h3>
                <p className="text-muted-foreground">
                  Get clear reasoning and CSV exports for audit trails
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* Examples Section */}
        <section className="py-16">
          <div className="container mx-auto px-4">
            <h2 className="text-3xl font-bold text-center mb-12">
              Real-World Examples
            </h2>
            <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto">
              <div className="border border-border rounded-lg p-6">
                <div className="flex items-center gap-2 mb-3">
                  <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                  <span className="font-medium text-green-700">Compliance Required</span>
                </div>
                <p className="text-muted-foreground">
                  "Feature reads user location to enforce France's copyright rules (download blocking)"
                </p>
              </div>
              <div className="border border-border rounded-lg p-6">
                <div className="flex items-center gap-2 mb-3">
                  <div className="w-3 h-3 bg-orange-500 rounded-full"></div>
                  <span className="font-medium text-orange-700">Age Gate Required</span>
                </div>
                <p className="text-muted-foreground">
                  "Requires age gates specific to Indonesia's Child Protection Law"
                </p>
              </div>
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-border py-8">
        <div className="container mx-auto px-4 text-center text-muted-foreground">
          <p>&copy; 2024 Justice Gang. All rights reserved.</p>
        </div>
      </footer>
    </div>
  )
}
