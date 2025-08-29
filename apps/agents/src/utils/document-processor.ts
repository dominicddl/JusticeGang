import mammoth from 'mammoth';

export async function processDocument(file: Express.Multer.File): Promise<string> {
  const buffer = file.buffer;
  
  switch (file.mimetype) {
    case 'application/pdf':
      return processPDF(buffer);
    
    case 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
    case 'application/msword':
      return processWord(buffer);
    
    case 'text/plain':
    case 'text/markdown':
      return buffer.toString('utf-8');
    
    default:
      throw new Error(`Unsupported file type: ${file.mimetype}`);
  }
}

async function processPDF(buffer: Buffer): Promise<string> {
  try {
    // For now, return a placeholder for PDF processing
    // In production, you'd use a reliable PDF parsing library
    return `[PDF Content - ${buffer.length} bytes]\nPDF processing is temporarily disabled to avoid dependency issues. Please convert to text format for analysis.`;
  } catch (error) {
    throw new Error(`Failed to process PDF: ${error instanceof Error ? error.message : 'Unknown error'}`);
  }
}

async function processWord(buffer: Buffer): Promise<string> {
  try {
    const result = await mammoth.extractRawText({ buffer });
    return result.value;
  } catch (error) {
    throw new Error(`Failed to process Word document: ${error instanceof Error ? error.message : 'Unknown error'}`);
  }
}

export function extractKeyInformation(content: string): {
  dataProcessing: string[];
  userInteractions: string[];
  geographicReferences: string[];
  ageReferences: string[];
} {
  const dataProcessingKeywords = [
    'data collection', 'personal data', 'user data', 'analytics', 'tracking',
    'cookies', 'storage', 'database', 'logs', 'metrics'
  ];
  
  const userInteractionKeywords = [
    'user input', 'form', 'upload', 'download', 'share', 'post', 'comment',
    'message', 'chat', 'communication', 'social'
  ];
  
  const geographicKeywords = [
    'location', 'geolocation', 'GPS', 'region', 'country', 'jurisdiction',
    'cross-border', 'international', 'EU', 'US', 'GDPR', 'CCPA'
  ];
  
  const ageKeywords = [
    'age', 'minor', 'child', 'children', 'under 13', 'under 16', 'under 18',
    'parental consent', 'age verification', 'COPPA'
  ];

  const contentLower = content.toLowerCase();
  
  return {
    dataProcessing: dataProcessingKeywords.filter(keyword => 
      contentLower.includes(keyword.toLowerCase())
    ),
    userInteractions: userInteractionKeywords.filter(keyword => 
      contentLower.includes(keyword.toLowerCase())
    ),
    geographicReferences: geographicKeywords.filter(keyword => 
      contentLower.includes(keyword.toLowerCase())
    ),
    ageReferences: ageKeywords.filter(keyword => 
      contentLower.includes(keyword.toLowerCase())
    )
  };
}
