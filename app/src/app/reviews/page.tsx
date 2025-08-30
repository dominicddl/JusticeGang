"use client";

import { useEffect, useMemo, useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  MapPin,
  Bell,
  Shield,
  ExternalLink,
  AlertTriangle,
  CheckCircle,
  XCircle,
  Clock,
  Eye,
  FileText,
  Globe,
  Building2,
  Download,
} from "lucide-react";
import { supabase } from "@/lib/supabase";
import { downloadCsv, jsonToCsv } from "utils/downloadCsv";

interface ComplianceReview {
  id: string;
  feature: string;
  service: string;
  prNumber: string;
  date: string;
  status: "needs_review" | "compliant" | "non_compliant";
  confidence: number;
  description: string;
  geoRequirements: string[];
  prLink?: string;
}

const mockReviews: ComplianceReview[] = [
  {
    id: "1",
    feature: "User Location Tracking",
    service: "mobile-app",
    prNumber: "PR #156",
    date: "15/01/2025, 18:30:00",
    status: "needs_review",
    confidence: 87,
    description:
      "Feature collects precise GPS coordinates which may require consent mechanisms under EU GDPR and California CCPA. Additionally, location data storage and processing rules vary by jurisdiction.",
    geoRequirements: [
      "EU GDPR consent mechanisms",
      "California CCPA disclosure",
      "Data retention policies",
    ],
    prLink: "https://github.com/acme-corp/mobile-app/pull/156",
  },
  {
    id: "2",
    feature: "Payment Gateway Integration",
    service: "web-platform",
    prNumber: "PR #89",
    date: "15/01/2025, 17:15:00",
    status: "compliant",
    confidence: 95,
    description:
      "Payment processing implementation follows standard PCI DSS compliance and does not involve geo-specific regulatory requirements beyond standard financial regulations.",
    geoRequirements: [],
    prLink: "https://github.com/acme-corp/web-platform/pull/89",
  },
  {
    id: "3",
    feature: "Age Verification System",
    service: "user-service",
    prNumber: "PR #203",
    date: "15/01/2025, 16:45:00",
    status: "non_compliant",
    confidence: 92,
    description:
      "Age verification implementation lacks jurisdiction-specific requirements. Missing compliance for South Korea's Youth Protection Act (under 14 verification), Indonesia's Child Protection Law, and EU Digital Services Act age verification standards.",
    geoRequirements: [
      "South Korea Youth Protection Act",
      "Indonesia Child Protection Law",
      "EU Digital Services Act",
      "US COPPA compliance",
    ],
    prLink: "https://github.com/acme-corp/user-service/pull/203",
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

export default function ReviewsPage() {
  const [userLocation] = useState("San Francisco, United States");
  const [activeFilter, setActiveFilter] = useState<
    "all" | "needs_review" | "non_compliant" | "compliant"
  >("all");
  const [reviews, setReviews] = useState<ComplianceReview[]>(mockReviews);
  const [filteredReviews, setFilteredReviews] =
    useState<ComplianceReview[]>(reviews);

  useEffect(() => {
    async function fetchReviews() {
      const user = await supabase.auth.getUser();
      const reviews = await supabase
        .from("code_features")
        .select("*")
        .eq("user_id", user.data.user?.id);
      if (reviews.data) {
        const newReviews: ComplianceReview[] = [];
        for (const review of reviews.data) {
          newReviews.push({
            id: review.id,
            feature: review.feature_name,
            service: review.github_repository,
            prNumber: review.pr_name,
            date: new Date(review.created_at).toLocaleString(),
            status: review.compliance_flag,
            confidence: review.confidence_score,
            description: String(review.reasoning).substring(0, 100) + "...",
            geoRequirements: review.related_regulations,
            prLink: review.pr_link,
          });
        }
        setReviews([...newReviews, ...mockReviews]);
        console.log(reviews.data);
      }
    }
    fetchReviews();
  }, []);

  useEffect(() => {
    setFilteredReviews(
      activeFilter === "all"
        ? reviews
        : reviews.filter((review) => review.status === activeFilter)
    );
  }, [reviews, activeFilter]);

  const getFilterCount = (status: ComplianceReview["status"] | "all") => {
    if (status === "all") return reviews.length;
    return reviews.filter((review) => review.status === status).length;
  };

  const handleDownloadCsv = async (review: ComplianceReview) => {
    const filename = review.service + "_" + review.prNumber;
    const review_data = await supabase
      .from("code_features")
      .select(
        "feature_name, feature_description, category, compliance_flag, reasoning, confidence_score, jurisdiction, related_regulations, evidence, excerpt, github_repository, pr_name, created_at"
      )
      .eq("id", review.id);
    if (review_data.data) {
      downloadCsv(review_data.data, filename);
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
            Compliance Reviews
          </h2>
          <p className="text-lg text-gray-600">
            AI-powered analysis of geo-specific compliance requirements.
          </p>
        </div>

        {/* Filter Buttons */}
        <div className="flex space-x-2 mb-6">
          <Button
            variant={activeFilter === "all" ? "default" : "outline"}
            onClick={() => setActiveFilter("all")}
          >
            All Reviews ({getFilterCount("all")})
          </Button>
          <Button
            variant={activeFilter === "needs_review" ? "default" : "outline"}
            onClick={() => setActiveFilter("needs_review")}
          >
            Needs Review ({getFilterCount("needs_review")})
          </Button>
          <Button
            variant={activeFilter === "non_compliant" ? "default" : "outline"}
            onClick={() => setActiveFilter("non_compliant")}
          >
            Non-Compliant ({getFilterCount("non_compliant")})
          </Button>
          <Button
            variant={activeFilter === "compliant" ? "default" : "outline"}
            onClick={() => setActiveFilter("compliant")}
          >
            Compliant ({getFilterCount("compliant")})
          </Button>
        </div>

        {/* Reviews List */}
        <div className="space-y-6">
          {filteredReviews.map((review) => (
            <Card key={review.id} className="hover:shadow-md transition-shadow">
              <CardContent className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-start space-x-4">
                    {getStatusIcon(review.status)}
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-2">
                        <h3 className="text-lg font-semibold text-gray-900">
                          {review.feature}
                        </h3>
                        <Badge variant="outline" className="text-sm">
                          {review.service}
                        </Badge>
                        {review.prLink && (
                          <Badge variant="outline" className="text-sm">
                            {review.prNumber}
                          </Badge>
                        )}
                      </div>
                      <div className="text-sm text-gray-500 mb-3">
                        {review.date} • Confidence: {review.confidence}%
                      </div>
                      <p className="text-gray-700 mb-4">{review.description}</p>

                      {/* Geo-Specific Requirements */}
                      {review.geoRequirements.length > 0 && (
                        <div className="mb-4">
                          <h4 className="text-sm font-medium text-gray-700 mb-2">
                            Geo-Specific Requirements:
                          </h4>
                          <div className="flex flex-wrap gap-2">
                            {review.geoRequirements.map((req, index) => (
                              <Badge
                                key={index}
                                variant="secondary"
                                className="text-xs"
                              >
                                <Globe className="h-3 w-3 mr-1" />
                                {req}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>

                  <div className="flex items-center space-x-3">
                    <Badge className={getStatusColor(review.status)}>
                      {getStatusText(review.status)}
                    </Badge>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => handleDownloadCsv(review)}
                    >
                      <Download className="h-4 w-4 mr-2" />
                      Download
                    </Button>
                    <Button variant="outline" size="sm">
                      <Eye className="h-4 w-4 mr-2" />
                      View Details
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Empty State */}
        {filteredReviews.length === 0 && (
          <Card className="text-center py-12">
            <CardContent>
              <Shield className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                No reviews found
              </h3>
              <p className="text-gray-500 mb-4">
                {activeFilter === "all"
                  ? "No compliance reviews have been generated yet."
                  : `No reviews with status "${activeFilter.replace("_", " ")}" found.`}
              </p>
              <Button variant="outline">
                <FileText className="h-4 w-4 mr-2" />
                View All Reviews
              </Button>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
