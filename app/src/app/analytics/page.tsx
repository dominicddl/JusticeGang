"use client";

import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import {
  MapPin,
  Bell,
  FileText,
  ExternalLink,
  BarChart3,
  TrendingUp,
  Download,
} from "lucide-react";
import { downloadCsv, jsonToCsv } from "utils/downloadCsv";
import { supabase } from "@/lib/supabase";

export default function AnalyticsPage() {
  const handleDownloadCsv = async () => {
    const user = await supabase.auth.getUser();

    const data = await supabase
      .from("code_features")
      .select(
        "feature_name, feature_description, category, compliance_flag, reasoning, confidence_score, jurisdiction, related_regulations, evidence, excerpt, github_repository, pr_name, created_at"
      )
      .eq("user_id", user.data.user?.id);
    if (data.data) {
      downloadCsv(data.data, "analytics");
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
              <span>San Francisco, United States</span>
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
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-gray-900 mb-2">Analytics</h2>
          <p className="text-lg text-gray-600">
            Comprehensive compliance analytics and reporting.
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <BarChart3 className="h-5 w-5" />
              <span>Analytics Dashboard</span>
            </CardTitle>
            <CardDescription>
              Detailed insights into your compliance performance
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="text-center py-12">
              <BarChart3 className="h-16 w-16 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Analytics Coming Soon
              </h3>
              <p className="text-gray-500 mb-4">
                Advanced analytics and reporting features are under development.
              </p>
              <Button variant="outline" onClick={() => handleDownloadCsv()}>
                <Download className="h-4 w-4 mr-2" />
                Export Data
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
