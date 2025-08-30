"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { supabase } from "@/lib/supabase";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import {
  Github,
  MapPin,
  Building,
  Loader2,
  Shield,
  CheckCircle,
} from "lucide-react";

interface JurisdictionOption {
  code: string;
  name: string;
  region: string;
}

const jurisdictions: JurisdictionOption[] = [
  { code: "US", name: "United States", region: "North America" },
  { code: "EU", name: "European Union", region: "Europe" },
  { code: "UK", name: "United Kingdom", region: "Europe" },
  { code: "CA", name: "Canada", region: "North America" },
  { code: "AU", name: "Australia", region: "Oceania" },
  { code: "JP", name: "Japan", region: "Asia" },
  { code: "CN", name: "China", region: "Asia" },
  { code: "IN", name: "India", region: "Asia" },
  { code: "BR", name: "Brazil", region: "South America" },
  { code: "DE", name: "Germany", region: "Europe" },
  { code: "FR", name: "France", region: "Europe" },
];

export default function LoginPage() {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [isSetupMode, setIsSetupMode] = useState(false);
  const [userProfile, setUserProfile] = useState<any>(null);
  const [jurisdiction, setJurisdiction] = useState("US");
  const [companyName, setCompanyName] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    // Check if user is already logged in
    checkUser();

    // Handle OAuth callback
    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange(async (event, session) => {
      if (event === "SIGNED_IN" && session) {
        const user = session.user;

        // Check if user profile exists in our database
        const { data: profile, error } = await supabase
          .from("users")
          .select("*")
          .eq("id", user.id)
          .single();

        if (error && error.code === "PGRST116") {
          // User doesn't exist, set up profile
          setUserProfile(user);
          setIsSetupMode(true);
        } else if (profile) {
          // User exists, redirect to dashboard
          router.push("/");
        }
      }
    });

    return () => subscription.unsubscribe();
  }, [router]);

  const checkUser = async () => {
    const {
      data: { session },
    } = await supabase.auth.getSession();
    if (session) {
      router.push("/");
    }
  };

  const handleGitHubLogin = async () => {
    try {
      console.log("handleGitHubLogin");
      setIsLoading(true);
      setError("");

      const { error } = await supabase.auth.signInWithOAuth({
        provider: "github",
        options: {
          redirectTo: `${window.location.origin}/login`,
          scopes: "user:email read:org repo",
        },
      });

      if (error) {
        console.error(error);
        setError(error.message);
      }
    } catch (err) {
      console.error(err);
      setError("An unexpected error occurred");
    } finally {
      setIsLoading(false);
    }
  };

  const handleCompleteSetup = async () => {
    if (!userProfile || !jurisdiction) {
      setError("Please select a jurisdiction");
      return;
    }

    try {
      setIsLoading(true);
      setError("");

      // Create user profile in our database
      const { error } = await supabase.from("users").insert({
        id: userProfile.id,
        email: userProfile.email,
        full_name:
          userProfile.user_metadata?.full_name ||
          userProfile.user_metadata?.name ||
          "",
        avatar_url: userProfile.user_metadata?.avatar_url || "",
        jurisdiction: jurisdiction,
        company_name: companyName || null,
        role: "user",
        status: "active",
        credits: 10,
        plan_tier: "free",
      });

      if (error) {
        console.error(error);
        throw error;
      }

      // Redirect to dashboard
      router.push("/");
    } catch (err: any) {
      console.error(err);
      setError(err.message || "Failed to complete setup");
    } finally {
      setIsLoading(false);
    }
  };

  if (isSetupMode && userProfile) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <div className="max-w-md w-full space-y-6">
          {/* Header */}
          <div className="text-center">
            <div className="h-12 w-12 bg-blue-600 rounded-lg flex items-center justify-center mx-auto mb-4">
              <span className="text-white font-bold text-xl">J</span>
            </div>
            <h1 className="text-2xl font-bold text-gray-900">
              Welcome to Justice Gang!
            </h1>
            <p className="text-gray-600">Let's complete your profile setup</p>
          </div>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <CheckCircle className="h-5 w-5 text-green-600" />
                <span>GitHub Account Connected</span>
              </CardTitle>
              <CardDescription>
                {userProfile.email} •{" "}
                {userProfile.user_metadata?.full_name ||
                  userProfile.user_metadata?.name ||
                  "GitHub User"}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Jurisdiction Selection */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Primary Jurisdiction *
                </label>
                <select
                  value={jurisdiction}
                  onChange={(e) => setJurisdiction(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  required
                >
                  <option value="">Select your primary jurisdiction</option>
                  {jurisdictions.map((j) => (
                    <option key={j.code} value={j.code}>
                      {j.name} ({j.region})
                    </option>
                  ))}
                </select>
                <p className="text-xs text-gray-500 mt-1">
                  This helps us provide relevant compliance guidance
                </p>
              </div>

              {/* Company Name */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Company Name (Optional)
                </label>
                <Input
                  type="text"
                  placeholder="Enter your company name"
                  value={companyName}
                  onChange={(e) => setCompanyName(e.target.value)}
                />
              </div>

              {/* Plan Information */}
              <div className="bg-blue-50 p-3 rounded-lg">
                <h3 className="font-medium text-blue-900 mb-1">
                  Free Plan Features
                </h3>
                <ul className="text-sm text-blue-700 space-y-1">
                  <li>• 10 free compliance analysis credits</li>
                  <li>• Basic repository scanning</li>
                  <li>• AI-powered compliance assistant</li>
                  <li>• Community support</li>
                </ul>
              </div>

              {error && (
                <div className="bg-red-50 border border-red-200 rounded-md p-3">
                  <p className="text-sm text-red-600">{error}</p>
                </div>
              )}

              <Button
                onClick={handleCompleteSetup}
                disabled={isLoading || !jurisdiction}
                className="w-full"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Setting up your account...
                  </>
                ) : (
                  <>
                    <Shield className="h-4 w-4 mr-2" />
                    Complete Setup
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
      <div className="max-w-md w-full space-y-6">
        {/* Header */}
        <div className="text-center">
          <div className="h-12 w-12 bg-blue-600 rounded-lg flex items-center justify-center mx-auto mb-4">
            <span className="text-white font-bold text-xl">J</span>
          </div>
          <h1 className="text-2xl font-bold text-gray-900">Justice Gang</h1>
          <p className="text-gray-600">AI-Powered Compliance Guardian</p>
        </div>

        {/* Login Card */}
        <Card>
          <CardHeader>
            <CardTitle>Sign in to your account</CardTitle>
            <CardDescription>
              Use your GitHub account to get started with automated compliance
              analysis
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {/* GitHub Login Button */}
              <Button
                onClick={handleGitHubLogin}
                disabled={isLoading}
                className="w-full bg-gray-900 hover:bg-gray-800 text-white"
                size="lg"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                    Connecting...
                  </>
                ) : (
                  <>
                    <Github className="h-5 w-5 mr-2" />
                    Continue with GitHub
                  </>
                )}
              </Button>

              {error && (
                <div className="bg-red-50 border border-red-200 rounded-md p-3">
                  <p className="text-sm text-red-600">{error}</p>
                </div>
              )}

              {/* Features */}
              <div className="pt-4 border-t border-gray-200">
                <h3 className="font-medium text-gray-900 mb-3">
                  What you'll get:
                </h3>
                <div className="space-y-2">
                  <div className="flex items-center space-x-2">
                    <Shield className="h-4 w-4 text-blue-600" />
                    <span className="text-sm text-gray-700">
                      Automated compliance analysis
                    </span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <MapPin className="h-4 w-4 text-blue-600" />
                    <span className="text-sm text-gray-700">
                      Geo-specific regulatory guidance
                    </span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Building className="h-4 w-4 text-blue-600" />
                    <span className="text-sm text-gray-700">
                      Repository integration & monitoring
                    </span>
                  </div>
                </div>
              </div>

              {/* Available Jurisdictions */}
              <div className="pt-4 border-t border-gray-200">
                <h3 className="font-medium text-gray-900 mb-3">
                  Supported Jurisdictions:
                </h3>
                <div className="flex flex-wrap gap-1">
                  {jurisdictions.slice(0, 6).map((j) => (
                    <Badge key={j.code} variant="outline" className="text-xs">
                      {j.code}
                    </Badge>
                  ))}
                  <Badge variant="outline" className="text-xs">
                    +{jurisdictions.length - 6} more
                  </Badge>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Footer */}
        <div className="text-center text-sm text-gray-500">
          By signing in, you agree to our Terms of Service and Privacy Policy
        </div>
      </div>
    </div>
  );
}
