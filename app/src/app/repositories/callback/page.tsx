"use client"

import { useEffect, useState, Suspense } from "react"
import { useSearchParams, useRouter } from "next/navigation"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { 
  Loader2, 
  CheckCircle, 
  XCircle, 
  Github,
  ArrowLeft,
  ExternalLink,
  Plus
} from "lucide-react"

interface GitHubRepository {
  id: number
  name: string
  full_name: string
  description: string | null
  private: boolean
  html_url: string
  language: string | null
  updated_at: string
}

function GitHubCallbackContent() {
  const searchParams = useSearchParams()
  const router = useRouter()
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [repositories, setRepositories] = useState<GitHubRepository[]>([])
  const [connecting, setConnecting] = useState<number | null>(null)
  const [connectedRepos, setConnectedRepos] = useState<Set<number>>(new Set())

  const code = searchParams.get('code')
  const state = searchParams.get('state')

  useEffect(() => {
    if (code && state) {
      handleOAuthCallback()
    } else {
      setError('Missing OAuth parameters')
      setLoading(false)
    }
  }, [code, state])

  const handleOAuthCallback = async () => {
    try {
      const redirectUri = `${window.location.origin}/repositories/callback`
      
      const response = await fetch(
        `http://localhost:8000/api/repositories/oauth/callback?code=${code}&state=${state}&redirect_uri=${encodeURIComponent(redirectUri)}`,
        { method: 'POST' }
      )

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'OAuth callback failed')
      }

      const data = await response.json()
      
      // Store access token securely (in production, use httpOnly cookies)
      localStorage.setItem('github_access_token', data.access_token)
      
      setRepositories(data.repositories || [])
      setError(null)
    } catch (err) {
      console.error('OAuth callback error:', err)
      setError(err instanceof Error ? err.message : 'Authentication failed')
    } finally {
      setLoading(false)
    }
  }

  const connectRepository = async (repo: GitHubRepository) => {
    try {
      setConnecting(repo.id)
      
      const accessToken = localStorage.getItem('github_access_token')
      if (!accessToken) {
        throw new Error('GitHub access token not found')
      }

      // Extract user ID from state parameter
      const userId = state?.split(':')[0]
      if (!userId) {
        throw new Error('User ID not found in state')
      }

      const response = await fetch('http://localhost:8000/api/repositories/connect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          github_repo_id: repo.id,
          github_access_token: accessToken
        })
      })

      if (response.ok) {
        setConnectedRepos(prev => new Set([...prev, repo.id]))
        // Show success feedback
      } else {
        const error = await response.json()
        throw new Error(error.detail || 'Failed to connect repository')
      }
    } catch (error) {
      console.error('Error connecting repository:', error)
      if (error instanceof Error) {
        alert(`Failed to connect repository: ${error.message}`)
      } else {
        alert('Failed to connect repository: An unknown error occurred')
      }
    } finally {
      setConnecting(null)
    }
  }

  const goBackToRepositories = () => {
    router.push('/repositories')
  }

  if (loading) {
    return (
      <div className="flex-1 bg-gray-50 flex items-center justify-center">
        <Card className="w-96">
          <CardContent className="p-8 text-center">
            <Loader2 className="h-12 w-12 animate-spin text-blue-600 mx-auto mb-4" />
            <h2 className="text-xl font-semibold mb-2">Connecting to GitHub</h2>
            <p className="text-gray-600">Please wait while we fetch your repositories...</p>
          </CardContent>
        </Card>
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex-1 bg-gray-50 flex items-center justify-center">
        <Card className="w-96">
          <CardContent className="p-8 text-center">
            <XCircle className="h-12 w-12 text-red-600 mx-auto mb-4" />
            <h2 className="text-xl font-semibold mb-2">Connection Failed</h2>
            <p className="text-gray-600 mb-4">{error}</p>
            <Button onClick={goBackToRepositories} variant="outline">
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to Repositories
            </Button>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="flex-1 bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-8 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Select Repositories</h1>
            <p className="text-gray-600">Choose which repositories to connect for compliance monitoring</p>
          </div>
          <Button onClick={goBackToRepositories} variant="outline">
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Repositories
          </Button>
        </div>
      </div>

      {/* Repository Selection */}
      <div className="p-8">
        <div className="grid gap-4">
          {repositories.map((repo) => (
            <Card key={repo.id} className="hover:shadow-md transition-shadow">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3 mb-2">
                      <h3 className="text-lg font-semibold">{repo.name}</h3>
                      {repo.private && (
                        <Badge variant="secondary" className="text-xs">Private</Badge>
                      )}
                      {repo.language && (
                        <Badge variant="outline" className="text-xs">{repo.language}</Badge>
                      )}
                    </div>
                    <p className="text-sm text-gray-600 mb-2">{repo.full_name}</p>
                    {repo.description && (
                      <p className="text-sm text-gray-500 mb-3">{repo.description}</p>
                    )}
                    <div className="flex items-center space-x-4 text-xs text-gray-500">
                      <span>Updated {new Date(repo.updated_at).toLocaleDateString()}</span>
                      <a 
                        href={repo.html_url} 
                        target="_blank" 
                        rel="noopener noreferrer"
                        className="flex items-center hover:text-blue-600"
                      >
                        <ExternalLink className="h-3 w-3 mr-1" />
                        View on GitHub
                      </a>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-3">
                    {connectedRepos.has(repo.id) ? (
                      <div className="flex items-center space-x-2">
                        <CheckCircle className="h-5 w-5 text-green-600" />
                        <span className="text-sm text-green-600 font-medium">Connected</span>
                      </div>
                    ) : (
                      <Button
                        onClick={() => connectRepository(repo)}
                        disabled={connecting === repo.id}
                        size="sm"
                      >
                        {connecting === repo.id ? (
                          <Loader2 className="h-4 w-4 animate-spin mr-2" />
                        ) : (
                          <Plus className="h-4 w-4 mr-2" />
                        )}
                        {connecting === repo.id ? 'Connecting...' : 'Connect'}
                      </Button>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {repositories.length === 0 && (
          <Card className="text-center py-12">
            <CardContent>
              <Github className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">No repositories found</h3>
              <p className="text-gray-500 mb-4">
                We couldn't find any repositories in your GitHub account, or you may need to grant additional permissions.
              </p>
              <Button onClick={goBackToRepositories} variant="outline">
                Try Again
              </Button>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  )
}

export default function GitHubCallbackPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <Card>
            <CardContent className="flex items-center justify-center py-12">
              <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
              <span className="ml-2 text-gray-600">Loading...</span>
            </CardContent>
          </Card>
        </div>
      </div>
    }>
      <GitHubCallbackContent />
    </Suspense>
  )
}
