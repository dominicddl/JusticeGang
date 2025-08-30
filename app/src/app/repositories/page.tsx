"use client";

import { useState, useEffect, useMemo } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  MapPin,
  Bell,
  FolderGit2,
  Settings,
  ExternalLink,
  Search,
  Plus,
  AlertTriangle,
  CheckCircle,
  XCircle,
  Clock,
  Download,
  X,
  Github,
} from "lucide-react";
import { supabase } from "@/lib/supabase";
import { downloadCsv, jsonToCsv } from "utils/downloadCsv";
import { Octokit } from "@octokit/core";

interface Repository {
  id: string;
  name: string;
  fullName: string;
  lastScan: string;
  status:
    | "connected"
    | "needs_review"
    | "compliant"
    | "non_compliant"
    | "not_connected";
  prs: number;
  issues: number;
  isConnected: boolean;
}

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

const mockRepositories: Repository[] = [
  {
    id: "1",
    name: "mobile-app",
    fullName: "acme-corp/mobile-app",
    lastScan: "5 minutes ago",
    status: "needs_review",
    prs: 3,
    issues: 2,
    isConnected: true,
  },
  {
    id: "2",
    name: "web-platform",
    fullName: "acme-corp/web-platform",
    lastScan: "1 hour ago",
    status: "compliant",
    prs: 1,
    issues: 0,
    isConnected: true,
  },
  {
    id: "3",
    name: "api-gateway",
    fullName: "acme-corp/api-gateway",
    lastScan: "3 hours ago",
    status: "non_compliant",
    prs: 2,
    issues: 4,
    isConnected: true,
  },
  {
    id: "4",
    name: "user-service",
    fullName: "acme-corp/user-service",
    lastScan: "Never",
    status: "not_connected",
    prs: 0,
    issues: 0,
    isConnected: false,
  },
];

const getStatusIcon = (status: Repository["status"]) => {
  switch (status) {
    case "compliant":
      return <CheckCircle className="h-4 w-4 text-green-600" />;
    case "non_compliant":
      return <XCircle className="h-4 w-4 text-red-600" />;
    case "needs_review":
      return <AlertTriangle className="h-4 w-4 text-orange-600" />;
    case "not_connected":
      return <Clock className="h-4 w-4 text-gray-400" />;
    default:
      return <Clock className="h-4 w-4 text-gray-400" />;
  }
};

const getStatusColor = (status: Repository["status"]) => {
  switch (status) {
    case "compliant":
      return "bg-green-100 text-green-800";
    case "non_compliant":
      return "bg-red-100 text-red-800";
    case "needs_review":
      return "bg-orange-100 text-orange-800";
    case "not_connected":
      return "bg-gray-100 text-gray-800";
    default:
      return "bg-gray-100 text-gray-800";
  }
};

const getStatusText = (status: Repository["status"]) => {
  switch (status) {
    case "compliant":
      return "Compliant";
    case "non_compliant":
      return "Non-Compliant";
    case "needs_review":
      return "Needs Review";
    case "not_connected":
      return "Not Connected";
    default:
      return "Unknown";
  }
};

export default function RepositoriesPage() {
  const [userLocation] = useState("San Francisco, United States");
  const [searchQuery, setSearchQuery] = useState("");
  const [repositories, setRepositories] =
    useState<Repository[]>(mockRepositories);
  const [filteredRepositories, setFilteredRepositories] =
    useState<Repository[]>(repositories);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [githubRepos, setGithubRepos] = useState<GitHubRepo[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    async function fetchRepositories() {
      const user = await supabase.auth.getUser();

      const repositories = await supabase
        .from("repositories")
        .select("*")
        .eq("user_id", user.data.user?.id);
      console.log(user.data.user?.id);
      console.log(repositories);
      if (repositories.data) {
        const newRepos: Repository[] = [];
        for (const repository of repositories.data) {
          newRepos.push({
            id: repository.id,
            name: repository.name,
            fullName: "dominicddl/" + repository.name,
            lastScan: "2025-08-31",
            status: "needs_review",
            prs: 9,
            issues: 2,
            isConnected: true,
          });
        }
        setRepositories([...newRepos, ...mockRepositories]);
        console.log(repositories.data);
      }
    }
    fetchRepositories();
  }, []);

  useEffect(() => {
    setFilteredRepositories(
      repositories.filter(
        (repo) =>
          repo.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
          repo.fullName.toLowerCase().includes(searchQuery.toLowerCase())
      )
    );
  }, [repositories, searchQuery]);
  console.log(filteredRepositories);
  const handleDownloadCsv = async (repository: Repository) => {
    const repo_name = repository.name;
    const repo_data = await supabase
      .from("code_features")
      .select(
        "feature_name, feature_description, category, compliance_flag, reasoning, confidence_score, jurisdiction, related_regulations, evidence, excerpt, github_repository, pr_name, created_at"
      )
      .eq("github_repository", repo_name);

    if (repo_data.data) {
      downloadCsv(repo_data.data, repo_name);
    }
  };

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
      const newRepo: Repository = {
        id: data.id,
        name: data.name,
        fullName: data.full_name,
        lastScan: "Never",
        status: "needs_review",
        prs: 0,
        issues: 0,
        isConnected: true,
      };

      setRepositories((prev) => [...prev, newRepo]);
      setIsModalOpen(false);

      // Refresh the page to show the new repository
      window.location.reload();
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
              <span>{userLocation}</span>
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
                <p className="text-sm font-medium text-gray-900">Alex Chen</p>
                <p className="text-xs text-gray-500">test@test</p>
              </div>
              <Button variant="ghost" size="icon">
                <ExternalLink className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="p-8">
        {/* Page Header */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-gray-900 mb-2">
            Repository Management
          </h2>
          <p className="text-lg text-gray-600">
            Connect and configure your GitHub repositories for compliance
            monitoring.
          </p>
        </div>

        {/* Add Repository Button */}
        <div className="flex justify-end mb-6">
          <Button
            className="flex items-center space-x-2"
            onClick={handleAddRepository}
          >
            <Plus className="h-4 w-4" />
            <span>Add Repository</span>
          </Button>
        </div>

        {/* Connected Repositories */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Connected Repositories</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {filteredRepositories.map((repo: Repository) => (
                <div
                  key={repo.id}
                  className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50"
                >
                  <div className="flex items-center space-x-4">
                    <FolderGit2 className="h-8 w-8 text-gray-400" />
                    <div>
                      <div className="flex items-center space-x-2 mb-1">
                        <h3 className="font-medium text-gray-900">
                          {repo.fullName}
                        </h3>
                        <Badge variant="outline" className="text-xs">
                          {repo.prs} PRs
                        </Badge>
                        <Badge variant="outline" className="text-xs">
                          {repo.issues} Issues
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-500">
                        Last scan: {repo.lastScan}
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center space-x-4">
                    {repo.isConnected ? (
                      <>
                        <Badge className={getStatusColor(repo.status)}>
                          {getStatusIcon(repo.status)}
                          {getStatusText(repo.status)}
                        </Badge>
                        <Button
                          variant="ghost"
                          onClick={() => handleDownloadCsv(repo)}
                        >
                          <Download className="h-4 w-4" />
                        </Button>
                        <Button variant="ghost" size="icon">
                          <Settings className="h-4 w-4" />
                        </Button>
                      </>
                    ) : (
                      <>
                        <Badge className="bg-orange-100 text-orange-800">
                          <AlertTriangle className="h-4 w-4 mr-1" />
                          Needs Review
                        </Badge>
                        <Button size="sm">Connect</Button>
                      </>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Setup GitHub Integration */}
        <Card>
          <CardHeader>
            <CardTitle>Setup GitHub Integration</CardTitle>
            <CardDescription>
              Follow these steps to connect your repositories and start
              monitoring
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              <div className="flex items-start space-x-4">
                <div className="flex-shrink-0 w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                  <span className="text-blue-600 font-semibold text-sm">1</span>
                </div>
                <div>
                  <h3 className="font-medium text-gray-900 mb-1">
                    Install GitHub App
                  </h3>
                  <p className="text-gray-600">
                    Grant Justice Gang access to your repositories
                  </p>
                </div>
              </div>

              <div className="flex items-start space-x-4">
                <div className="flex-shrink-0 w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                  <span className="text-blue-600 font-semibold text-sm">2</span>
                </div>
                <div>
                  <h3 className="font-medium text-gray-900 mb-1">
                    Configure Webhooks
                  </h3>
                  <p className="text-gray-600">
                    Automatic triggers for pull request analysis
                  </p>
                </div>
              </div>

              <div className="flex items-start space-x-4">
                <div className="flex-shrink-0 w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                  <span className="text-blue-600 font-semibold text-sm">3</span>
                </div>
                <div>
                  <h3 className="font-medium text-gray-900 mb-1">
                    Start Monitoring
                  </h3>
                  <p className="text-gray-600">
                    Real-time compliance detection begins
                  </p>
                </div>
              </div>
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
    </div>
  );
}
