-- Enable necessary extensions
create extension if not exists "uuid-ossp";

-- Create enum types
create type user_status as enum ('active', 'inactive', 'suspended');
create type compliance_flag as enum ('required', 'not_required', 'needs_review');
create type feature_category as enum (
  'content_moderation', 
  'data_processing', 
  'user_authentication', 
  'payment_processing', 
  'communication', 
  'media_sharing', 
  'location_services', 
  'advertising', 
  'analytics', 
  'other'
);

-- Users table with location tracking
create table public.users (
  id uuid references auth.users on delete cascade primary key,
  email text not null,
  full_name text,
  avatar_url text,
  jurisdiction text not null, -- Primary jurisdiction (country)
  secondary_jurisdictions text[], -- Additional jurisdictions if applicable
  company_name text,
  role text default 'user',
  status user_status default 'active',
  
  -- User plan and usage
  credits integer default 10, -- Start with 10 free credits
  plan_tier text default 'free',
  
  -- Timestamps
  created_at timestamp with time zone default timezone('utc'::text, now()) not null,
  updated_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Regulatory frameworks table
create table public.regulatory_frameworks (
  id uuid default uuid_generate_v4() primary key,
  name text not null, -- e.g., "GDPR", "CCPA", "PIPEDA"
  full_name text not null, -- e.g., "General Data Protection Regulation"
  jurisdiction text not null, -- Country/region
  description text,
  category text, -- e.g., "data_protection", "child_safety", "content_regulation"
  active boolean default true,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Features table for compliance analysis
create table public.features (
  id uuid default uuid_generate_v4() primary key,
  user_id uuid references public.users(id) on delete cascade not null,
  
  -- Feature details
  feature_name text not null,
  feature_description text not null,
  category feature_category not null,
  
  -- Analysis results
  compliance_flag compliance_flag,
  reasoning text,
  confidence_score decimal(3,2), -- 0.00 to 1.00
  related_regulations text[], -- Array of regulation names/codes
  evidence text,
  excerpt text,
  
  -- Supporting documents
  documents_uploaded text[], -- Array of file paths/URLs
  
  -- Internal jargon mapping (for fine-tuning context)
  internal_terms jsonb, -- Store mappings like {"GH": "Geo-handler", "CDS": "Compliance Detection System"}
  
  -- Analysis metadata
  analyzed_at timestamp with time zone,
  analysis_version text default '1.0',
  llm_model_used text,
  processing_time_ms integer,
  
  -- Status tracking
  status text default 'pending', -- pending, analyzing, completed, failed
  
  -- Timestamps
  created_at timestamp with time zone default timezone('utc'::text, now()) not null,
  updated_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- code features
create table public.code_features (
  -- ids
  id uuid default uuid_generate_v4() primary key,
  user_id uuid not null,

  -- details
  feature_name text not null,
  feature_description text not null,
  category feature_category not null,
  code text not null,

  -- analysis 
  compliance_flag compliance_flag,
  reasoning text,
  confidence_score decimal(3,2),
  related_regulations text[],
  evidence text,
  excerpt text,

  -- github details
  github_username text not null,
  github_repository text not null,
  pr_name text not null,

  -- anlaysis metadata
  analyzed_at timestamp with time zone,
  analysis_version text default '1.0',
  llm_model_used text,
  processing_time_ms integer,

  created_at timestamp with time zone default timezone('utc'::text, now()) not null,
  updated_at timestamp with time zone default timezone('utc'::text, now()) not null
)

-- Compliance analysis results (detailed breakdown)
create table public.compliance_analysis (
  id uuid default uuid_generate_v4() primary key,
  feature_id uuid references public.features(id) on delete cascade not null,
  regulatory_framework_id uuid references public.regulatory_frameworks(id) not null,
  
  -- Analysis details
  applicable boolean not null,
  risk_level text, -- low, medium, high, critical
  specific_requirements text,
  recommended_actions text,
  
  -- Evidence from analysis
  relevant_text_snippets text[],
  keywords_detected text[],
  
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Internal jargon dictionary (for LLM fine-tuning context)
create table public.jargon_dictionary (
  id uuid default uuid_generate_v4() primary key,
  term text unique not null,
  definition text not null,
  category text, -- e.g., "feature_names", "compliance_terms", "technical_terms"
  examples text[],
  created_at timestamp with time zone default timezone('utc'::text, now()) not null,
  updated_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Analysis sessions (for tracking bulk analyses)
create table public.analysis_sessions (
  id uuid default uuid_generate_v4() primary key,
  user_id uuid references public.users(id) on delete cascade not null,
  session_name text,
  total_features integer default 0,
  completed_features integer default 0,
  failed_features integer default 0,
  status text default 'running', -- running, completed, failed
  started_at timestamp with time zone default timezone('utc'::text, now()) not null,
  completed_at timestamp with time zone
);

-- Create indexes for better performance
create index idx_users_jurisdiction on public.users(jurisdiction);

create index idx_features_user_id on public.features(user_id);
create index idx_features_status on public.features(status);
create index idx_features_compliance_flag on public.features(compliance_flag);
create index idx_features_category on public.features(category);
create index idx_compliance_analysis_feature_id on public.compliance_analysis(feature_id);
create index idx_regulatory_frameworks_jurisdiction on public.regulatory_frameworks(jurisdiction);
create index idx_jargon_dictionary_term on public.jargon_dictionary(term);

-- Row Level Security (RLS) policies
alter table public.users enable row level security;
alter table public.features enable row level security;
alter table public.compliance_analysis enable row level security;
alter table public.analysis_sessions enable row level security;

-- Users can only see/edit their own data
create policy "Users can view own profile" on public.users
  for select using (auth.uid() = id);

create policy "Users can update own profile" on public.users
  for update using (auth.uid() = id);

-- Features policies
create policy "Users can view own features" on public.features
  for select using (auth.uid() = user_id);

create policy "Users can insert own features" on public.features
  for insert with check (auth.uid() = user_id);

create policy "Users can update own features" on public.features
  for update using (auth.uid() = user_id);

create policy "Users can delete own features" on public.features
  for delete using (auth.uid() = user_id);

-- Compliance analysis policies
create policy "Users can view analysis for own features" on public.compliance_analysis
  for select using (
    exists (
      select 1 from public.features 
      where features.id = compliance_analysis.feature_id 
      and features.user_id = auth.uid()
    )
  );

-- Analysis sessions policies
create policy "Users can view own sessions" on public.analysis_sessions
  for select using (auth.uid() = user_id);

create policy "Users can insert own sessions" on public.analysis_sessions
  for insert with check (auth.uid() = user_id);

create policy "Users can update own sessions" on public.analysis_sessions
  for update using (auth.uid() = user_id);

-- Public access for regulatory frameworks and jargon dictionary
create policy "Anyone can view regulatory frameworks" on public.regulatory_frameworks
  for select using (true);

create policy "Anyone can view jargon dictionary" on public.jargon_dictionary
  for select using (true);

-- Functions for automatic user profile creation
create or replace function public.handle_new_user()
returns trigger as $$
begin
  insert into public.users (id, email, full_name)
  values (new.id, new.email, new.raw_user_meta_data->>'full_name');
  return new;
end;
$$ language plpgsql security definer;

-- Trigger for new user creation
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute procedure public.handle_new_user();

-- Function to update updated_at timestamp
create or replace function public.handle_updated_at()
returns trigger as $$
begin
  new.updated_at = timezone('utc'::text, now());
  return new;
end;
$$ language plpgsql;

-- Triggers for updated_at
create trigger handle_updated_at_users
  before update on public.users
  for each row execute procedure public.handle_updated_at();

create trigger handle_updated_at_features
  before update on public.features
  for each row execute procedure public.handle_updated_at();

create trigger handle_updated_at_jargon
  before update on public.jargon_dictionary
  for each row execute procedure public.handle_updated_at();

-- Insert sample regulatory frameworks
insert into public.regulatory_frameworks (name, full_name, jurisdiction, description, category) values
  ('GDPR', 'General Data Protection Regulation', 'EU', 'Comprehensive data protection regulation for the European Union', 'data_protection'),
  ('CCPA', 'California Consumer Privacy Act', 'US-CA', 'California state privacy law providing data protection rights', 'data_protection'),
  ('COPPA', 'Children''s Online Privacy Protection Act', 'US', 'Federal law protecting children''s privacy online', 'child_safety'),
  ('PIPEDA', 'Personal Information Protection and Electronic Documents Act', 'Canada', 'Canadian federal privacy law', 'data_protection'),
  ('UK GDPR', 'UK General Data Protection Regulation', 'UK', 'UK version of GDPR post-Brexit', 'data_protection'),
  ('Data Protection Act', 'Data Protection Act 2018', 'UK', 'UK data protection legislation', 'data_protection'),
  ('French Data Protection Law', 'Loi Informatique et Libertés', 'France', 'French data protection law', 'data_protection'),
  ('BDSG', 'Bundesdatenschutzgesetz', 'Germany', 'German data protection act', 'data_protection'),
  ('Cybersecurity Law', 'Cybersecurity Law of the People''s Republic of China', 'China', 'Chinese cybersecurity and data protection law', 'cybersecurity'),
  ('PIPL', 'Personal Information Protection Law', 'China', 'Chinese personal information protection law', 'data_protection'),
  ('APPI', 'Act on Protection of Personal Information', 'Japan', 'Japanese privacy protection law', 'data_protection'),
  ('Cybersecurity Basic Act', 'Basic Act on Cybersecurity', 'Japan', 'Japanese cybersecurity framework', 'cybersecurity'),
  ('IT Act', 'Information Technology Act', 'India', 'Indian information technology law', 'data_protection'),
  ('DPDP Act', 'Digital Personal Data Protection Act', 'India', 'Indian digital personal data protection law', 'data_protection'),
  ('LGPD', 'Lei Geral de Proteção de Dados', 'Brazil', 'Brazilian general data protection law', 'data_protection'),
  ('Marco Civil', 'Marco Civil da Internet', 'Brazil', 'Brazilian internet civil framework', 'internet_regulation'),
  ('Privacy Act', 'Privacy Act 1988', 'Australia', 'Australian privacy legislation', 'data_protection'),
  ('Telecommunications Act', 'Telecommunications Act 1997', 'Australia', 'Australian telecommunications regulation', 'telecommunications');

-- Insert sample jargon dictionary entries based on your training data
insert into public.jargon_dictionary (term, definition, category, examples) values
  ('NR', 'Not recommended', 'compliance_terms', array['Feature marked as NR due to privacy concerns']),
  ('PF', 'Personalized feed', 'feature_names', array['PF algorithm needs GDPR compliance review']),
  ('GH', 'Geo-handler; a module responsible for routing features based on user region', 'technical_terms', array['GH will manage location-based content filtering']),
  ('CDS', 'Compliance Detection System', 'system_names', array['CDS flagged this feature for review']),
  ('DRT', 'Data retention threshold; duration for which logs can be stored', 'compliance_terms', array['DRT set to 30 days for EU users']),
  ('LCP', 'Local compliance policy', 'compliance_terms', array['LCP requires additional age verification']),
  ('Redline', 'Flag for legal review (different from its traditional business use for ''financial loss'')', 'compliance_terms', array['Feature marked as Redline due to regulatory complexity']),
  ('Softblock', 'A user-level limitation applied silently without notifications', 'feature_names', array['Softblock applied to underage users']),
  ('Spanner', 'A synthetic name for a rule engine (not to be confused with Google Spanner)', 'system_names', array['Spanner will evaluate compliance rules']),
  ('ShadowMode', 'Deploy feature in non-user-impact way to collect analytics only', 'deployment_terms', array['Feature running in ShadowMode for compliance testing']),
  ('T5', 'Tier 5 sensitivity data; more critical than T1,ÄîT4 in this internal taxonomy', 'data_classification', array['T5 data requires additional encryption']),
  ('ASL', 'Age-sensitive logic', 'compliance_terms', array['ASL prevents minors from accessing adult content']),
  ('Glow', 'A compliance-flagging status, internally used to indicate geo-based alerts', 'status_terms', array['Feature status changed to Glow for EU users']),
  ('NSP', 'Non-shareable policy (content should not be shared externally)', 'compliance_terms', array['NSP prevents cross-border data transfer']),
  ('Jellybean', 'Feature name for internal parental control system', 'feature_names', array['Jellybean blocks inappropriate content for minors']),
  ('EchoTrace', 'Log training mode to verify compliance routing', 'system_names', array['EchoTrace logs show proper geo-routing']),
  ('BB', 'Baseline Behavior; standard user behavior used for anomaly detection', 'analytics_terms', array['BB analysis shows normal usage patterns']),
  ('Snowcap', 'A synthetic codename for the child safety policy framework', 'framework_names', array['Snowcap policies apply to users under 18']),
  ('FR', 'Feature rollout status', 'status_terms', array['FR indicates gradual deployment phase']),
  ('IMT', 'Internal monitoring trigger', 'system_names', array['IMT activated due to unusual activity patterns']);

-- Create a view for easy feature analysis export (CSV format)
create or replace view public.features_export as
select 
  f.id as feature_id,
  f.feature_name,
  f.feature_description,
  f.category,
  f.compliance_flag,
  f.reasoning,
  f.confidence_score,
  f.related_regulations,
  u.jurisdiction,
  u.company_name,
  f.created_at,
  f.analyzed_at,
  f.status
from public.features f
join public.users u on f.user_id = u.id
where f.status = 'completed';

-- Grant necessary permissions
grant usage on schema public to postgres, anon, authenticated, service_role;
grant all on all tables in schema public to postgres, service_role;
grant select on all tables in schema public to anon;
grant all on all tables in schema public to authenticated;
grant all on all sequences in schema public to postgres, authenticated, service_role;
