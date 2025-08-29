import { ChatOpenAI } from '@langchain/openai';
import { PromptTemplate } from '@langchain/core/prompts';
import { StringOutputParser } from '@langchain/core/output_parsers';
import { createSupabaseClient } from '@/utils/supabase.js';
import { processDocument } from '@/utils/document-processor.js';
import type { 
  ComplianceAnalysisRequest, 
  ComplianceAnalysisResult, 
  AnalysisContext,
  RegulatoryFramework,
  JargonTerm 
} from '../types/compliance.js';

export class ComplianceAgent {
  private llm: ChatOpenAI | null = null;
  private supabase: any;
  private outputParser: StringOutputParser;

  constructor() {
    if (!process.env.OPENAI_API_KEY) {
      console.warn('OPENAI_API_KEY not found. ComplianceAgent will run in demo mode.');
    }

    if (process.env.OPENAI_API_KEY) {
      this.llm = new ChatOpenAI({
        modelName: 'gpt-4-turbo-preview',
        temperature: 0.1, // Low temperature for consistent compliance analysis
        openAIApiKey: process.env.OPENAI_API_KEY,
      });
    }

    try {
      this.supabase = createSupabaseClient();
    } catch (error) {
      console.warn('Supabase connection failed. Running in demo mode:', error);
    }
    
    this.outputParser = new StringOutputParser();
  }

  async analyzeFeature(request: ComplianceAnalysisRequest): Promise<ComplianceAnalysisResult> {
    const startTime = Date.now();

    // If no API keys, return demo response
    if (!process.env.OPENAI_API_KEY || !this.supabase) {
      return {
        feature_id: this.generateFeatureId(),
        compliance_flag: 'needs_review',
        reasoning: 'Demo mode: This is a placeholder analysis result. Configure OPENAI_API_KEY and Supabase credentials for real analysis.',
        confidence_score: 0.0,
        related_regulations: ['GDPR', 'CCPA'],
        processing_time_ms: Date.now() - startTime,
        analysis_version: '1.0-demo',
        llm_model_used: 'demo-mode'
      };
    }

    try {
      // 1. Build analysis context
      const context = await this.buildAnalysisContext(request);
      
      // 2. Process documents if provided
      let documentContents: string[] = [];
      if (request.feature.documents) {
        documentContents = await this.processDocuments(request.feature.documents);
        context.document_contents = documentContents;
      }

      // 3. Run the compliance analysis
      const analysisResult = await this.runComplianceAnalysis(context);

      // 4. Save results to database
      await this.saveAnalysisResult(request.user_id, analysisResult);

      return {
        ...analysisResult,
        processing_time_ms: Date.now() - startTime,
        analysis_version: '1.0',
        llm_model_used: 'gpt-4-turbo-preview'
      };

    } catch (error) {
      console.error('Compliance analysis failed:', error);
      throw new Error(`Analysis failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  private async buildAnalysisContext(request: ComplianceAnalysisRequest): Promise<AnalysisContext> {
    // Fetch applicable regulatory frameworks for the jurisdiction
    const { data: frameworks } = await this.supabase
      .from('regulatory_frameworks')
      .select('*')
      .eq('jurisdiction', request.jurisdiction)
      .eq('active', true);

    // Fetch jargon dictionary for context
    const { data: jargonTerms } = await this.supabase
      .from('jargon_dictionary')
      .select('*');

    return {
      jurisdiction: request.jurisdiction,
      applicable_frameworks: frameworks || [],
      jargon_dictionary: jargonTerms || [],
      feature_details: request.feature
    };
  }

  private async processDocuments(documents: Express.Multer.File[]): Promise<string[]> {
    const contents: string[] = [];
    
    for (const doc of documents) {
      try {
        const content = await processDocument(doc);
        contents.push(content);
      } catch (error) {
        console.warn(`Failed to process document ${doc.originalname}:`, error);
        // Continue processing other documents
      }
    }

    return contents;
  }

  private async runComplianceAnalysis(context: AnalysisContext): Promise<Omit<ComplianceAnalysisResult, 'processing_time_ms' | 'analysis_version' | 'llm_model_used'>> {
    const prompt = PromptTemplate.fromTemplate(`
You are a specialized AI compliance analyst for geo-specific regulatory requirements. Your task is to analyze a feature and determine if it requires geo-specific compliance logic.

## Context Information

**Jurisdiction:** {jurisdiction}

**Applicable Regulatory Frameworks:**
{frameworks}

**Internal Jargon Dictionary:**
{jargon}

**Feature Details:**
- Name: {feature_name}
- Description: {feature_description}
- Category: {category}

**Supporting Documents:**
{documents}

## Analysis Instructions

1. **Identify Regulatory Triggers**: Look for elements that might trigger compliance requirements:
   - Data collection/processing
   - User location/geolocation
   - Age-sensitive content
   - Cross-border data transfer
   - Content moderation
   - Payment processing
   - Communication features

2. **Apply Jargon Context**: Use the internal jargon dictionary to properly interpret technical terms and feature codenames.

3. **Assess Compliance Requirements**: Determine if the feature needs geo-specific compliance logic based on:
   - Applicable laws in the jurisdiction
   - Feature functionality
   - Data handling practices
   - User interactions

4. **Provide Clear Reasoning**: Explain your decision with specific references to:
   - Relevant regulations
   - Specific feature aspects that trigger compliance
   - Risk level assessment

## Output Format

Respond with a JSON object containing:
{{
  "compliance_flag": "required|not_required|needs_review",
  "reasoning": "Detailed explanation of your analysis and decision",
  "confidence_score": 0.0-1.0,
  "related_regulations": ["regulation1", "regulation2"],
  "feature_id": "generated-uuid"
}}

## Examples

- ✅ "Feature reads user location to enforce France's copyright rules (download blocking)" → compliance_flag: "required"
- ✅ "Requires age gates specific to Indonesia's Child Protection Law" → compliance_flag: "required"
- ❌ "Internal analytics dashboard for admin users only" → compliance_flag: "not_required"

Begin your analysis:
`);

    const formattedPrompt = await prompt.format({
      jurisdiction: context.jurisdiction,
      frameworks: this.formatFrameworks(context.applicable_frameworks),
      jargon: this.formatJargon(context.jargon_dictionary),
      feature_name: context.feature_details.feature_name,
      feature_description: context.feature_details.feature_description,
      category: context.feature_details.category,
      documents: context.document_contents?.join('\n\n---\n\n') || 'No documents provided'
    });

    const response = await this.llm?.pipe(this.outputParser).invoke(formattedPrompt);
    
    try {
      // Extract JSON from response
      const jsonMatch = response?.match(/\{[\s\S]*\}/);
      if (!jsonMatch) {
        throw new Error('No valid JSON found in response');
      }

      const result = JSON.parse(jsonMatch[0]);
      
      // Validate required fields
      if (!result.compliance_flag || !result.reasoning) {
        throw new Error('Missing required fields in analysis result');
      }

      return {
        feature_id: this.generateFeatureId(),
        compliance_flag: result.compliance_flag,
        reasoning: result.reasoning,
        confidence_score: result.confidence_score || 0.5,
        related_regulations: result.related_regulations || []
      };

    } catch (error) {
      console.error('Failed to parse analysis result:', error);
      console.error('Raw response:', response);
      
      // Fallback analysis
      return {
        feature_id: this.generateFeatureId(),
        compliance_flag: 'needs_review',
        reasoning: 'Analysis could not be completed automatically. Manual review required.',
        confidence_score: 0.0,
        related_regulations: []
      };
    }
  }

  private formatFrameworks(frameworks: RegulatoryFramework[]): string {
    if (!frameworks.length) return 'No specific frameworks found for this jurisdiction.';
    
    return frameworks.map(f => 
      `- ${f.name} (${f.full_name}): ${f.description || 'No description available'}`
    ).join('\n');
  }

  private formatJargon(jargon: JargonTerm[]): string {
    if (!jargon.length) return 'No internal jargon terms available.';
    
    return jargon.map(j => 
      `- ${j.term}: ${j.definition}${j.examples ? ` (e.g., ${j.examples.join(', ')})` : ''}`
    ).join('\n');
  }

  private generateFeatureId(): string {
    return `feature_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  private async saveAnalysisResult(userId: string, result: any): Promise<void> {
    try {
      const { error } = await this.supabase
        .from('features')
        .insert({
          user_id: userId,
          feature_name: result.feature_name || 'Analyzed Feature',
          feature_description: result.feature_description || 'No description',
          category: result.category || 'other',
          compliance_flag: result.compliance_flag,
          reasoning: result.reasoning,
          confidence_score: result.confidence_score,
          related_regulations: result.related_regulations,
          analyzed_at: new Date().toISOString(),
          status: 'completed'
        });

      if (error) {
        console.error('Failed to save analysis result:', error);
      }
    } catch (error) {
      console.error('Database save error:', error);
      // Don't throw here to avoid breaking the main analysis flow
    }
  }
}
