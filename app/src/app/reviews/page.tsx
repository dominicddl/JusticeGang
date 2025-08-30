"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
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
  GitBranch,
  Loader2
} from "lucide-react"

interface CodeFeature {
  id: string
  feature_name: string
  feature_description: string
  category: string
  compliance_flag: 'required' | 'not_required' | 'needs_review'
  reasoning: string
  confidence_score: number
  related_regulations: string[]
  evidence?: string
  excerpt?: string
  github_username: string
  github_repository: string
  pr_name: string
  analysed_at: string
  analysis_version: string
  llm_model_used: string
  processing_time_ms: number
  created_at: string
  updated_at: string
}

interface ComplianceReview {
  id: string
  feature: string
  repository: string
  prName: string
  date: string
  status: 'needs_review' | 'compliant' | 'non_compliant' | 'pending'
  confidence: number
  description: string
  geoRequirements: string[]
  githubUsername: string
  githubRepository: string
  evidence?: string
  excerpt?: string
}

// Transform backend data to frontend format
const transformCodeFeatureToReview = (feature: CodeFeature): ComplianceReview => {
  // Map compliance_flag to status
  let status: ComplianceReview['status'] = 'pending'
  if (feature.compliance_flag === 'required') {
    status = 'non_compliant'
  } else if (feature.compliance_flag === 'not_required') {
    status = 'compliant'
  } else if (feature.compliance_flag === 'needs_review') {
    status = 'needs_review'
  }

  return {
    id: feature.id,
    feature: feature.feature_name,
    repository: `${feature.github_username}/${feature.github_repository}`,
    prName: feature.pr_name,
    date: new Date(feature.analysed_at || feature.created_at).toLocaleString(),
    status,
    confidence: Math.round(feature.confidence_score * 100),
    description: feature.reasoning || feature.feature_description,
    geoRequirements: feature.related_regulations || [],
    githubUsername: feature.github_username,
    githubRepository: feature.github_repository,
    evidence: feature.evidence,
    excerpt: feature.excerpt
  }
}

const getStatusIcon = (status: ComplianceReview['status']) => {
  switch (status) {
    case 'compliant':
      return <CheckCircle className="h-4 w-4 text-green-600" />
    case 'non_compliant':
      return <XCircle className="h-4 w-4 text-red-600" />
    case 'needs_review':
      return <AlertTriangle className="h-4 w-4 text-yellow-600" />
    case 'pending':
      return <Loader2 className="h-4 w-4 text-blue-600 animate-spin" />
  }
}

const getStatusColor = (status: ComplianceReview['status']) => {
  switch (status) {
    case 'compliant':
      return 'bg-green-100 text-green-800'
    case 'non_compliant':
      return 'bg-red-100 text-red-800'
    case 'needs_review':
      return 'bg-yellow-100 text-yellow-800'
    case 'pending':
      return 'bg-blue-100 text-blue-800'
  }
}

const getStatusText = (status: ComplianceReview['status']) => {
  switch (status) {
    case 'compliant':
      return 'Compliant'
    case 'non_compliant':
      return 'Non-Compliant'
    case 'needs_review':
      return 'Needs Review'
    case 'pending':
      return 'Analyzing...'
  }
}

export default function ReviewsPage() {
  const [userLocation] = useState("San Francisco, United States")
  const [activeFilter, setActiveFilter] = useState<'all' | 'needs_review' | 'non_compliant' | 'compliant' | 'pending'>('all')
  const [reviews, setReviews] = useState<ComplianceReview[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Fetch code features from backend
  const fetchCodeFeatures = async () => {
    try {
      // TODO: Replace with actual user ID from auth context
      const userId = "test-user-id"
      const response = await fetch(`http://localhost:8000/api/github/features/${userId}`)
      
      if (!response.ok) {
        throw new Error(`Failed to fetch code features: ${response.status}`)
      }
      
      const data = await response.json()
      const transformedReviews = data.features.map(transformCodeFeatureToReview)
      setReviews(transformedReviews)
      setError(null)
    } catch (err) {
      console.error('Error fetching code features:', err)
      setError(err instanceof Error ? err.message : 'Failed to fetch reviews')
      // Use mock data as fallback for now
      setReviews([])
    } finally {
      setLoading(false)
    }
  }

  // Initial fetch
  useEffect(() => {
    fetchCodeFeatures()
  }, [])

  // Polling for real-time updates (every 30 seconds)
  useEffect(() => {
    const interval = setInterval(() => {
      fetchCodeFeatures()
    }, 30000) // 30 seconds

    return () => clearInterval(interval)
  }, [])

  const filteredReviews = activeFilter === 'all' 
    ? reviews 
    : reviews.filter(review => review.status === activeFilter)

  const getFilterCount = (status: ComplianceReview['status'] | 'all') => {
    if (status === 'all') return reviews.length
    return reviews.filter(review => review.status === status).length
  }

  return (
    <div className="flex-1 bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-8 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <h1 className="text-2xl font-bold text-gray-900">Justice Gang Dashboard</h1>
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
          <h2 className="text-3xl font-bold text-gray-900 mb-2">Compliance Reviews</h2>
          <p className="text-lg text-gray-600">
            AI-powered analysis of geo-specific compliance requirements.
          </p>
        </div>

        {/* Loading State */}
        {loading && (
          <div className="flex items-center justify-center py-8">
            <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
            <span className="ml-2 text-gray-600">Loading compliance reviews...</span>
          </div>
        )}

        {/* Error State */}
        {error && (
          <Card className="mb-6 border-red-200 bg-red-50">
            <CardContent className="p-4">
              <div className="flex items-center space-x-2 text-red-800">
                <XCircle className="h-5 w-5" />
                <span className="font-medium">Error loading reviews:</span>
                <span>{error}</span>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Filter Buttons */}
        {!loading && (
          <div className="flex space-x-2 mb-6">
            <Button
              variant={activeFilter === 'all' ? 'default' : 'outline'}
              onClick={() => setActiveFilter('all')}
            >
              All Reviews ({getFilterCount('all')})
            </Button>
            <Button
              variant={activeFilter === 'pending' ? 'default' : 'outline'}
              onClick={() => setActiveFilter('pending')}
            >
              <Loader2 className="h-4 w-4 mr-1 animate-spin" />
              Analyzing ({getFilterCount('pending')})
            </Button>
            <Button
              variant={activeFilter === 'needs_review' ? 'default' : 'outline'}
              onClick={() => setActiveFilter('needs_review')}
            >
              Needs Review ({getFilterCount('needs_review')})
            </Button>
            <Button
              variant={activeFilter === 'non_compliant' ? 'default' : 'outline'}
              onClick={() => setActiveFilter('non_compliant')}
            >
              Non-Compliant ({getFilterCount('non_compliant')})
            </Button>
            <Button
              variant={activeFilter === 'compliant' ? 'default' : 'outline'}
              onClick={() => setActiveFilter('compliant')}
            >
              Compliant ({getFilterCount('compliant')})
            </Button>
          </div>
        )}

        {/* Reviews List */}
        {!loading && (
          <div className="space-y-6">
            {filteredReviews.map((review) => (
              <Card key={review.id} className="hover:shadow-md transition-shadow">
                <CardContent className="p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-start space-x-4">
                      {getStatusIcon(review.status)}
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-2">
                          <h3 className="text-lg font-semibold text-gray-900">{review.feature}</h3>
                          <Badge variant="outline" className="text-sm flex items-center">
                            <GitBranch className="h-3 w-3 mr-1" />
                            {review.repository}
                          </Badge>
                          <Badge variant="outline" className="text-sm">
                            {review.prName}
                          </Badge>
                        </div>
                        <div className="text-sm text-gray-500 mb-3">
                          {review.date} • Confidence: {review.confidence}%
                        </div>
                        <p className="text-gray-700 mb-4">{review.description}</p>
                        
                        {/* Geo-Specific Requirements */}
                        {review.geoRequirements.length > 0 && (
                          <div className="mb-4">
                            <h4 className="text-sm font-medium text-gray-700 mb-2">Geo-Specific Requirements:</h4>
                            <div className="flex flex-wrap gap-2">
                              {review.geoRequirements.map((req, index) => (
                                <Badge key={index} variant="secondary" className="text-xs">
                                  <Globe className="h-3 w-3 mr-1" />
                                  {req}
                                </Badge>
                              ))}
                            </div>
                          </div>
                        )}

                        {/* Evidence and Excerpt */}
                        {(review.evidence || review.excerpt) && (
                          <div className="mb-4">
                            <h4 className="text-sm font-medium text-gray-700 mb-2">Code Analysis:</h4>
                            {review.excerpt && (
                              <div className="bg-gray-100 rounded p-3 mb-2">
                                <p className="text-xs font-mono text-gray-800">{review.excerpt}</p>
                              </div>
                            )}
                            {review.evidence && (
                              <p className="text-sm text-gray-600">{review.evidence}</p>
                            )}
                          </div>
                        )}
                      </div>
                    </div>
                    
                    <div className="flex items-center space-x-3">
                      <Badge className={getStatusColor(review.status)}>
                        {getStatusText(review.status)}
                      </Badge>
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
        )}

        {/* Empty State */}
        {!loading && filteredReviews.length === 0 && (
          <Card className="text-center py-12">
            <CardContent>
              <Shield className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">No reviews found</h3>
              <p className="text-gray-500 mb-4">
                {activeFilter === 'all' 
                  ? 'No compliance reviews have been generated yet. Connect a repository and create a pull request to start analyzing your code.'
                  : `No reviews with status "${activeFilter.replace('_', ' ')}" found.`
                }
              </p>
              <Button variant="outline">
                <FileText className="h-4 w-4 mr-2" />
                Connect Repository
              </Button>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  )
}
