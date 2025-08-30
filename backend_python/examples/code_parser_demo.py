#!/usr/bin/env python3
"""
Code Parser Agent Demo

This script demonstrates how to use the CodeParserAgent to analyze code
for various purposes including security, compliance, and quality analysis.

Requirements:
- OPENAI_API_KEY environment variable set
- Python 3.8+
- Required dependencies installed
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the src directory to the path so we can import our modules
sys.path.append(str(Path(__file__).parent.parent / "src"))

from agents.code_parser_agent import (
    CodeParserAgent,
    CodeLanguage,
    AnalysisType,
    create_security_parser,
    create_compliance_parser,
    create_general_parser
)
from agents.openai_wrapper import OpenAIModel


# Sample code snippets for testing
SAMPLE_PYTHON_CODE = '''
import sqlite3
import hashlib
from flask import Flask, request, render_template

app = Flask(__name__)

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    # Potential SQL injection vulnerability
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute(query)
    user = cursor.fetchone()
    
    if user:
        return f"Welcome {username}!"
    else:
        return "Invalid credentials"

@app.route('/profile/<user_id>')
def profile(user_id):
    # Potential unauthorized access
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    
    # XSS vulnerability - direct rendering without escaping
    return f"<h1>Profile for {user[1]}</h1><p>Email: {user[2]}</p>"

def hash_password(password):
    # Weak hashing algorithm
    return hashlib.md5(password.encode()).hexdigest()

class UserManager:
    """Manages user operations."""
    
    def __init__(self):
        self.db_path = 'users.db'
    
    def create_user(self, username, password, email):
        """Create a new user."""
        # Missing input validation
        hashed_pw = hash_password(password)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Potential race condition
        cursor.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)",
                      (username, hashed_pw, email))
        conn.commit()
        conn.close()
    
    def get_user_data(self, user_id):
        """Get user data - potential privacy violation."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        return cursor.fetchone()  # Returns all user data including sensitive info

if __name__ == '__main__':
    app.run(debug=True)  # Debug mode in production
'''

SAMPLE_JAVASCRIPT_CODE = '''
const express = require('express');
const jwt = require('jsonwebtoken');
const bcrypt = require('bcrypt');
const app = express();

// Insecure JWT secret
const JWT_SECRET = 'secret123';

app.use(express.json());

// User authentication endpoint
app.post('/auth', async (req, res) => {
    const { username, password } = req.body;
    
    // No input validation
    const user = await getUserFromDB(username);
    
    if (user && await bcrypt.compare(password, user.password)) {
        // JWT with no expiration
        const token = jwt.sign({ userId: user.id }, JWT_SECRET);
        
        // Logging sensitive information
        console.log(`User ${username} logged in with token: ${token}`);
        
        res.json({ token, userId: user.id });
    } else {
        res.status(401).json({ error: 'Invalid credentials' });
    }
});

// Protected endpoint with weak authorization
app.get('/admin/users', (req, res) => {
    const token = req.headers.authorization;
    
    try {
        // No bearer token format check
        const decoded = jwt.verify(token, JWT_SECRET);
        
        // No role-based access control
        const users = getAllUsers(); // Returns all user data
        res.json(users);
    } catch (error) {
        res.status(401).json({ error: 'Invalid token' });
    }
});

// GDPR violation - no data retention policy
app.get('/user/:id/data', (req, res) => {
    const userId = req.params.id;
    
    // No user consent check
    const userData = {
        personalInfo: getUserPersonalData(userId),
        behaviorData: getUserBehaviorData(userId),
        locationData: getUserLocationHistory(userId), // Sensitive location data
        financialData: getUserFinancialData(userId)   // PCI DSS concern
    };
    
    res.json(userData);
});

// Vulnerable to prototype pollution
app.post('/settings', (req, res) => {
    const settings = req.body;
    
    // Dangerous merge without validation
    Object.assign(global.config, settings);
    
    res.json({ success: true });
});

app.listen(3000, () => {
    console.log('Server running on port 3000');
});
'''


async def demo_basic_analysis():
    """Demonstrate basic code analysis functionality."""
    print("=== Basic Code Analysis Demo ===\n")
    
    # Create a general-purpose parser
    parser = create_general_parser()
    
    # Analyze the Python sample
    print("Analyzing Python code for structure and quality...")
    result = await parser.parse_code(
        code=SAMPLE_PYTHON_CODE,
        language=CodeLanguage.PYTHON,
        analysis_types=[AnalysisType.STRUCTURE_ANALYSIS, AnalysisType.CODE_QUALITY]
    )
    
    print(f"Analysis ID: {result.analysis_id}")
    print(f"Language: {result.language}")
    print(f"Lines of Code: {result.lines_of_code}")
    print(f"Processing Time: {result.processing_time_ms}ms")
    print(f"Functions Found: {len(result.functions)}")
    print(f"Classes Found: {len(result.classes)}")
    print(f"Imports Found: {len(result.imports)}")
    
    if result.functions:
        print("\nFunctions:")
        for func in result.functions[:3]:  # Show first 3
            print(f"  - {func.name}() (lines {func.line_start}-{func.line_end})")
    
    if result.classes:
        print("\nClasses:")
        for cls in result.classes:
            print(f"  - {cls.name} (lines {cls.line_start}-{cls.line_end})")
            print(f"    Methods: {[m.name for m in cls.methods]}")
    
    print(f"\nSummary: {result.summary}")
    
    if result.recommendations:
        print("\nRecommendations:")
        for rec in result.recommendations[:3]:
            print(f"  - {rec}")
    
    print("\n" + "="*60 + "\n")


async def demo_security_analysis():
    """Demonstrate security-focused analysis."""
    print("=== Security Analysis Demo ===\n")
    
    # Create a security-focused parser
    parser = create_security_parser()
    
    # Analyze JavaScript code for security issues
    print("Analyzing JavaScript code for security vulnerabilities...")
    result = await parser.parse_code(
        code=SAMPLE_JAVASCRIPT_CODE,
        language=CodeLanguage.JAVASCRIPT,
        analysis_types=[AnalysisType.SECURITY_AUDIT]
    )
    
    print(f"Security Findings: {len(result.security_findings)}")
    
    if result.security_findings:
        print("\nSecurity Issues Found:")
        for finding in result.security_findings:
            print(f"  [{finding.severity.upper()}] {finding.category}")
            print(f"    Description: {finding.description}")
            if finding.line_number:
                print(f"    Line: {finding.line_number}")
            print(f"    Recommendation: {finding.recommendation}")
            if finding.cwe_id:
                print(f"    CWE: {finding.cwe_id}")
            print()
    
    print("\n" + "="*60 + "\n")


async def demo_compliance_analysis():
    """Demonstrate compliance-focused analysis."""
    print("=== Compliance Analysis Demo ===\n")
    
    # Create a compliance-focused parser
    parser = create_compliance_parser()
    
    # Analyze Python code for compliance issues
    print("Analyzing Python code for regulatory compliance...")
    result = await parser.parse_code(
        code=SAMPLE_PYTHON_CODE,
        language=CodeLanguage.PYTHON,
        analysis_types=[AnalysisType.COMPLIANCE_SCAN]
    )
    
    print(f"Compliance Issues: {len(result.compliance_issues)}")
    
    if result.compliance_issues:
        print("\nCompliance Issues Found:")
        for issue in result.compliance_issues:
            print(f"  [{issue.severity.upper()}] {issue.regulation}")
            print(f"    Category: {issue.category}")
            print(f"    Description: {issue.description}")
            if issue.line_number:
                print(f"    Line: {issue.line_number}")
            print(f"    Recommendation: {issue.recommendation}")
            print()
    
    print("\n" + "="*60 + "\n")


async def demo_comprehensive_analysis():
    """Demonstrate comprehensive analysis with all features."""
    print("=== Comprehensive Analysis Demo ===\n")
    
    parser = CodeParserAgent(default_model=OpenAIModel.GPT_4_TURBO)
    
    # Analyze with all analysis types
    print("Running comprehensive analysis on JavaScript code...")
    result = await parser.parse_code(
        code=SAMPLE_JAVASCRIPT_CODE,
        language=CodeLanguage.JAVASCRIPT,
        analysis_types=[
            AnalysisType.STRUCTURE_ANALYSIS,
            AnalysisType.SECURITY_AUDIT,
            AnalysisType.COMPLIANCE_SCAN,
            AnalysisType.CODE_QUALITY,
            AnalysisType.PERFORMANCE_REVIEW
        ]
    )
    
    print("=== COMPREHENSIVE ANALYSIS RESULTS ===")
    print(f"Analysis ID: {result.analysis_id}")
    print(f"Language: {result.language}")
    print(f"Lines of Code: {result.lines_of_code}")
    print(f"Processing Time: {result.processing_time_ms}ms")
    print(f"Model Used: {result.model_used}")
    
    print(f"\n📊 METRICS:")
    print(f"  • Complexity Score: {result.complexity_score}")
    print(f"  • Maintainability Index: {result.maintainability_index}")
    
    print(f"\n🔍 FINDINGS SUMMARY:")
    print(f"  • Functions: {len(result.functions)}")
    print(f"  • Classes: {len(result.classes)}")
    print(f"  • Imports: {len(result.imports)}")
    print(f"  • Security Issues: {len(result.security_findings)}")
    print(f"  • Compliance Issues: {len(result.compliance_issues)}")
    
    print(f"\n📝 SUMMARY:")
    print(f"  {result.summary}")
    
    if result.security_findings:
        print(f"\n🚨 TOP SECURITY CONCERNS:")
        critical_findings = [f for f in result.security_findings if f.severity.value == 'critical']
        high_findings = [f for f in result.security_findings if f.severity.value == 'high']
        
        for finding in (critical_findings + high_findings)[:3]:
            print(f"  [{finding.severity.upper()}] {finding.description}")
    
    if result.recommendations:
        print(f"\n💡 KEY RECOMMENDATIONS:")
        for rec in result.recommendations[:5]:
            print(f"  • {rec}")
    
    print("\n" + "="*60 + "\n")


async def demo_file_analysis():
    """Demonstrate file-based analysis."""
    print("=== File Analysis Demo ===\n")
    
    # Create a temporary Python file for demonstration
    test_file_path = "/tmp/test_code.py"
    
    with open(test_file_path, 'w') as f:
        f.write(SAMPLE_PYTHON_CODE)
    
    parser = create_general_parser()
    
    try:
        print(f"Analyzing file: {test_file_path}")
        result = await parser.analyze_file(
            file_path=test_file_path,
            analysis_types=[AnalysisType.STRUCTURE_ANALYSIS, AnalysisType.SECURITY_AUDIT]
        )
        
        print(f"File: {result.file_path}")
        print(f"Language: {result.language} (auto-detected)")
        print(f"Analysis completed in {result.processing_time_ms}ms")
        
        if result.security_findings:
            print(f"\nSecurity findings: {len(result.security_findings)}")
            for finding in result.security_findings[:2]:
                print(f"  - {finding.description}")
    
    finally:
        # Clean up
        if os.path.exists(test_file_path):
            os.remove(test_file_path)
    
    print("\n" + "="*60 + "\n")


async def demo_batch_analysis():
    """Demonstrate batch file analysis."""
    print("=== Batch Analysis Demo ===\n")
    
    # Create temporary files for batch analysis
    test_files = [
        ("/tmp/test1.py", SAMPLE_PYTHON_CODE),
        ("/tmp/test2.js", SAMPLE_JAVASCRIPT_CODE)
    ]
    
    # Write test files
    for file_path, content in test_files:
        with open(file_path, 'w') as f:
            f.write(content)
    
    parser = create_security_parser()
    
    try:
        print("Analyzing multiple files in batch...")
        results = await parser.batch_analyze_files(
            file_paths=[f[0] for f in test_files],
            analysis_types=[AnalysisType.SECURITY_AUDIT, AnalysisType.CODE_QUALITY]
        )
        
        print(f"Analyzed {len(results)} files:")
        
        for i, result in enumerate(results):
            print(f"\n📁 File {i+1}: {result.file_path}")
            print(f"   Language: {result.language}")
            print(f"   Security Findings: {len(result.security_findings)}")
            print(f"   Processing Time: {result.processing_time_ms}ms")
            
            if result.security_findings:
                critical_count = sum(1 for f in result.security_findings if f.severity.value == 'critical')
                high_count = sum(1 for f in result.security_findings if f.severity.value == 'high')
                print(f"   Critical Issues: {critical_count}, High Issues: {high_count}")
    
    finally:
        # Clean up test files
        for file_path, _ in test_files:
            if os.path.exists(file_path):
                os.remove(file_path)
    
    print("\n" + "="*60 + "\n")


async def main():
    """Run all demonstration functions."""
    print("🤖 Code Parser Agent Demonstration\n")
    print("This demo shows various capabilities of the CodeParserAgent")
    print("for analyzing code security, compliance, and quality.\n")
    
    # Check if OpenAI API key is available
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY environment variable not set!")
        print("Please set your OpenAI API key to run this demo.")
        return
    
    try:
        # Run all demos
        await demo_basic_analysis()
        await demo_security_analysis()
        await demo_compliance_analysis()
        await demo_comprehensive_analysis()
        await demo_file_analysis()
        await demo_batch_analysis()
        
        print("✅ All demonstrations completed successfully!")
        print("\n💡 Tips for using CodeParserAgent:")
        print("   • Use create_security_parser() for security-focused analysis")
        print("   • Use create_compliance_parser() for regulatory compliance")
        print("   • Use create_general_parser() for balanced analysis")
        print("   • Combine multiple AnalysisType values for comprehensive results")
        print("   • Use batch_analyze_files() for processing multiple files efficiently")
        
    except Exception as e:
        print(f"❌ Error during demonstration: {e}")
        print("Make sure you have:")
        print("  1. Valid OpenAI API key set in OPENAI_API_KEY")
        print("  2. All required dependencies installed")
        print("  3. Proper Python path configuration")


if __name__ == "__main__":
    asyncio.run(main())
