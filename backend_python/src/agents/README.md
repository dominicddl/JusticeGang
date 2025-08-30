# AI Agents Module

This module contains AI-powered agents for various code analysis and compliance tasks, built with OpenAI and LangChain.

## Available Agents

### 1. OpenAI Wrapper
A comprehensive OpenAI wrapper built with LangChain that provides a unified interface for various AI operations including chat completions, streaming responses, embeddings, and cost tracking.

### 2. Compliance Code Analyzer
An AI-powered code compliance analyzer that uses RAG (Retrieval-Augmented Generation) to analyze code for regulatory compliance violations across multiple jurisdictions and compliance domains.

### 3. Compliance Agent
Specialized agent utilising RAG for analyzing features against regulatory compliance requirements in different jurisdictions.

## Features

- **Multiple Model Support**: GPT-4 Turbo, GPT-4, GPT-3.5 Turbo variants
- **Chat Completions**: Structured chat conversations with message history
- **Streaming Responses**: Real-time token streaming for interactive applications  
- **Prompt Templates**: Reusable templates for common use cases
- **Embeddings Generation**: Text embeddings using OpenAI's embedding models
- **Cost Estimation**: Token counting and cost tracking
- **Error Handling**: Comprehensive error handling with retry logic
- **Async Support**: Full async/await support for high-performance applications

## Quick Start

### Basic Setup

```python
from agents.openai_wrapper import OpenAIWrapper, OpenAIModel

# Initialize with default settings
wrapper = OpenAIWrapper()

# Or with custom configuration
wrapper = OpenAIWrapper(
    default_model=OpenAIModel.GPT_4_TURBO,
    temperature=0.7,
    max_tokens=2000
)
```

### Simple Completion

```python
response = await wrapper.complete_prompt(
    prompt="Explain quantum computing in simple terms",
    temperature=0.5
)
print(response.content)
```

### Chat Conversation

```python
from agents.openai_wrapper import ChatMessage, MessageRole

messages = [
    ChatMessage(MessageRole.SYSTEM, "You are a helpful assistant."),
    ChatMessage(MessageRole.USER, "What is machine learning?"),
    ChatMessage(MessageRole.ASSISTANT, "Machine learning is..."),
    ChatMessage(MessageRole.USER, "Can you give an example?")
]

response = await wrapper.complete_chat(messages)
print(response.content)
```

### Streaming Response

```python
messages = [ChatMessage(MessageRole.USER, "Write a short story")]

async for chunk in wrapper.complete_chat_streaming(messages):
    if not chunk.is_final:
        print(chunk.content, end="", flush=True)
```

### Using Prompt Templates

```python
from agents.openai_wrapper import CommonPrompts

# Built-in template
template = CommonPrompts.get_summarization_template()
response = await wrapper.complete_with_template(
    template=template,
    variables={"text": "Your long text here..."}
)

# Custom template
custom_template = wrapper.create_prompt_template(
    template_string="Translate {text} from {source} to {target}",
    input_variables=["text", "source", "target"]
)

response = await wrapper.complete_with_template(
    template=custom_template,
    variables={
        "text": "Hello world",
        "source": "English", 
        "target": "Spanish"
    }
)
```

### Embeddings

```python
# Single text
embedding = await wrapper.generate_embeddings("Your text here")

# Multiple texts
embeddings = await wrapper.generate_embeddings([
    "First text",
    "Second text", 
    "Third text"
])
```

### Cost Tracking

```python
# Estimate cost before making request
token_count = wrapper.count_tokens("Your input text")
estimated_cost = wrapper.estimate_cost(
    input_tokens=token_count,
    output_tokens=100,  # estimated output
    model=OpenAIModel.GPT_4_TURBO
)

# Get actual usage from response
response = await wrapper.complete_prompt("Your prompt", include_usage=True)
if response.usage:
    actual_cost = wrapper.estimate_cost(
        response.usage['prompt_tokens'],
        response.usage['completion_tokens']
    )
```

## Factory Functions

The wrapper provides convenient factory functions for different use cases:

```python
from agents.openai_wrapper import (
    create_default_wrapper,
    create_analysis_wrapper,
    create_creative_wrapper
)

# General purpose wrapper
default_wrapper = create_default_wrapper()

# Optimized for analysis tasks (low temperature)
analysis_wrapper = create_analysis_wrapper() 

# Optimized for creative tasks (high temperature)
creative_wrapper = create_creative_wrapper()
```

## Configuration

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)

### Model Options

- `GPT_4_TURBO`: Latest GPT-4 Turbo model (recommended)
- `GPT_4`: Standard GPT-4 model
- `GPT_4_32K`: GPT-4 with 32K context window
- `GPT_3_5_TURBO`: GPT-3.5 Turbo (cost-effective)
- `GPT_3_5_TURBO_16K`: GPT-3.5 Turbo with 16K context

### Parameters

- `temperature`: Controls randomness (0.0-2.0, default: 0.7)
- `max_tokens`: Maximum tokens in response
- `request_timeout`: Request timeout in seconds (default: 60)
- `max_retries`: Maximum retry attempts (default: 3)

## Common Prompt Templates

The wrapper includes several built-in templates:

- `get_summarization_template()`: Text summarization
- `get_analysis_template()`: General text analysis  
- `get_qa_template()`: Question answering
- `get_compliance_analysis_template()`: Compliance analysis for features

## Error Handling

The wrapper includes comprehensive error handling:

```python
try:
    response = await wrapper.complete_prompt("Your prompt")
except Exception as e:
    print(f"Request failed: {e}")
    # Handle error appropriately
```

# Compliance Code Analyzer

The Compliance Code Analyzer is an AI-powered tool specialized for regulatory compliance analysis of code, using RAG for up-to-date regulatory context.

## Features

- **RAG-Enhanced Analysis**: Leverages regulatory document database for accurate context
- **Multi-Jurisdiction Support**: EU (GDPR, DSA), US-CA (CCPA, SB976), US (COPPA), and more
- **Multi-language Support**: Python, JavaScript, TypeScript, Java, C++, C#, Go, Rust, and more
- **Compliance Domains**: 
  - Data Protection (GDPR, CCPA)
  - Child Safety (COPPA, SB976)
  - Content Moderation (DSA)
  - Algorithmic Transparency (AI governance)
  - Social Media Compliance
  - Cybersecurity Requirements
  - Accessibility (WCAG)
- **Risk Assessment**: Compliance scoring and risk level determination
- **Actionable Insights**: Specific recommendations and next steps

## Quick Start

### Basic Usage

```python
from agents.code_parser_agent import ComplianceCodeAnalyzer, CodeLanguage, ComplianceAnalysisType

# Create a compliance analyzer
analyzer = ComplianceCodeAnalyzer()

# Analyze code for compliance violations
result = await analyzer.analyze_code_compliance(
    code=your_code_string,
    language=CodeLanguage.PYTHON,
    jurisdiction="EU",  # or "US-CA", "US", etc.
    analysis_types=[ComplianceAnalysisType.DATA_PROTECTION, ComplianceAnalysisType.CHILD_SAFETY],
    feature_description="User registration system with data collection"
)

print(f"Compliance Score: {result.overall_compliance_score}/100")
print(f"Risk Level: {result.risk_level}")
print(f"Issues Found: {len(result.compliance_issues)}")
print(f"RAG Sources Used: {result.rag_sources_used}")
```

### Specialized Analyzers

```python
from agents.code_parser_agent import (
    create_data_protection_analyzer, 
    create_child_safety_analyzer,
    create_comprehensive_compliance_analyzer
)

# Data protection focused (GDPR, CCPA)
gdpr_analyzer = create_data_protection_analyzer()

# Child safety focused (COPPA, SB976)
child_safety_analyzer = create_child_safety_analyzer()

# Comprehensive analysis
comprehensive_analyzer = create_comprehensive_compliance_analyzer()

# Analyze with specialized focus
result = await gdpr_analyzer.analyze_code_compliance(
    code=code,
    language=CodeLanguage.JAVASCRIPT,
    jurisdiction="EU",
    analysis_types=[ComplianceAnalysisType.DATA_PROTECTION]
)
```

### File Analysis

```python
# Analyze a single file for compliance
result = await analyzer.analyze_file_compliance(
    file_path="path/to/your/file.py",
    jurisdiction="EU",
    analysis_types=[ComplianceAnalysisType.DATA_PROTECTION, ComplianceAnalysisType.CHILD_SAFETY],
    feature_description="User data collection module"
)

# Batch analyze multiple files
results = await analyzer.batch_analyze_files_compliance(
    file_paths=["auth.py", "user_data.js", "analytics.java"],
    jurisdiction="US-CA",
    analysis_types=[ComplianceAnalysisType.COMPREHENSIVE]
)
```

## Compliance Analysis Types

- `DATA_PROTECTION`: GDPR, CCPA, and privacy law compliance
- `CHILD_SAFETY`: COPPA, SB976, and child protection requirements  
- `CONTENT_MODERATION`: Content filtering and harmful content prevention
- `ALGORITHMIC_TRANSPARENCY`: AI governance and bias detection
- `SOCIAL_MEDIA_COMPLIANCE`: Platform-specific regulations (DSA, etc.)
- `CYBERSECURITY`: Security requirements and breach reporting
- `ACCESSIBILITY`: WCAG and accessibility compliance
- `COMPREHENSIVE`: All compliance areas combined

## Security Features

The security analysis detects:

- SQL Injection vulnerabilities
- Cross-Site Scripting (XSS) 
- Authentication/Authorization issues
- Input validation problems
- Cryptographic weaknesses
- Information disclosure risks
- Access control bypasses

Example security finding:
```python
SecurityFinding(
    severity=SecurityLevel.HIGH,
    category="sql_injection",
    description="Direct string concatenation in SQL query",
    line_number=42,
    code_snippet="query = f\"SELECT * FROM users WHERE id = '{user_id}'\"",
    recommendation="Use parameterized queries to prevent SQL injection",
    cwe_id="CWE-89"
)
```

## Compliance Features

Checks compliance with:

- **GDPR**: Data processing, user consent, right to deletion
- **CCPA**: Data collection disclosure, user rights
- **COPPA**: Child data protection requirements
- **PCI DSS**: Payment card data handling
- **HIPAA**: Healthcare data protection
- **WCAG**: Web accessibility guidelines

Example compliance issue:
```python
ComplianceIssue(
    regulation="GDPR",
    category=FeatureCategory.DATA_PROCESSING,
    description="User data collected without explicit consent mechanism",
    line_number=156,
    recommendation="Implement consent collection before data processing",
    severity="high"
)
```

## Result Structure

The `CodeAnalysisResult` includes:

```python
@dataclass
class CodeAnalysisResult:
    analysis_id: str
    language: CodeLanguage
    analysis_type: AnalysisType
    file_path: Optional[str]
    
    # Structure analysis
    functions: List[ParsedFunction]
    classes: List[ParsedClass] 
    imports: List[str]
    
    # Security findings
    security_findings: List[SecurityFinding]
    
    # Compliance issues
    compliance_issues: List[ComplianceIssue]
    
    # Quality metrics
    lines_of_code: Optional[int]
    complexity_score: Optional[float]
    maintainability_index: Optional[float]
    
    # Summary and recommendations
    summary: str
    recommendations: List[str]
    
    # Metadata
    processing_time_ms: int
    model_used: str
```

## Integration Example

```python
async def analyze_project(project_path: str):
    """Analyze an entire project for security and compliance."""
    from pathlib import Path
    
    parser = create_security_parser()
    
    # Find all code files
    code_files = []
    for ext in ['.py', '.js', '.ts', '.java']:
        code_files.extend(Path(project_path).rglob(f'*{ext}'))
    
    # Batch analyze
    results = await parser.batch_analyze_files(
        file_paths=[str(f) for f in code_files],
        analysis_types=[AnalysisType.SECURITY_AUDIT, AnalysisType.COMPLIANCE_SCAN]
    )
    
    # Aggregate findings
    all_security_findings = []
    all_compliance_issues = []
    
    for result in results:
        all_security_findings.extend(result.security_findings)
        all_compliance_issues.extend(result.compliance_issues)
    
    # Report critical issues
    critical_findings = [f for f in all_security_findings if f.severity == SecurityLevel.CRITICAL]
    
    return {
        'total_files': len(results),
        'critical_security': len(critical_findings),
        'compliance_issues': len(all_compliance_issues),
        'recommendations': sum([r.recommendations for r in results], [])
    }
```

## Examples

See the `/examples` directory for complete working examples:

- `openai_wrapper_demo.py`: Comprehensive demonstration of OpenAI wrapper features
- `compliance_agent_integration.py`: Integration with compliance analysis workflows
- `compliance_code_analyzer_demo.py`: Complete compliance analyzer demonstration with RAG integration

## Integration with Existing Code

To integrate with the existing compliance agent:

```python
from agents.openai_wrapper import create_analysis_wrapper

class ComplianceAgent:
    def __init__(self):
        self.wrapper = create_analysis_wrapper()
    
    async def analyze_feature(self, feature_data):
        # Use the wrapper instead of direct LangChain calls
        response = await self.wrapper.complete_prompt(
            prompt=self._build_compliance_prompt(feature_data),
            temperature=0.1  # Low temperature for consistent analysis
        )
        return self._parse_compliance_response(response.content)
```

## Best Practices

1. **Use appropriate models**: GPT-3.5 for simple tasks, GPT-4 for complex analysis
2. **Set low temperature** (0.0-0.3) for consistent, factual responses
3. **Monitor costs** using the built-in cost estimation features
4. **Use streaming** for real-time user interfaces
5. **Cache LLM instances** for repeated calls with same parameters
6. **Handle errors gracefully** and implement retry logic for production use

## Performance Considerations

- The wrapper caches LLM instances to avoid recreation overhead
- Use async operations for better concurrency
- Consider using GPT-3.5 Turbo for high-volume, simple tasks
- Monitor token usage to manage costs effectively

## Contributing

When extending the wrapper:

1. Follow the existing async patterns
2. Add comprehensive error handling
3. Include usage examples in docstrings
4. Update this README with new features
5. Add tests for new functionality
