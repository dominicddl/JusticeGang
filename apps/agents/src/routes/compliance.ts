import express from 'express';
import multer from 'multer';
import { ComplianceAgent } from '@/agents/compliance-agent.js';
import { validateFeatureSubmission } from '@/utils/validation.js';
import type { ComplianceAnalysisRequest } from '@/types/compliance.js';

const router: express.Router = express.Router();

// Configure multer for file uploads
const upload = multer({
  limits: {
    fileSize: parseInt(process.env.MAX_FILE_SIZE || '10485760'), // 10MB
    files: 5
  },
  fileFilter: (req, file, cb) => {
    const allowedMimeTypes = [
      'application/pdf',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
      'application/msword',
      'text/plain',
      'text/markdown'
    ];
    
    if (allowedMimeTypes.includes(file.mimetype)) {
      cb(null, true);
    } else {
      cb(new Error('Invalid file type. Only PDF, DOCX, DOC, TXT, and MD files are allowed.'));
    }
  }
});

// Initialize ComplianceAgent lazily to ensure environment variables are loaded
let complianceAgent: ComplianceAgent | null = null;

function getComplianceAgent(): ComplianceAgent {
  if (!complianceAgent) {
    complianceAgent = new ComplianceAgent();
  }
  return complianceAgent;
}

// Analyze feature for compliance
router.post('/analyze', upload.array('documents', 5), async (req, res) => {
  try {
    const { user_id, jurisdiction, feature_name, feature_description, category, internal_terms } = req.body;
    
    // Validate required fields
    const validationError = validateFeatureSubmission({
      user_id,
      jurisdiction,
      feature_name,
      feature_description,
      category
    });
    
    if (validationError) {
      return res.status(400).json({ error: validationError });
    }

    // Prepare the analysis request
    const analysisRequest: ComplianceAnalysisRequest = {
      user_id,
      jurisdiction,
      feature: {
        feature_name,
        feature_description,
        category,
        internal_terms: internal_terms ? JSON.parse(internal_terms) : undefined
      }
    };

    // Process uploaded documents if any
    if (req.files && Array.isArray(req.files)) {
      analysisRequest.feature.documents = req.files as Express.Multer.File[];
    }

    // Run the compliance analysis
    const startTime = Date.now();
    const result = await getComplianceAgent().analyzeFeature(analysisRequest);
    const processingTime = Date.now() - startTime;

    res.json({
      ...result,
      processing_time_ms: processingTime,
      timestamp: new Date().toISOString()
    });

  } catch (error) {
    console.error('Compliance analysis error:', error);
    res.status(500).json({
      error: 'Analysis failed',
      message: error instanceof Error ? error.message : 'Unknown error occurred'
    });
  }
});

// Get analysis history for a user
router.get('/history/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    const { limit = '10', offset = '0' } = req.query;

    // This would typically fetch from database
    // For now, return a placeholder response
    res.json({
      user_id: userId,
      analyses: [],
      total: 0,
      limit: parseInt(limit as string),
      offset: parseInt(offset as string)
    });

  } catch (error) {
    console.error('History fetch error:', error);
    res.status(500).json({
      error: 'Failed to fetch analysis history',
      message: error instanceof Error ? error.message : 'Unknown error occurred'
    });
  }
});

// Export analysis results as CSV
router.get('/export/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    const { format = 'csv' } = req.query;

    if (format !== 'csv') {
      return res.status(400).json({ error: 'Only CSV format is currently supported' });
    }

    // This would typically generate CSV from database
    // For now, return a placeholder CSV
    const csvContent = `feature_id,feature_name,compliance_flag,reasoning,confidence_score,related_regulations,analyzed_at
placeholder-id,Sample Feature,required,Sample reasoning,0.95,"GDPR,CCPA",2024-01-15T10:30:00Z`;

    res.setHeader('Content-Type', 'text/csv');
    res.setHeader('Content-Disposition', `attachment; filename="compliance-analysis-${userId}.csv"`);
    res.send(csvContent);

  } catch (error) {
    console.error('Export error:', error);
    res.status(500).json({
      error: 'Export failed',
      message: error instanceof Error ? error.message : 'Unknown error occurred'
    });
  }
});

export { router as complianceRoutes };
