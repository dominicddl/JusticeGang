import { z } from 'zod';
import type { FeatureCategory } from '../types/compliance.js';

const featureCategories: FeatureCategory[] = [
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
];

const featureSubmissionSchema = z.object({
  user_id: z.string().uuid('Invalid user ID format'),
  jurisdiction: z.string().min(2, 'Jurisdiction must be at least 2 characters'),
  feature_name: z.string().min(3, 'Feature name must be at least 3 characters'),
  feature_description: z.string().min(10, 'Feature description must be at least 10 characters'),
  category: z.enum(featureCategories as [FeatureCategory, ...FeatureCategory[]], {
    errorMap: () => ({ message: `Category must be one of: ${featureCategories.join(', ')}` })
  })
});

export function validateFeatureSubmission(data: any): string | null {
  try {
    featureSubmissionSchema.parse(data);
    return null;
  } catch (error) {
    if (error instanceof z.ZodError) {
      return error.errors.map(e => `${e.path.join('.')}: ${e.message}`).join('; ');
    }
    return 'Validation failed';
  }
}

export function validateJurisdiction(jurisdiction: string): boolean {
  // List of supported jurisdictions
  const supportedJurisdictions = [
    'US', 'US-CA', 'EU', 'UK', 'France', 'Germany', 'Canada', 
    'China', 'Japan', 'India', 'Brazil', 'Australia'
  ];
  
  return supportedJurisdictions.includes(jurisdiction);
}

export function sanitizeInput(input: string): string {
  // Basic input sanitization
  return input.trim().replace(/[<>]/g, '');
}
