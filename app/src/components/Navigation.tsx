"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import {
  BarChart3,
  FolderGit2,
  Shield,
  MessageSquare,
  FileText,
  Settings,
  HelpCircle,
  BookOpen,
  LogOut,
  RefreshCw,
  ChevronDown,
} from "lucide-react";
import { authHelpers, UserProfile } from "@/lib/auth";
import { supabase } from "@/lib/supabase";

const navigation = [
  { name: "Dashboard", href: "/", icon: BarChart3 },
  { name: "Repositories", href: "/repositories", icon: FolderGit2 },
  { name: "Compliance Reviews", href: "/reviews", icon: Shield },
  { name: "AI Assistant", href: "/chat", icon: MessageSquare },
  { name: "Analytics", href: "/analytics", icon: FileText },
  { name: "Settings", href: "/settings", icon: Settings },
];

export function Navigation() {
  const pathname = usePathname();
  const router = useRouter();
  const [isOrganizationOpen, setIsOrganizationOpen] = useState(false);
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadUserProfile();

    // Listen for auth state changes
    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((event, session) => {
      if (event === "SIGNED_OUT") {
        setUserProfile(null);
        router.push("/login");
      } else if (event === "SIGNED_IN" && session) {
        loadUserProfile();
      }
    });

    return () => subscription.unsubscribe();
  }, [router]);

  const loadUserProfile = async () => {
    try {
      const user = await authHelpers.getCurrentUser();
      if (!user) {
        router.push("/login");
        return;
      }

      const profile = await authHelpers.getUserProfile(user.id);
      if (!profile) {
        router.push("/login");
        return;
      }

      setUserProfile(profile);
    } catch (error) {
      console.error("Error loading user profile:", error);
      router.push("/login");
    } finally {
      setIsLoading(false);
    }
  };

  const handleSignOut = async () => {
    await authHelpers.signOut();
  };

  const getUserInitials = (name: string | null) => {
    if (!name) return "U";
    return name
      .split(" ")
      .map((n) => n[0])
      .join("")
      .toUpperCase()
      .slice(0, 2);
  };

  if (isLoading) {
    return (
      <div className="flex h-full w-64 flex-col bg-gray-50 border-r border-gray-200">
        <div className="flex h-16 items-center px-6 border-b border-gray-200">
          <div className="flex items-center space-x-3">
            <div className="h-8 w-8 bg-blue-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-lg">J</span>
            </div>
            <div>
              <h1 className="text-lg font-semibold text-gray-900">
                Justice Gang
              </h1>
              <p className="text-sm text-gray-500">Loading...</p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!userProfile) {
    return null; // Will redirect to login
  }

  return (
    <div className="flex h-full w-64 flex-col bg-gray-50 border-r border-gray-200">
      {/* Brand */}
      <div className="flex h-16 items-center px-6 border-b border-gray-200">
        <div className="flex items-center space-x-3">
          <div className="h-8 w-8 bg-blue-600 rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-lg">J</span>
          </div>
          <div>
            <h1 className="text-lg font-semibold text-gray-900">
              Justice Gang
            </h1>
            <p className="text-sm text-gray-500">Compliance Guardian</p>
          </div>
        </div>
      </div>

      {/* Organization/Jurisdiction Selector */}
      <div className="px-6 py-4 border-b border-gray-200">
        <div className="flex items-center space-x-3">
          <div className="h-8 w-8 bg-gray-800 rounded-full flex items-center justify-center">
            <span className="text-white text-sm">
              {userProfile.jurisdiction}
            </span>
          </div>
          <div className="flex-1">
            <p className="text-sm font-medium text-gray-900">
              {userProfile.company_name || "Personal Account"}
            </p>
            <button
              className="flex items-center text-xs text-gray-500 hover:text-gray-700"
              onClick={() => setIsOrganizationOpen(!isOrganizationOpen)}
            >
              Jurisdiction: {userProfile.jurisdiction}
              <ChevronDown className="h-3 w-3 ml-1" />
            </button>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-4 py-4 space-y-2">
        {navigation.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                "flex items-center space-x-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors",
                isActive
                  ? "bg-blue-50 text-blue-700 border border-blue-200"
                  : "text-gray-700 hover:bg-gray-100 hover:text-gray-900"
              )}
            >
              <item.icon className="h-5 w-5" />
              <span>{item.name}</span>
            </Link>
          );
        })}
      </nav>

      {/* Help Section */}
      <div className="px-4 py-4 border-t border-gray-200">
        <div className="bg-blue-50 rounded-lg p-4">
          <h3 className="text-sm font-medium text-blue-900 mb-2">Need Help?</h3>
          <p className="text-xs text-blue-700 mb-3">
            Check our documentation for setup guides and best practices.
          </p>
          <Button size="sm" variant="outline" className="w-full">
            <BookOpen className="h-3 w-3 mr-2" />
            View Documentation
          </Button>
        </div>
      </div>

      {/* User Profile */}
      <div className="px-4 py-4 border-t border-gray-200">
        <div className="flex items-center space-x-3">
          <Avatar className="h-8 w-8">
            <AvatarImage src={userProfile.avatar_url || undefined} />
            <AvatarFallback className="bg-gray-800 text-white text-sm">
              {getUserInitials(userProfile.full_name)}
            </AvatarFallback>
          </Avatar>
          <div className="flex-1">
            <p className="text-sm font-medium text-gray-900">
              {userProfile.full_name || userProfile.email.split("@")[0]}
            </p>
            <p className="text-xs text-gray-500 capitalize">
              {userProfile.role} • {userProfile.credits} credits
            </p>
          </div>
          <div className="flex space-x-1">
            <Button
              size="sm"
              variant="ghost"
              className="h-8 w-8 p-0"
              onClick={loadUserProfile}
            >
              <RefreshCw className="h-4 w-4" />
            </Button>
            <Button
              size="sm"
              variant="ghost"
              className="h-8 w-8 p-0"
              onClick={handleSignOut}
            >
              <LogOut className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
