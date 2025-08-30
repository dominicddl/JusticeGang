import { createClient } from '@supabase/supabase-js'

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!
const supabaseKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!

export const supabase = createClient(supabaseUrl, supabaseKey)

export type Database = {
  public: {
    Tables: {
      users: {
        Row: {
          id: string
          email: string
          full_name: string | null
          avatar_url: string | null
          jurisdiction: string
          secondary_jurisdictions: string[] | null
          company_name: string | null
          role: string
          status: 'active' | 'inactive' | 'suspended'
          credits: number
          plan_tier: string
          created_at: string
          updated_at: string
        }
        Insert: {
          id: string
          email: string
          full_name?: string | null
          avatar_url?: string | null
          jurisdiction: string
          secondary_jurisdictions?: string[] | null
          company_name?: string | null
          role?: string
          status?: 'active' | 'inactive' | 'suspended'
          credits?: number
          plan_tier?: string
          created_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          email?: string
          full_name?: string | null
          avatar_url?: string | null
          jurisdiction?: string
          secondary_jurisdictions?: string[] | null
          company_name?: string | null
          role?: string
          status?: 'active' | 'inactive' | 'suspended'
          credits?: number
          plan_tier?: string
          created_at?: string
          updated_at?: string
        }
      }
      features: {
        Row: {
          id: string
          user_id: string
          feature_name: string
          feature_description: string
          category: 'content_moderation' | 'data_processing' | 'user_authentication' | 'payment_processing' | 'communication' | 'media_sharing' | 'location_services' | 'advertising' | 'analytics' | 'other'
          compliance_flag: 'required' | 'not_required' | 'needs_review' | null
          reasoning: string | null
          confidence_score: number | null
          related_regulations: string[] | null
          documents_uploaded: string[] | null
          evidence: string | null
          excerpt: string | null
          internal_terms: any | null
          analyzed_at: string | null
          analysis_version: string
          llm_model_used: string | null
          processing_time_ms: number | null
          status: string
          created_at: string
          updated_at: string
        }
        Insert: {
          id?: string
          user_id: string
          feature_name: string
          feature_description: string
          category: 'content_moderation' | 'data_processing' | 'user_authentication' | 'payment_processing' | 'communication' | 'media_sharing' | 'location_services' | 'advertising' | 'analytics' | 'other'
          compliance_flag?: 'required' | 'not_required' | 'needs_review' | null
          reasoning?: string | null
          confidence_score?: number | null
          related_regulations?: string[] | null
          documents_uploaded?: string[] | null
          internal_terms?: any | null
          analyzed_at?: string | null
          analysis_version?: string
          llm_model_used?: string | null
          processing_time_ms?: number | null
          status?: string
          created_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          user_id?: string
          feature_name?: string
          feature_description?: string
          category?: 'content_moderation' | 'data_processing' | 'user_authentication' | 'payment_processing' | 'communication' | 'media_sharing' | 'location_services' | 'advertising' | 'analytics' | 'other'
          compliance_flag?: 'required' | 'not_required' | 'needs_review' | null
          reasoning?: string | null
          confidence_score?: number | null
          related_regulations?: string[] | null
          documents_uploaded?: string[] | null
          internal_terms?: any | null
          analyzed_at?: string | null
          analysis_version?: string
          llm_model_used?: string | null
          processing_time_ms?: number | null
          status?: string
          created_at?: string
          updated_at?: string
        }
      }
      regulatory_frameworks: {
        Row: {
          id: string
          name: string
          full_name: string
          jurisdiction: string
          description: string | null
          category: string | null
          active: boolean
          created_at: string
        }
        Insert: {
          id?: string
          name: string
          full_name: string
          jurisdiction: string
          description?: string | null
          category?: string | null
          active?: boolean
          created_at?: string
        }
        Update: {
          id?: string
          name?: string
          full_name?: string
          jurisdiction?: string
          description?: string | null
          category?: string | null
          active?: boolean
          created_at?: string
        }
      }
    }
  }
}
