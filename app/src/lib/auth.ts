import { supabase } from './supabase';
import { User } from '@supabase/supabase-js';

export interface UserProfile {
  id: string;
  email: string;
  full_name: string | null;
  avatar_url: string | null;
  jurisdiction: string;
  secondary_jurisdictions: string[] | null;
  company_name: string | null;
  role: string;
  status: 'active' | 'inactive' | 'suspended';
  credits: number;
  plan_tier: string;
  created_at: string;
  updated_at: string;
}

export const authHelpers = {
  /**
   * Get the current user session
   */
  async getCurrentUser(): Promise<User | null> {
    const { data: { user } } = await supabase.auth.getUser();
    return user;
  },

  /**
   * Get the current user's profile from our database
   */
  async getUserProfile(userId: string): Promise<UserProfile | null> {
    const { data, error } = await supabase
      .from('users')
      .select('*')
      .eq('id', userId)
      .single();

    if (error) {
      console.error('Error fetching user profile:', error);
      return null;
    }

    return data;
  },

  /**
   * Check if user profile exists in our database
   */
  async userProfileExists(userId: string): Promise<boolean> {
    const { data, error } = await supabase
      .from('users')
      .select('id')
      .eq('id', userId)
      .single();

    return !error && !!data;
  },

  /**
   * Create a new user profile in our database
   */
  async createUserProfile(user: User, additionalData: {
    jurisdiction: string;
    company_name?: string;
  }): Promise<UserProfile | null> {
    const profileData = {
      id: user.id,
      email: user.email!,
      full_name: user.user_metadata?.full_name || user.user_metadata?.name || '',
      avatar_url: user.user_metadata?.avatar_url || '',
      jurisdiction: additionalData.jurisdiction,
      company_name: additionalData.company_name || null,
      role: 'user',
      status: 'active' as const,
      credits: 10,
      plan_tier: 'free'
    };

    const { data, error } = await supabase
      .from('users')
      .insert(profileData)
      .select()
      .single();

    if (error) {
      console.error('Error creating user profile:', error);
      return null;
    }

    return data;
  },

  /**
   * Update user profile
   */
  async updateUserProfile(userId: string, updates: Partial<UserProfile>): Promise<UserProfile | null> {
    const { data, error } = await supabase
      .from('users')
      .update(updates)
      .eq('id', userId)
      .select()
      .single();

    if (error) {
      console.error('Error updating user profile:', error);
      return null;
    }

    return data;
  },

  /**
   * Sign out user
   */
  async signOut(): Promise<void> {
    const { error } = await supabase.auth.signOut();
    if (error) {
      console.error('Error signing out:', error);
    }
  },

  /**
   * Sign in with GitHub
   */
  async signInWithGitHub(redirectTo?: string): Promise<{ error: any }> {
    return await supabase.auth.signInWithOAuth({
      provider: 'github',
      options: {
        redirectTo: redirectTo || `${window.location.origin}/login`,
        scopes: 'user:email'
      }
    });
  }
};

export type { User };
