"use client";

import { useEffect, useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import {
  MapPin,
  Bell,
  TrendingUp,
  Shield,
  Clock,
  AlertTriangle,
  CheckCircle,
  XCircle,
  FolderGit2,
  BarChart3,
  Plus,
  ExternalLink,
  Github,
  X,
} from "lucide-react";
import { authHelpers, UserProfile } from "@/lib/auth";
import { useRouter } from "next/navigation";
import { Octokit } from "@octokit/core";
import { supabase } from "@/lib/supabase";

interface GitHubRepo {
  id: number;
  node_id: string;
  name: string;
  full_name: string;
  description: string | null;
  private: boolean;
  html_url: string;
  updated_at: string | null;
  language: string | null;
}

interface ComplianceReview {
  id: string;
  feature: string;
  service: string;
  timeAgo: string;
  status: "needs_review" | "compliant" | "non_compliant";
  confidence: number;
}

const mockReviews: ComplianceReview[] = [
  {
    id: "1",
    feature: "User Location Tracking",
    service: "mobile-app",
    timeAgo: "5 min ago",
    status: "needs_review",
    confidence: 87,
  },
  {
    id: "2",
    feature: "Payment Gateway",
    service: "web-platform",
    timeAgo: "1 hour ago",
    status: "compliant",
    confidence: 95,
  },
  {
    id: "3",
    feature: "Age Verification",
    service: "user-service",
    timeAgo: "2 hours ago",
    status: "non_compliant",
    confidence: 92,
  },
  {
    id: "4",
    feature: "Data Export",
    service: "api-gateway",
    timeAgo: "3 hours ago",
    status: "compliant",
    confidence: 89,
  },
];

const getStatusIcon = (status: ComplianceReview["status"]) => {
  switch (status) {
    case "compliant":
      return <CheckCircle className="h-4 w-4 text-green-600" />;
    case "non_compliant":
      return <XCircle className="h-4 w-4 text-red-600" />;
    case "needs_review":
      return <AlertTriangle className="h-4 w-4 text-yellow-600" />;
  }
};

const getStatusColor = (status: ComplianceReview["status"]) => {
  switch (status) {
    case "compliant":
      return "bg-green-100 text-green-800";
    case "non_compliant":
      return "bg-red-100 text-red-800";
    case "needs_review":
      return "bg-yellow-100 text-yellow-800";
  }
};

const getStatusText = (status: ComplianceReview["status"]) => {
  switch (status) {
    case "compliant":
      return "Compliant";
    case "non_compliant":
      return "Non-Compliant";
    case "needs_review":
      return "Needs Review";
  }
};

export default function Dashboard() {
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [lastScan] = useState("2 minutes ago");
  const [isLoading, setIsLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [githubRepos, setGithubRepos] = useState<GitHubRepo[]>([]);
  const router = useRouter();

  useEffect(() => {
    async function checkSessionAndLoadProfile() {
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
        console.error("Error loading user data:", error);
        router.push("/login");
      } finally {
        setIsLoading(false);
      }
    }
    checkSessionAndLoadProfile();
  }, [router]);

  if (isLoading) {
    return (
      <div className="flex-1 bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="h-8 w-8 bg-blue-600 rounded-lg flex items-center justify-center mx-auto mb-4">
            <span className="text-white font-bold text-lg">J</span>
          </div>
          <p className="text-gray-600">Loading your dashboard...</p>
        </div>
      </div>
    );
  }

  if (!userProfile) {
    return null; // Will redirect to login
  }

  const handleAddRepository = async () => {
    setIsLoading(true);
    setIsModalOpen(true);

    try {
      const session = await supabase.auth.getSession();
      if (session.data.session) {
        const ghToken = session.data.session.provider_token;

        const octokit = new Octokit({ auth: ghToken });
        const { data: repos } = await octokit.request("GET /user/repos", {
          per_page: 100,
          affiliation: "owner,collaborator,organization_member",
          sort: "updated",
        });

        if (repos) {
          setGithubRepos(repos);
        }
      }
    } catch (error) {
      console.error("Error fetching GitHub repositories:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectRepository = async (repo: GitHubRepo) => {
    try {
      const user = await supabase.auth.getUser();
      if (!user.data.user) {
        console.error("No user found");
        return;
      }

      // Check if repository already exists
      const { data: existingRepo } = await supabase
        .from("repositories")
        .select("*")
        .eq("user_id", user.data.user.id)
        .eq("name", repo.name)
        .single();

      if (existingRepo) {
        console.log("Repository already exists");
        setIsModalOpen(false);
        router.push("/repositories");
        return;
      }

      // Add repository to Supabase
      const { data, error } = await supabase
        .from("repositories")
        .insert([
          {
            user_id: user.data.user.id,
            name: repo.name,
          },
        ])
        .select()
        .single();

      if (error) {
        console.error("Error adding repository:", error);
        return;
      }

      // Add to local state
      const newRepo: GitHubRepo = {
        id: data.id,
        node_id: data.node_id,
        name: data.name,
        full_name: data.full_name,
        description: data.description,
        private: data.private,
        html_url: data.html_url,
        updated_at: data.updated_at,
        language: data.language,
      };

      setGithubRepos((prev) => [...prev, newRepo]);
      setIsModalOpen(false);

      // Refresh the page to show the new repository
      router.push("/repositories");
    } catch (error) {
      console.error("Error selecting repository:", error);
    }
  };

  return (
    <div className="flex-1 bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-8 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <h1 className="text-2xl font-bold text-gray-900">
              Justice Gang Dashboard
            </h1>
            <div className="flex items-center space-x-2 text-gray-600">
              <MapPin className="h-4 w-4" />
              <span>{userProfile.jurisdiction}</span>
            </div>
          </div>
          <div className="flex items-center space-x-4">
            <Button variant="ghost" size="icon" className="relative">
              <Bell className="h-5 w-5" />
              <div className="absolute -top-1 -right-1 h-3 w-3 bg-red-500 rounded-full"></div>
            </Button>
            <div className="flex items-center space-x-3">
              <div className="h-8 w-8 bg-gray-300 rounded-full"></div>
              <div>
                <p className="text-sm font-medium text-gray-900">
                  {userProfile.full_name || userProfile.email.split("@")[0]}
                </p>
                <p className="text-xs text-gray-500">{userProfile.email}</p>
              </div>
              <Button variant="ghost" size="icon">
                <ExternalLink className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>
        <div className="mt-2 text-sm text-gray-600">
          Last scan completed <span className="font-medium">{lastScan}</span> •{" "}
          {userProfile.credits} credits remaining
        </div>
      </div>

      {/* Main Content */}
      <div className="p-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-gray-900 mb-2">
            Welcome back,{" "}
            {userProfile.full_name?.split(" ")[0] ||
              userProfile.email.split("@")[0]}
            !
          </h2>
          <p className="text-lg text-gray-600">
            Here's your geo-compliance overview for {userProfile.jurisdiction}.
          </p>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="pb-2">
              <CardDescription className="flex items-center space-x-2">
                <FolderGit2 className="h-4 w-4 text-gray-500" />
                <span>Total Repositories</span>
              </CardDescription>
              <CardTitle className="text-3xl">12</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center text-sm text-green-600">
                <TrendingUp className="h-4 w-4 mr-1" />
                +2 this month
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardDescription className="flex items-center space-x-2">
                <Shield className="h-4 w-4 text-gray-500" />
                <span>Compliance Score</span>
              </CardDescription>
              <CardTitle className="text-3xl text-blue-600">94%</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center text-sm text-green-600">
                <TrendingUp className="h-4 w-4 mr-1" />
                +3% this week
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardDescription className="flex items-center space-x-2">
                <Clock className="h-4 w-4 text-gray-500" />
                <span>Active Reviews</span>
              </CardDescription>
              <CardTitle className="text-3xl text-orange-600">8</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-sm text-gray-600">2 pending</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardDescription className="flex items-center space-x-2">
                <AlertTriangle className="h-4 w-4 text-gray-500" />
                <span>Issues Flagged</span>
              </CardDescription>
              <CardTitle className="text-3xl text-red-600">3</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-sm text-red-600">-5 resolved</div>
            </CardContent>
          </Card>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          {/* Compliance Trends Chart */}
          <Card>
            <CardHeader>
              <CardTitle>Compliance Trends</CardTitle>
              <CardDescription>
                Monthly compliance rate analysis
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {["January", "February", "March", "April", "May", "June"].map(
                  (month, index) => (
                    <div key={month} className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="font-medium">{month}</span>
                        <span className="text-gray-500">
                          94% Compliant, 6% Flagged
                        </span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-green-500 h-2 rounded-full"
                          style={{ width: "94%" }}
                        ></div>
                      </div>
                    </div>
                  )
                )}
                <div className="flex space-x-4 text-xs">
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 bg-green-500 rounded"></div>
                    <span>Compliant</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 bg-red-500 rounded"></div>
                    <span>Flagged</span>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Recent Reviews */}
          <Card>
            <CardHeader>
              <CardTitle>Recent Reviews</CardTitle>
              <CardDescription>Latest compliance assessments</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {mockReviews.map((review) => (
                  <div
                    key={review.id}
                    className="flex items-center space-x-3 p-3 rounded-lg hover:bg-gray-50"
                  >
                    {getStatusIcon(review.status)}
                    <div className="flex-1">
                      <div className="flex items-center space-x-2">
                        <span className="font-medium text-sm">
                          {review.feature}
                        </span>
                        <Badge variant="outline" className="text-xs">
                          {review.service}
                        </Badge>
                      </div>
                      <div className="text-xs text-gray-500">
                        {review.timeAgo} • Confidence: {review.confidence}%
                      </div>
                    </div>
                    <Badge className={getStatusColor(review.status)}>
                      {getStatusText(review.status)}
                    </Badge>
                  </div>
                ))}
                <Button variant="outline" className="w-full">
                  View All Reviews
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
        {/* Repository Selection Modal */}
        {isModalOpen && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-6 w-full max-w-4xl max-h-[80vh] overflow-hidden">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold">
                  Select Repository to Add
                </h2>
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={() => setIsModalOpen(false)}
                >
                  <X className="h-4 w-4" />
                </Button>
              </div>

              {isLoading ? (
                <div className="flex items-center justify-center py-8">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                  <span className="ml-2">Loading repositories...</span>
                </div>
              ) : (
                <div className="space-y-3 max-h-[60vh] overflow-y-auto">
                  {githubRepos.map((repo) => (
                    <div
                      key={repo.id}
                      className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50 cursor-pointer"
                      onClick={() => handleSelectRepository(repo)}
                    >
                      <div className="flex items-center space-x-3">
                        <Github className="h-6 w-6 text-gray-600" />
                        <div>
                          <h3 className="font-medium text-gray-900">
                            {repo.name}
                          </h3>
                          <p className="text-sm text-gray-500">
                            {repo.full_name}
                          </p>
                          {repo.description && (
                            <p className="text-sm text-gray-600 mt-1">
                              {repo.description}
                            </p>
                          )}
                          <div className="flex items-center space-x-2 mt-2">
                            {repo.language && (
                              <Badge variant="outline" className="text-xs">
                                {repo.language}
                              </Badge>
                            )}
                            {repo.private && (
                              <Badge variant="outline" className="text-xs">
                                Private
                              </Badge>
                            )}
                            <span className="text-xs text-gray-500">
                              Updated:{" "}
                              {repo.updated_at
                                ? new Date(repo.updated_at).toLocaleDateString()
                                : "Unknown"}
                            </span>
                          </div>
                        </div>
                      </div>
                      <Button size="sm" variant="outline">
                        Add Repository
                      </Button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex space-x-4">
              <Button
                className="flex items-center space-x-2"
                onClick={handleAddRepository}
              >
                <FolderGit2 className="h-4 w-4" />
                <span>Connect Repository</span>
              </Button>
              <Button variant="outline" className="flex items-center space-x-2">
                <CheckCircle className="h-4 w-4" />
                <span>Review Pending</span>
              </Button>
              <Button variant="outline" className="flex items-center space-x-2">
                <BarChart3 className="h-4 w-4" />
                <span>View Analytics</span>
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
