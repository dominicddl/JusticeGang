import os
import json
import time
import uuid
import logging
import ast
import re
from typing import Optional, List, Dict, Any, Union, Tuple
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from .openai_wrapper import OpenAIWrapper, OpenAIModel, ChatMessage, MessageRole, CompletionResponse
from ..schemas.compliance import FeatureCategory, RegulatoryFramework
from ..rag.rag import get_rag_database, RegulationRAGDatabase

logger = logging.getLogger(__name__)


class CodeLanguage(str, Enum):
    """Supported programming languages for code analysis."""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    CPP = "cpp"
    CSHARP = "csharp"
    GO = "go"
    RUST = "rust"
    KOTLIN = "kotlin"
    SWIFT = "swift"
    PHP = "php"
    RUBY = "ruby"
    OTHER = "other"


class ComplianceAnalysisType(str, Enum):
    """Types of compliance analysis that can be performed on code."""
    DATA_PROTECTION = "data_protection"  # GDPR, CCPA, privacy laws
    CHILD_SAFETY = "child_safety"       # COPPA, age verification, minor protection
    CONTENT_MODERATION = "content_moderation"  # Content filtering, harmful content
    ALGORITHMIC_TRANSPARENCY = "algorithmic_transparency"  # AI governance, bias detection
    SOCIAL_MEDIA_COMPLIANCE = "social_media_compliance"  # Platform regulations
    CYBERSECURITY = "cybersecurity"     # Security requirements, breach reporting
    ACCESSIBILITY = "accessibility"     # WCAG, ADA compliance
    COMPREHENSIVE = "comprehensive"     # All compliance areas


class SecurityLevel(str, Enum):
    """Security analysis levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class CodeSnippet:
    """Represents a code snippet with metadata."""
    content: str
    language: CodeLanguage
    file_path: Optional[str] = None
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    function_name: Optional[str] = None
    class_name: Optional[str] = None


@dataclass
class ParsedFunction:
    """Represents a parsed function with its metadata."""
    name: str
    parameters: List[str]
    return_type: Optional[str]
    docstring: Optional[str]
    line_start: int
    line_end: int
    complexity_score: Optional[int] = None
    security_issues: List[str] = None


@dataclass
class ParsedClass:
    """Represents a parsed class with its metadata."""
    name: str
    methods: List[ParsedFunction]
    attributes: List[str]
    inheritance: List[str]
    docstring: Optional[str]
    line_start: int
    line_end: int


@dataclass
class SecurityFinding:
    """Represents a security finding in code."""
    severity: SecurityLevel
    category: str
    description: str
    line_number: Optional[int]
    code_snippet: Optional[str]
    recommendation: str
    cwe_id: Optional[str] = None


@dataclass
class ComplianceIssue:
    """Represents a compliance issue found in code."""
    regulation: str
    jurisdiction: str
    category: FeatureCategory
    compliance_type: ComplianceAnalysisType
    description: str
    line_number: Optional[int]
    code_snippet: Optional[str]
    recommendation: str
    severity: str
    regulatory_context: Optional[str] = None
    applicable_frameworks: List[str] = None


@dataclass
class ComplianceAnalysisResult:
    """Complete compliance analysis result for code."""
    analysis_id: str
    language: CodeLanguage
    analysis_types: List[ComplianceAnalysisType]
    jurisdiction: str
    file_path: Optional[str]
    
    # Code structure (basic)
    functions: List[ParsedFunction] = None
    classes: List[ParsedClass] = None
    imports: List[str] = None
    
    # Compliance analysis results
    compliance_issues: List[ComplianceIssue] = None
    applicable_regulations: List[str] = None
    regulatory_context: str = ""
    
    # Risk assessment
    overall_compliance_score: Optional[float] = None  # 0-100
    risk_level: str = "unknown"  # low, medium, high, critical
    
    # Metrics
    lines_of_code: Optional[int] = None
    data_handling_patterns: List[str] = None
    
    # Processing metadata
    processing_time_ms: int = 0
    model_used: str = ""
    rag_sources_used: int = 0
    
    # Results
    summary: str = ""
    recommendations: List[str] = None
    next_steps: List[str] = None


class ComplianceCodeAnalyzer:
    """
    AI-powered code compliance analyzer using OpenAI and RAG for regulatory context.
    
    This analyzer specializes in:
    - Detecting compliance violations in code (GDPR, CCPA, COPPA, etc.)
    - Identifying data handling patterns that require regulatory attention
    - Providing jurisdiction-specific compliance recommendations
    - Leveraging RAG database for up-to-date regulatory context
    - Risk assessment and compliance scoring
    """
    
    def __init__(
        self,
        openai_wrapper: Optional[OpenAIWrapper] = None,
        rag_database: Optional[RegulationRAGDatabase] = None,
        default_model: OpenAIModel = OpenAIModel.GPT_4_TURBO
    ):
        """
        Initialize the compliance code analyzer.
        
        Args:
            openai_wrapper: Optional OpenAI wrapper instance
            rag_database: Optional RAG database for regulatory context
            default_model: Default model for analysis
        """
        self.openai_wrapper = openai_wrapper or OpenAIWrapper(default_model=default_model)
        self.rag_database = rag_database or get_rag_database()
        self.default_model = default_model
        
        logger.info("ComplianceCodeAnalyzer initialized with RAG integration")
    
    async def analyze_code_compliance(
        self,
        code: str,
        language: CodeLanguage,
        jurisdiction: str,
        analysis_types: List[ComplianceAnalysisType],
        feature_description: Optional[str] = None,
        file_path: Optional[str] = None,
        model: Optional[OpenAIModel] = None
    ) -> ComplianceAnalysisResult:
        """
        Analyze code for compliance violations using AI and RAG.
        
        Args:
            code: Source code to analyze
            language: Programming language of the code
            jurisdiction: Jurisdiction for compliance analysis (e.g., "EU", "US-CA")
            analysis_types: Types of compliance analysis to perform
            feature_description: Optional description of what the code does
            file_path: Optional file path for context
            model: Optional model override
            
        Returns:
            ComplianceAnalysisResult: Complete compliance analysis results
        """
        start_time = time.time()
        analysis_id = self._generate_analysis_id()
        
        try:
            # 1. Get regulatory context from RAG
            logger.info(f"Retrieving regulatory context for jurisdiction: {jurisdiction}")
            regulatory_context = await self._get_regulatory_context(code, jurisdiction, feature_description)
            
            # 2. Initialize result
            result = ComplianceAnalysisResult(
                analysis_id=analysis_id,
                language=language,
                analysis_types=analysis_types,
                jurisdiction=jurisdiction,
                file_path=file_path,
                functions=[],
                classes=[],
                imports=[],
                compliance_issues=[],
                applicable_regulations=[],
                regulatory_context=regulatory_context,
                data_handling_patterns=[],
                recommendations=[],
                next_steps=[]
            )
            
            # 3. Perform basic static analysis for code structure
            if language == CodeLanguage.PYTHON:
                result = await self._analyze_python_structure(code, result)
            
            # 4. Detect data handling patterns
            result.data_handling_patterns = await self._detect_data_handling_patterns(code, language)
            
            # 5. Perform compliance analysis for each requested type
            for analysis_type in analysis_types:
                if analysis_type == ComplianceAnalysisType.COMPREHENSIVE:
                    # Run all compliance analyses
                    await self._analyze_data_protection_compliance(code, language, jurisdiction, result, model)
                    await self._analyze_child_safety_compliance(code, language, jurisdiction, result, model)
                    await self._analyze_content_moderation_compliance(code, language, jurisdiction, result, model)
                    await self._analyze_algorithmic_transparency(code, language, jurisdiction, result, model)
                else:
                    # Run specific analysis
                    await self._run_specific_compliance_analysis(analysis_type, code, language, jurisdiction, result, model)
            
            # 6. Calculate compliance score and risk level
            result.overall_compliance_score = self._calculate_compliance_score(result)
            result.risk_level = self._assess_risk_level(result)
            
            # 7. Generate recommendations and next steps
            result.recommendations = await self._generate_compliance_recommendations(result, model)
            result.next_steps = await self._generate_next_steps(result, model)
            
            # 8. Generate summary
            result.summary = await self._generate_compliance_summary(result, model)
            
            # 9. Calculate metrics
            result.lines_of_code = len(code.splitlines())
            result.processing_time_ms = int((time.time() - start_time) * 1000)
            result.model_used = (model or self.default_model).value
            result.rag_sources_used = len(regulatory_context.split("[Source:")) - 1
            
            return result
            
        except Exception as e:
            logger.error(f"Compliance analysis failed: {e}")
            raise Exception(f"Compliance analysis error: {str(e)}")
    
    async def _get_regulatory_context(
        self, 
        code: str, 
        jurisdiction: str, 
        feature_description: Optional[str] = None
    ) -> str:
        """Get relevant regulatory context from RAG database."""
        try:
            # Create a comprehensive query for regulatory context
            query_parts = []
            
            if feature_description:
                query_parts.append(feature_description)
            
            # Add code-based context
            query_parts.append(f"code analysis compliance {jurisdiction}")
            
            # Look for specific patterns in code that might trigger regulations
            code_lower = code.lower()
            if any(term in code_lower for term in ["user", "personal", "data", "privacy"]):
                query_parts.append("data protection privacy personal information")
            if any(term in code_lower for term in ["child", "minor", "age", "birth"]):
                query_parts.append("children minors age verification parental consent")
            if any(term in code_lower for term in ["algorithm", "recommend", "ml", "ai"]):
                query_parts.append("algorithmic transparency AI bias automated decision")
            if any(term in code_lower for term in ["content", "moderate", "filter"]):
                query_parts.append("content moderation harmful content")
                
            query = " ".join(query_parts)
            
            # Get context from RAG database
            context = await self.rag_database.get_relevant_context(
                feature_description=query,
                jurisdiction=jurisdiction,
                max_context_length=6000
            )
            
            logger.info(f"Retrieved {len(context)} characters of regulatory context")
            return context
            
        except Exception as e:
            logger.warning(f"Failed to get regulatory context: {e}")
            return "No regulatory context available."
    
    async def _detect_data_handling_patterns(self, code: str, language: CodeLanguage) -> List[str]:
        """Detect data handling patterns in code."""
        patterns = []
        code_lower = code.lower()
        
        # Data collection patterns
        if any(term in code_lower for term in ["collect", "gather", "input", "form", "request.form"]):
            patterns.append("Data Collection")
        
        # Data storage patterns  
        if any(term in code_lower for term in ["database", "store", "save", "insert", "create"]):
            patterns.append("Data Storage")
        
        # Data processing patterns
        if any(term in code_lower for term in ["process", "analyze", "transform", "filter"]):
            patterns.append("Data Processing")
        
        # Data sharing patterns
        if any(term in code_lower for term in ["send", "share", "transmit", "api", "third_party"]):
            patterns.append("Data Sharing")
        
        # User tracking patterns
        if any(term in code_lower for term in ["cookie", "track", "analytics", "session", "fingerprint"]):
            patterns.append("User Tracking")
        
        # Location data patterns
        if any(term in code_lower for term in ["location", "gps", "geolocation", "coordinates"]):
            patterns.append("Location Data")
        
        # Biometric patterns
        if any(term in code_lower for term in ["biometric", "fingerprint", "facial", "voice"]):
            patterns.append("Biometric Data")
        
        # Age-related patterns
        if any(term in code_lower for term in ["age", "birth", "minor", "child", "parental"]):
            patterns.append("Age-Related Processing")
        
        return patterns
    
    async def analyze_file_compliance(
        self,
        file_path: str,
        jurisdiction: str,
        analysis_types: List[ComplianceAnalysisType],
        feature_description: Optional[str] = None,
        model: Optional[OpenAIModel] = None
    ) -> ComplianceAnalysisResult:
        """
        Analyze a code file for compliance violations.
        
        Args:
            file_path: Path to the code file
            jurisdiction: Jurisdiction for compliance analysis
            analysis_types: Types of compliance analysis to perform
            feature_description: Optional description of what the code does
            model: Optional model override
            
        Returns:
            ComplianceAnalysisResult: Compliance analysis results
        """
        try:
            # Read file content
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
            
            # Detect language from file extension
            language = self._detect_language(file_path)
            
            return await self.analyze_code_compliance(
                code=code,
                language=language,
                jurisdiction=jurisdiction,
                analysis_types=analysis_types,
                feature_description=feature_description,
                file_path=file_path,
                model=model
            )
            
        except Exception as e:
            logger.error(f"File compliance analysis failed for {file_path}: {e}")
            raise Exception(f"File compliance analysis error: {str(e)}")
    
    async def _run_specific_compliance_analysis(
        self,
        analysis_type: ComplianceAnalysisType,
        code: str,
        language: CodeLanguage,
        jurisdiction: str,
        result: ComplianceAnalysisResult,
        model: Optional[OpenAIModel]
    ) -> None:
        """Run a specific type of compliance analysis."""
        if analysis_type == ComplianceAnalysisType.DATA_PROTECTION:
            await self._analyze_data_protection_compliance(code, language, jurisdiction, result, model)
        elif analysis_type == ComplianceAnalysisType.CHILD_SAFETY:
            await self._analyze_child_safety_compliance(code, language, jurisdiction, result, model)
        elif analysis_type == ComplianceAnalysisType.CONTENT_MODERATION:
            await self._analyze_content_moderation_compliance(code, language, jurisdiction, result, model)
        elif analysis_type == ComplianceAnalysisType.ALGORITHMIC_TRANSPARENCY:
            await self._analyze_algorithmic_transparency(code, language, jurisdiction, result, model)
        elif analysis_type == ComplianceAnalysisType.SOCIAL_MEDIA_COMPLIANCE:
            await self._analyze_social_media_compliance(code, language, jurisdiction, result, model)
        elif analysis_type == ComplianceAnalysisType.CYBERSECURITY:
            await self._analyze_cybersecurity_compliance(code, language, jurisdiction, result, model)
        elif analysis_type == ComplianceAnalysisType.ACCESSIBILITY:
            await self._analyze_accessibility_compliance(code, language, jurisdiction, result, model)
    
    async def _analyze_data_protection_compliance(
        self,
        code: str,
        language: CodeLanguage,
        jurisdiction: str,
        result: ComplianceAnalysisResult,
        model: Optional[OpenAIModel]
    ) -> None:
        """Analyze code for data protection compliance (GDPR, CCPA, etc.)."""
        prompt = f"""
        Analyze the following {language.value} code for data protection compliance violations in {jurisdiction}.

        ```{language.value}
        {code}
        ```

        Regulatory Context:
        {result.regulatory_context[:3000]}

        Focus on these data protection requirements:
        1. Consent mechanisms before data collection
        2. Data minimization principles
        3. Purpose limitation
        4. User rights implementation (access, deletion, portability)
        5. Privacy notices and transparency
        6. Data retention policies
        7. Cross-border data transfer safeguards
        8. Security measures for personal data

        Provide a JSON response with compliance issues:
        {{
            "issues": [
                {{
                    "regulation": "GDPR|CCPA|Other",
                    "description": "Detailed description of the compliance issue",
                    "line_number": 123,
                    "code_snippet": "problematic code section",
                    "recommendation": "Specific steps to achieve compliance",
                    "severity": "low|medium|high|critical"
                }}
            ]
        }}
        """
        
        try:
            response = await self.openai_wrapper.complete_prompt(
                prompt=prompt,
                model=model or self.default_model,
                temperature=0.1
            )
            
            analysis = self._parse_json_response(response.content)
            if analysis and "issues" in analysis:
                for issue_data in analysis["issues"]:
                    issue = ComplianceIssue(
                        regulation=issue_data.get("regulation", "unknown"),
                        jurisdiction=jurisdiction,
                        category=FeatureCategory.DATA_PROCESSING,
                        compliance_type=ComplianceAnalysisType.DATA_PROTECTION,
                        description=issue_data.get("description", ""),
                        line_number=issue_data.get("line_number"),
                        code_snippet=issue_data.get("code_snippet"),
                        recommendation=issue_data.get("recommendation", ""),
                        severity=issue_data.get("severity", "medium"),
                        regulatory_context=result.regulatory_context[:500],
                        applicable_frameworks=["GDPR", "CCPA"] if jurisdiction in ["EU", "US-CA"] else []
                    )
                    result.compliance_issues.append(issue)
                    
        except Exception as e:
            logger.error(f"Data protection compliance analysis failed: {e}")
    
    async def _analyze_child_safety_compliance(
        self,
        code: str,
        language: CodeLanguage,
        jurisdiction: str,
        result: ComplianceAnalysisResult,
        model: Optional[OpenAIModel]
    ) -> None:
        """Analyze code for child safety compliance (COPPA, etc.)."""
        prompt = f"""
        Analyze the following {language.value} code for child safety and protection compliance in {jurisdiction}.

        ```{language.value}
        {code}
        ```

        Regulatory Context:
        {result.regulatory_context[:3000]}

        Focus on these child safety requirements:
        1. Age verification mechanisms
        2. Parental consent collection
        3. Restrictions on data collection from minors
        4. Child-safe design patterns
        5. Content appropriateness controls
        6. Time limit controls for minors
        7. Protection from harmful algorithms
        8. Advertising restrictions for children

        Provide a JSON response with compliance issues:
        {{
            "issues": [
                {{
                    "regulation": "COPPA|GDPR-ICO|SB976|Other",
                    "description": "Child safety compliance issue description",
                    "line_number": 123,
                    "code_snippet": "relevant code",
                    "recommendation": "How to make it child-safe",
                    "severity": "low|medium|high|critical"
                }}
            ]
        }}
        """
        
        try:
            response = await self.openai_wrapper.complete_prompt(
                prompt=prompt,
                model=model or self.default_model,
                temperature=0.1
            )
            
            analysis = self._parse_json_response(response.content)
            if analysis and "issues" in analysis:
                for issue_data in analysis["issues"]:
                    issue = ComplianceIssue(
                        regulation=issue_data.get("regulation", "unknown"),
                        jurisdiction=jurisdiction,
                        category=FeatureCategory.USER_AUTHENTICATION,
                        compliance_type=ComplianceAnalysisType.CHILD_SAFETY,
                        description=issue_data.get("description", ""),
                        line_number=issue_data.get("line_number"),
                        code_snippet=issue_data.get("code_snippet"),
                        recommendation=issue_data.get("recommendation", ""),
                        severity=issue_data.get("severity", "medium"),
                        regulatory_context=result.regulatory_context[:500],
                        applicable_frameworks=["COPPA", "SB976"] if jurisdiction in ["US", "US-CA"] else []
                    )
                    result.compliance_issues.append(issue)
                    
        except Exception as e:
            logger.error(f"Child safety compliance analysis failed: {e}")
    
    # Add placeholder methods for other compliance types
    async def _analyze_content_moderation_compliance(self, code: str, language: CodeLanguage, jurisdiction: str, result: ComplianceAnalysisResult, model: Optional[OpenAIModel]) -> None:
        """Analyze content moderation compliance."""
        # Implementation similar to data protection analysis
        pass
    
    async def _analyze_algorithmic_transparency(self, code: str, language: CodeLanguage, jurisdiction: str, result: ComplianceAnalysisResult, model: Optional[OpenAIModel]) -> None:
        """Analyze algorithmic transparency compliance."""
        pass
    
    async def _analyze_social_media_compliance(self, code: str, language: CodeLanguage, jurisdiction: str, result: ComplianceAnalysisResult, model: Optional[OpenAIModel]) -> None:
        """Analyze social media platform compliance."""
        pass
    
    async def _analyze_cybersecurity_compliance(self, code: str, language: CodeLanguage, jurisdiction: str, result: ComplianceAnalysisResult, model: Optional[OpenAIModel]) -> None:
        """Analyze cybersecurity compliance."""
        pass
    
    async def _analyze_accessibility_compliance(self, code: str, language: CodeLanguage, jurisdiction: str, result: ComplianceAnalysisResult, model: Optional[OpenAIModel]) -> None:
        """Analyze accessibility compliance."""
        pass
    
    def _calculate_compliance_score(self, result: ComplianceAnalysisResult) -> float:
        """Calculate overall compliance score (0-100)."""
        if not result.compliance_issues:
            return 100.0
        
        # Score based on severity of issues
        total_deductions = 0
        for issue in result.compliance_issues:
            if issue.severity == "critical":
                total_deductions += 25
            elif issue.severity == "high":
                total_deductions += 15
            elif issue.severity == "medium":
                total_deductions += 10
            elif issue.severity == "low":
                total_deductions += 5
        
        return max(0.0, 100.0 - total_deductions)
    
    def _assess_risk_level(self, result: ComplianceAnalysisResult) -> str:
        """Assess overall risk level based on compliance issues."""
        if not result.compliance_issues:
            return "low"
        
        critical_issues = sum(1 for issue in result.compliance_issues if issue.severity == "critical")
        high_issues = sum(1 for issue in result.compliance_issues if issue.severity == "high")
        
        if critical_issues > 0:
            return "critical"
        elif high_issues >= 3:
            return "high"
        elif high_issues > 0 or len(result.compliance_issues) >= 5:
            return "medium"
        else:
            return "low"
    
    async def _generate_compliance_recommendations(self, result: ComplianceAnalysisResult, model: Optional[OpenAIModel]) -> List[str]:
        """Generate compliance recommendations."""
        if not result.compliance_issues:
            return ["No compliance issues detected. Continue monitoring for regulatory changes."]
        
        recommendations = []
        for issue in result.compliance_issues[:5]:  # Top 5 issues
            recommendations.append(f"{issue.compliance_type.value}: {issue.recommendation}")
        
        return recommendations
    
    async def _generate_next_steps(self, result: ComplianceAnalysisResult, model: Optional[OpenAIModel]) -> List[str]:
        """Generate actionable next steps."""
        next_steps = []
        
        if result.risk_level in ["critical", "high"]:
            next_steps.append("Immediate action required: Address critical compliance issues")
            next_steps.append("Conduct legal review with compliance team")
        
        if any("child" in issue.description.lower() for issue in result.compliance_issues):
            next_steps.append("Implement age verification mechanisms")
            next_steps.append("Review parental consent workflows")
        
        if any("data" in issue.description.lower() for issue in result.compliance_issues):
            next_steps.append("Audit data collection and processing practices")
            next_steps.append("Update privacy policies and consent mechanisms")
        
        next_steps.append("Schedule regular compliance reviews")
        return next_steps
    
    async def _generate_compliance_summary(self, result: ComplianceAnalysisResult, model: Optional[OpenAIModel]) -> str:
        """Generate compliance analysis summary."""
        try:
            prompt = f"""
            Generate a concise compliance analysis summary:

            Jurisdiction: {result.jurisdiction}
            Analysis Types: {[t.value for t in result.analysis_types]}
            Lines of Code: {result.lines_of_code}
            Compliance Issues: {len(result.compliance_issues)}
            Risk Level: {result.risk_level}
            Compliance Score: {result.overall_compliance_score}/100
            
            Data Handling Patterns: {', '.join(result.data_handling_patterns)}
            
            Key Issues:
            {chr(10).join(f"- {issue.regulation}: {issue.description[:100]}..." for issue in result.compliance_issues[:3])}

            Provide a 2-3 sentence summary highlighting the most critical compliance findings and overall regulatory risk.
            """
            
            response = await self.openai_wrapper.complete_prompt(
                prompt=prompt,
                model=model or self.default_model,
                temperature=0.3
            )
            return response.content.strip()
        except Exception as e:
            logger.error(f"Summary generation failed: {e}")
            return f"Compliance analysis completed for {result.jurisdiction} with {len(result.compliance_issues)} issues identified. Risk level: {result.risk_level}."
    
    async def batch_analyze_files_compliance(
        self,
        file_paths: List[str],
        jurisdiction: str,
        analysis_types: List[ComplianceAnalysisType],
        model: Optional[OpenAIModel] = None
    ) -> List[ComplianceAnalysisResult]:
        """
        Analyze multiple files for compliance in batch.
        
        Args:
            file_paths: List of file paths to analyze
            jurisdiction: Jurisdiction for compliance analysis
            analysis_types: Types of compliance analysis to perform
            model: Optional model override
            
        Returns:
            List[ComplianceAnalysisResult]: Compliance analysis results for all files
        """
        results = []
        
        for file_path in file_paths:
            try:
                result = await self.analyze_file_compliance(
                    file_path=file_path,
                    jurisdiction=jurisdiction,
                    analysis_types=analysis_types,
                    model=model
                )
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to analyze {file_path}: {e}")
                # Create error result
                error_result = ComplianceAnalysisResult(
                    analysis_id=self._generate_analysis_id(),
                    language=CodeLanguage.OTHER,
                    analysis_types=analysis_types,
                    jurisdiction=jurisdiction,
                    file_path=file_path,
                    summary=f"Analysis failed: {str(e)}",
                    compliance_issues=[],
                    applicable_regulations=[],
                    data_handling_patterns=[],
                    recommendations=[],
                    next_steps=[]
                )
                results.append(error_result)
        
        return results
    
    async def _analyze_python_structure(self, code: str, result: ComplianceAnalysisResult) -> ComplianceAnalysisResult:
        """Analyze Python code structure using AST."""
        try:
            tree = ast.parse(code)
            
            # Extract imports
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        result.imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    for alias in node.names:
                        result.imports.append(f"{module}.{alias.name}")
            
            # Extract functions
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func = ParsedFunction(
                        name=node.name,
                        parameters=[arg.arg for arg in node.args.args],
                        return_type=None,  # Would need type hints analysis
                        docstring=ast.get_docstring(node),
                        line_start=node.lineno,
                        line_end=node.end_lineno or node.lineno,
                        security_issues=[]
                    )
                    result.functions.append(func)
            
            # Extract classes
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    methods = []
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef):
                            method = ParsedFunction(
                                name=item.name,
                                parameters=[arg.arg for arg in item.args.args],
                                return_type=None,
                                docstring=ast.get_docstring(item),
                                line_start=item.lineno,
                                line_end=item.end_lineno or item.lineno,
                                security_issues=[]
                            )
                            methods.append(method)
                    
                    cls = ParsedClass(
                        name=node.name,
                        methods=methods,
                        attributes=[],  # Would need more sophisticated analysis
                        inheritance=[base.id for base in node.bases if isinstance(base, ast.Name)],
                        docstring=ast.get_docstring(node),
                        line_start=node.lineno,
                        line_end=node.end_lineno or node.lineno
                    )
                    result.classes.append(cls)
            
        except SyntaxError as e:
            logger.warning(f"Python syntax error during AST parsing: {e}")
        except Exception as e:
            logger.error(f"Python structure analysis failed: {e}")
        
        return result
    
    async def _ai_structure_analysis(
        self,
        code: str,
        language: CodeLanguage,
        result: ComplianceAnalysisResult,
        model: Optional[OpenAIModel]
    ) -> None:
        """AI-powered structure analysis."""
        # This method is kept for compatibility but simplified for compliance focus
        pass
    
    async def _ai_security_analysis(
        self,
        code: str,
        language: CodeLanguage,
        result: ComplianceAnalysisResult,
        model: Optional[OpenAIModel]
    ) -> None:
        """AI-powered security analysis."""
        prompt = f"""
        Perform a security analysis of the following {language.value} code:

        ```{language.value}
        {code}
        ```

        Look for:
        1. SQL injection vulnerabilities
        2. XSS vulnerabilities
        3. Authentication/authorization issues
        4. Input validation problems
        5. Cryptographic issues
        6. Information disclosure
        7. Access control issues

        Provide a JSON response with findings:
        {{
            "findings": [
                {{
                    "severity": "low|medium|high|critical",
                    "category": "sql_injection|xss|auth|input_validation|crypto|disclosure|access_control",
                    "description": "Description of the issue",
                    "line_number": 123,
                    "code_snippet": "problematic code",
                    "recommendation": "How to fix it",
                    "cwe_id": "CWE-79"
                }}
            ]
        }}
        """
        
        try:
            response = await self.openai_wrapper.complete_prompt(
                prompt=prompt,
                model=model or self.default_model,
                temperature=0.1
            )
            
            analysis = self._parse_json_response(response.content)
            if analysis and "findings" in analysis:
                for finding_data in analysis["findings"]:
                    finding = SecurityFinding(
                        severity=SecurityLevel(finding_data.get("severity", "medium")),
                        category=finding_data.get("category", "unknown"),
                        description=finding_data.get("description", ""),
                        line_number=finding_data.get("line_number"),
                        code_snippet=finding_data.get("code_snippet"),
                        recommendation=finding_data.get("recommendation", ""),
                        cwe_id=finding_data.get("cwe_id")
                    )
                    result.security_findings.append(finding)
                    
        except Exception as e:
            logger.error(f"AI security analysis failed: {e}")
    
    async def _ai_compliance_analysis(
        self,
        code: str,
        language: CodeLanguage,
        result: ComplianceAnalysisResult,
        model: Optional[OpenAIModel]
    ) -> None:
        """AI-powered compliance analysis."""
        prompt = f"""
        Analyze the following {language.value} code for regulatory compliance issues:

        ```{language.value}
        {code}
        ```

        Check for:
        1. GDPR compliance (data processing, user consent, data retention)
        2. CCPA compliance (data collection, user rights)
        3. COPPA compliance (child data protection)
        4. PCI DSS compliance (payment data handling)
        5. HIPAA compliance (health data protection)
        6. Accessibility compliance (WCAG)

        Provide a JSON response:
        {{
            "issues": [
                {{
                    "regulation": "GDPR|CCPA|COPPA|PCI_DSS|HIPAA|WCAG",
                    "category": "data_processing|user_authentication|communication|etc",
                    "description": "Description of compliance issue",
                    "line_number": 123,
                    "code_snippet": "problematic code",
                    "recommendation": "How to achieve compliance",
                    "severity": "low|medium|high|critical"
                }}
            ]
        }}
        """
        
        try:
            response = await self.openai_wrapper.complete_prompt(
                prompt=prompt,
                model=model or self.default_model,
                temperature=0.1
            )
            
            analysis = self._parse_json_response(response.content)
            if analysis and "issues" in analysis:
                for issue_data in analysis["issues"]:
                    issue = ComplianceIssue(
                        regulation=issue_data.get("regulation", "unknown"),
                        category=FeatureCategory.OTHER,  # Would need mapping
                        description=issue_data.get("description", ""),
                        line_number=issue_data.get("line_number"),
                        code_snippet=issue_data.get("code_snippet"),
                        recommendation=issue_data.get("recommendation", ""),
                        severity=issue_data.get("severity", "medium")
                    )
                    result.compliance_issues.append(issue)
                    
        except Exception as e:
            logger.error(f"AI compliance analysis failed: {e}")
    
    async def _ai_quality_analysis(
        self,
        code: str,
        language: CodeLanguage,
        result: ComplianceAnalysisResult,
        model: Optional[OpenAIModel]
    ) -> None:
        """AI-powered code quality analysis."""
        prompt = f"""
        Analyze the code quality of the following {language.value} code:

        ```{language.value}
        {code}
        ```

        Assess:
        1. Code readability and clarity
        2. Naming conventions
        3. Function/method length and complexity
        4. Code duplication
        5. Error handling
        6. Documentation quality
        7. Testing coverage implications

        Provide a JSON response:
        {{
            "readability_score": 0.0-10.0,
            "maintainability_index": 0.0-100.0,
            "issues": ["issue1", "issue2"],
            "recommendations": ["rec1", "rec2"]
        }}
        """
        
        try:
            response = await self.openai_wrapper.complete_prompt(
                prompt=prompt,
                model=model or self.default_model,
                temperature=0.1
            )
            
            analysis = self._parse_json_response(response.content)
            if analysis:
                result.maintainability_index = analysis.get("maintainability_index")
                if analysis.get("recommendations"):
                    result.recommendations.extend(analysis["recommendations"])
                    
        except Exception as e:
            logger.error(f"AI quality analysis failed: {e}")
    
    async def _ai_performance_analysis(
        self,
        code: str,
        language: CodeLanguage,
        result: ComplianceAnalysisResult,
        model: Optional[OpenAIModel]
    ) -> None:
        """AI-powered performance analysis."""
        prompt = f"""
        Analyze the performance characteristics of the following {language.value} code:

        ```{language.value}
        {code}
        ```

        Look for:
        1. Algorithmic complexity issues
        2. Memory usage patterns
        3. I/O operations efficiency
        4. Database query optimization
        5. Caching opportunities
        6. Bottlenecks and inefficiencies

        Provide a JSON response:
        {{
            "performance_issues": [
                {{
                    "type": "algorithmic|memory|io|database|caching",
                    "description": "Description of the issue",
                    "line_number": 123,
                    "severity": "low|medium|high",
                    "recommendation": "How to optimize"
                }}
            ],
            "overall_score": 0.0-10.0
        }}
        """
        
        try:
            response = await self.openai_wrapper.complete_prompt(
                prompt=prompt,
                model=model or self.default_model,
                temperature=0.1
            )
            
            analysis = self._parse_json_response(response.content)
            if analysis and "performance_issues" in analysis:
                for issue in analysis["performance_issues"]:
                    recommendation = f"Performance: {issue.get('recommendation', '')}"
                    if recommendation not in result.recommendations:
                        result.recommendations.append(recommendation)
                        
        except Exception as e:
            logger.error(f"AI performance analysis failed: {e}")
    
    async def _generate_summary(
        self,
        result: ComplianceAnalysisResult,
        model: Optional[OpenAIModel]
    ) -> str:
        """Generate an overall analysis summary."""
        prompt = f"""
        Generate a concise summary of the code analysis results:

        Language: {result.language.value}
        Lines of Code: {result.lines_of_code}
        Functions: {len(result.functions)}
        Classes: {len(result.classes)}
        Security Findings: {len(result.security_findings)}
        Compliance Issues: {len(result.compliance_issues)}
        
        Key Recommendations:
        {chr(10).join(f"- {rec}" for rec in result.recommendations[:5])}

        Provide a 2-3 sentence summary highlighting the most important findings and overall code health.
        """
        
        try:
            response = await self.openai_wrapper.complete_prompt(
                prompt=prompt,
                model=model or self.default_model,
                temperature=0.3
            )
            return response.content.strip()
        except Exception as e:
            logger.error(f"Summary generation failed: {e}")
            return f"Analysis completed for {result.language.value} code with {len(result.functions)} functions and {len(result.classes)} classes."
    
    def _detect_language(self, file_path: str) -> CodeLanguage:
        """Detect programming language from file extension."""
        extension = Path(file_path).suffix.lower()
        
        language_map = {
            '.py': CodeLanguage.PYTHON,
            '.js': CodeLanguage.JAVASCRIPT,
            '.ts': CodeLanguage.TYPESCRIPT,
            '.java': CodeLanguage.JAVA,
            '.cpp': CodeLanguage.CPP,
            '.cc': CodeLanguage.CPP,
            '.cxx': CodeLanguage.CPP,
            '.c': CodeLanguage.CPP,
            '.cs': CodeLanguage.CSHARP,
            '.go': CodeLanguage.GO,
            '.rs': CodeLanguage.RUST,
            '.kt': CodeLanguage.KOTLIN,
            '.swift': CodeLanguage.SWIFT,
            '.php': CodeLanguage.PHP,
            '.rb': CodeLanguage.RUBY
        }
        
        return language_map.get(extension, CodeLanguage.OTHER)
    
    def _parse_json_response(self, response: str) -> Optional[Dict[str, Any]]:
        """Parse JSON from AI response."""
        try:
            # Extract JSON from response using regex
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except Exception as e:
            logger.warning(f"Failed to parse JSON response: {e}")
        return None
    
    def _generate_analysis_id(self) -> str:
        """Generate a unique analysis ID."""
        return f"analysis_{int(time.time() * 1000)}_{str(uuid.uuid4())[:8]}"


# Utility functions for creating specialized compliance analyzers

def create_data_protection_analyzer() -> ComplianceCodeAnalyzer:
    """Create a compliance analyzer optimized for data protection (GDPR, CCPA)."""
    wrapper = OpenAIWrapper(
        default_model=OpenAIModel.GPT_4_TURBO,
        temperature=0.0,  # Very low temperature for consistent compliance analysis
        max_tokens=4000
    )
    return ComplianceCodeAnalyzer(openai_wrapper=wrapper)


def create_child_safety_analyzer() -> ComplianceCodeAnalyzer:
    """Create a compliance analyzer optimized for child safety (COPPA, SB976)."""
    wrapper = OpenAIWrapper(
        default_model=OpenAIModel.GPT_4_TURBO,
        temperature=0.1,  # Low temperature for consistent analysis
        max_tokens=3000
    )
    return ComplianceCodeAnalyzer(openai_wrapper=wrapper)


def create_comprehensive_compliance_analyzer() -> ComplianceCodeAnalyzer:
    """Create a comprehensive compliance analyzer for all regulatory areas."""
    wrapper = OpenAIWrapper(
        default_model=OpenAIModel.GPT_4_TURBO,
        temperature=0.1,  # Low temperature for consistent compliance analysis
        max_tokens=5000
    )
    return ComplianceCodeAnalyzer(openai_wrapper=wrapper)


def create_jurisdiction_specific_analyzer(jurisdiction: str) -> ComplianceCodeAnalyzer:
    """Create a compliance analyzer optimized for a specific jurisdiction."""
    wrapper = OpenAIWrapper(
        default_model=OpenAIModel.GPT_4_TURBO,
        temperature=0.0,  # Very low temperature for jurisdiction-specific analysis
        max_tokens=4000
    )
    analyzer = ComplianceCodeAnalyzer(openai_wrapper=wrapper)
    # Could pre-load jurisdiction-specific context here
    return analyzer
