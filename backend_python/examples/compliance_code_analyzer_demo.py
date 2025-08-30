#!/usr/bin/env python3
"""
Compliance Code Analyzer Demo

This script demonstrates how to use the ComplianceCodeAnalyzer to analyze code
for regulatory compliance violations using AI and RAG for regulatory context.

Key Features:
- Jurisdiction-specific compliance analysis
- Integration with RAG database for regulatory context
- Data protection compliance (GDPR, CCPA)
- Child safety compliance (COPPA, SB976)
- Risk assessment and compliance scoring
- Actionable recommendations

Requirements:
- OPENAI_API_KEY environment variable set
- RAG database with regulatory documents indexed
- Python 3.8+
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the src directory to the path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from agents.code_parser_agent import (
    ComplianceCodeAnalyzer,
    CodeLanguage,
    ComplianceAnalysisType,
    create_data_protection_analyzer,
    create_child_safety_analyzer,
    create_comprehensive_compliance_analyzer,
    create_jurisdiction_specific_analyzer
)
from agents.openai_wrapper import OpenAIModel


# Sample problematic code for compliance testing
GDPR_VIOLATION_CODE = '''
import requests
from flask import Flask, request, render_template
import sqlite3

app = Flask(__name__)

@app.route('/register', methods=['POST'])
def register_user():
    # GDPR VIOLATIONS: No consent mechanism, excessive data collection
    email = request.form['email']
    name = request.form['name']
    phone = request.form['phone']
    address = request.form['address']
    date_of_birth = request.form['dob']
    ip_address = request.environ['REMOTE_ADDR']
    user_agent = request.headers.get('User-Agent')
    
    # Automatically collect location without consent
    location_response = requests.get(f'http://ipapi.co/{ip_address}/json/')
    location_data = location_response.json()
    
    # Store everything without user knowledge or consent
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (email, name, phone, address, dob, ip, user_agent, 
                          country, city, lat, lon, timezone)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (email, name, phone, address, date_of_birth, ip_address, user_agent,
          location_data['country'], location_data['city'], 
          location_data['latitude'], location_data['longitude'],
          location_data['timezone']))
    conn.commit()
    
    # Share data with third parties without consent
    analytics_data = {
        'user_email': email,
        'registration_ip': ip_address,
        'location': location_data,
        'timestamp': datetime.now().isoformat()
    }
    requests.post('https://analytics-partner.com/track', json=analytics_data)
    
    return "Registration successful!"

@app.route('/user/<user_id>/data')
def get_user_data(user_id):
    # GDPR VIOLATION: No access controls, returns all personal data
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user_data = cursor.fetchone()
    
    # Return sensitive data without verification
    return {
        'email': user_data[1],
        'name': user_data[2],
        'phone': user_data[3],
        'address': user_data[4],
        'dob': user_data[5],
        'ip_address': user_data[6],
        'location': f"{user_data[8]}, {user_data[9]}"
    }

# NO deletion endpoint - GDPR Right to Erasure violation
# NO data portability endpoint - GDPR Right to Data Portability violation
# NO privacy policy or consent management
'''

COPPA_VIOLATION_CODE = '''
const express = require('express');
const app = express();

app.use(express.json());

// COPPA VIOLATIONS: No age verification, collects from children
app.post('/kids-signup', (req, res) => {
    const { username, email, realName, age, school, parentEmail } = req.body;
    
    // VIOLATION: Collects data from children under 13 without parental consent
    if (age < 13) {
        // Still processes the registration without parental verification
        console.log(`Registering child user: ${realName}, age ${age}`);
        
        // VIOLATION: Collects excessive data from children
        const childProfile = {
            username,
            email,
            realName,
            age,
            school,
            parentEmail,
            registrationDate: new Date(),
            ipAddress: req.ip,
            userAgent: req.headers['user-agent']
        };
        
        // VIOLATION: Stores child data without proper safeguards
        database.children.insert(childProfile);
        
        // VIOLATION: Sends marketing emails to children
        sendWelcomeEmail(email, realName);
        
        res.json({ success: true, message: 'Welcome to our kids platform!' });
    }
});

// VIOLATION: Targeted advertising to children
app.get('/kids-ads/:userId', (req, res) => {
    const { userId } = req.params;
    const childData = database.children.findOne({ id: userId });
    
    // Creates behavioral profile of child for advertising
    const ads = generateTargetedAds(childData.interests, childData.age, childData.school);
    
    res.json({ ads });
});

// VIOLATION: No parental control mechanisms
app.post('/kids-friend-request', (req, res) => {
    const { fromUserId, toUserId } = req.body;
    
    // Allows children to connect with unknown users
    // No verification of who they're connecting with
    processConnection(fromUserId, toUserId);
    
    res.json({ success: true });
});

// VIOLATION: Collects location data from children
app.post('/kids-checkin', (req, res) => {
    const { userId, latitude, longitude, placeName } = req.body;
    
    // Tracks and stores child's location without parental consent
    database.childLocations.insert({
        userId,
        latitude,
        longitude,
        placeName,
        timestamp: new Date()
    });
    
    res.json({ success: true });
});
'''

SOCIAL_MEDIA_COMPLIANCE_CODE = '''
# Social Media Platform Code - Multiple Compliance Issues

import datetime
from flask import Flask, request, jsonify
import tensorflow as tf
import numpy as np

app = Flask(__name__)

class ContentRecommendationEngine:
    """AI recommendation system - potential algorithmic bias issues"""
    
    def __init__(self):
        self.model = tf.keras.models.load_model('recommendation_model.h5')
        # ISSUE: No bias testing or algorithmic transparency
    
    def recommend_content(self, user_id, user_demographics):
        # ALGORITHMIC TRANSPARENCY VIOLATION: Black box recommendations
        # No explanation of how recommendations are generated
        
        # POTENTIAL BIAS: Using demographic data for recommendations
        features = np.array([
            user_demographics['age'],
            user_demographics['gender'],  # Potential gender bias
            user_demographics['race'],    # Potential racial bias
            user_demographics['income']   # Socioeconomic bias
        ])
        
        # Model prediction without bias checks
        recommendations = self.model.predict([features])
        
        # ISSUE: No content diversity requirements
        return recommendations.tolist()

@app.route('/api/feed/<user_id>')
def generate_feed(user_id):
    """Generate personalized content feed"""
    user = database.get_user(user_id)
    
    # CHILD SAFETY ISSUE: No age-appropriate filtering
    if user['age'] < 18:
        # Still shows same content as adults
        pass
    
    # TIME MANAGEMENT ISSUE: No usage limits for minors
    # SB976 VIOLATION: No time restrictions for California minors
    
    # Generate algorithmic recommendations
    recommender = ContentRecommendationEngine()
    recommendations = recommender.recommend_content(user_id, user)
    
    # CONTENT MODERATION ISSUE: Insufficient filtering
    content_feed = []
    for content_id in recommendations:
        content = database.get_content(content_id)
        
        # Basic profanity filter only - insufficient for harmful content
        if not contains_profanity(content['text']):
            content_feed.append(content)
    
    return jsonify(content_feed)

@app.route('/api/report-content', methods=['POST'])
def report_content():
    """Content reporting system"""
    report_data = request.json
    
    # CONTENT MODERATION ISSUE: No priority system for serious reports
    # DSA VIOLATION: No systematic risk assessment
    
    # Simple queue without prioritization
    moderation_queue.append(report_data)
    
    return jsonify({'status': 'reported'})

@app.route('/api/user-data/<user_id>')
def get_user_insights(user_id):
    """Return user analytics and insights"""
    user_data = database.get_user_full_profile(user_id)
    
    # PRIVACY VIOLATION: Excessive data exposure
    insights = {
        'screen_time_daily': user_data['usage_patterns'],
        'interaction_patterns': user_data['clicks_likes_shares'],
        'emotional_state_analysis': analyze_emotional_state(user_data),
        'predicted_behaviors': predict_future_actions(user_data),
        'vulnerability_score': calculate_vulnerability(user_data),  # Problematic
        'addiction_indicators': user_data['addiction_signals']     # Concerning
    }
    
    # TRANSPARENCY ISSUE: No clear explanation of data use
    return jsonify(insights)

def analyze_emotional_state(user_data):
    """Analyze user's emotional state from behavior"""
    # ETHICAL ISSUE: Emotional manipulation potential
    # Could be used to show content when user is vulnerable
    
    emotional_indicators = {
        'depression_signals': detect_depression_patterns(user_data),
        'anxiety_levels': measure_anxiety_indicators(user_data),
        'loneliness_score': calculate_loneliness(user_data)
    }
    
    return emotional_indicators

# MISSING: Comprehensive content moderation for hate speech, misinformation
# MISSING: Proper age verification systems
# MISSING: Algorithmic impact assessments
# MISSING: User control over recommendation algorithms
# MISSING: Data deletion capabilities
# MISSING: Transparent community guidelines enforcement
'''


async def demo_data_protection_analysis():
    """Demonstrate GDPR/CCPA compliance analysis."""
    print("=== Data Protection Compliance Analysis (GDPR/CCPA) ===\n")
    
    analyzer = create_data_protection_analyzer()
    
    # Analyze the GDPR violation code for EU jurisdiction
    print("Analyzing code for GDPR compliance violations (EU jurisdiction)...")
    result = await analyzer.analyze_code_compliance(
        code=GDPR_VIOLATION_CODE,
        language=CodeLanguage.PYTHON,
        jurisdiction="EU",
        analysis_types=[ComplianceAnalysisType.DATA_PROTECTION],
        feature_description="User registration system that collects personal data and shares with third parties"
    )
    
    print(f"Analysis ID: {result.analysis_id}")
    print(f"Jurisdiction: {result.jurisdiction}")
    print(f"Compliance Score: {result.overall_compliance_score}/100")
    print(f"Risk Level: {result.risk_level.upper()}")
    print(f"RAG Sources Used: {result.rag_sources_used}")
    
    print(f"\nData Handling Patterns Detected:")
    for pattern in result.data_handling_patterns:
        print(f"  • {pattern}")
    
    print(f"\nCompliance Issues Found: {len(result.compliance_issues)}")
    for i, issue in enumerate(result.compliance_issues[:3], 1):
        print(f"\n  Issue {i} [{issue.severity.upper()}]:")
        print(f"    Regulation: {issue.regulation}")
        print(f"    Type: {issue.compliance_type.value}")
        print(f"    Description: {issue.description}")
        print(f"    Recommendation: {issue.recommendation}")
        if issue.line_number:
            print(f"    Line: {issue.line_number}")
    
    print(f"\nTop Recommendations:")
    for i, rec in enumerate(result.recommendations[:3], 1):
        print(f"  {i}. {rec}")
    
    print(f"\nNext Steps:")
    for i, step in enumerate(result.next_steps[:3], 1):
        print(f"  {i}. {step}")
    
    print(f"\nSummary: {result.summary}")
    print("\n" + "="*70 + "\n")


async def demo_child_safety_analysis():
    """Demonstrate COPPA/child safety compliance analysis."""
    print("=== Child Safety Compliance Analysis (COPPA/SB976) ===\n")
    
    analyzer = create_child_safety_analyzer()
    
    # Analyze for US-CA jurisdiction (covers both COPPA and SB976)
    print("Analyzing code for child safety compliance (US-CA jurisdiction)...")
    result = await analyzer.analyze_code_compliance(
        code=COPPA_VIOLATION_CODE,
        language=CodeLanguage.JAVASCRIPT,
        jurisdiction="US-CA",
        analysis_types=[ComplianceAnalysisType.CHILD_SAFETY],
        feature_description="Children's platform with signup, social features, and location tracking"
    )
    
    print(f"Analysis ID: {result.analysis_id}")
    print(f"Jurisdiction: {result.jurisdiction}")
    print(f"Compliance Score: {result.overall_compliance_score}/100")
    print(f"Risk Level: {result.risk_level.upper()}")
    
    print(f"\nChild Safety Issues Found: {len(result.compliance_issues)}")
    for i, issue in enumerate(result.compliance_issues, 1):
        print(f"\n  Issue {i} [{issue.severity.upper()}]:")
        print(f"    Regulation: {issue.regulation}")
        print(f"    Description: {issue.description}")
        print(f"    Recommendation: {issue.recommendation}")
    
    print(f"\nNext Steps:")
    for i, step in enumerate(result.next_steps, 1):
        print(f"  {i}. {step}")
    
    print("\n" + "="*70 + "\n")


async def demo_comprehensive_social_media_analysis():
    """Demonstrate comprehensive compliance analysis for social media platform."""
    print("=== Comprehensive Social Media Compliance Analysis ===\n")
    
    analyzer = create_comprehensive_compliance_analyzer()
    
    # Analyze for EU jurisdiction (DSA, GDPR, AI Act considerations)
    print("Analyzing social media platform code for comprehensive compliance...")
    result = await analyzer.analyze_code_compliance(
        code=SOCIAL_MEDIA_COMPLIANCE_CODE,
        language=CodeLanguage.PYTHON,
        jurisdiction="EU",
        analysis_types=[ComplianceAnalysisType.COMPREHENSIVE],
        feature_description="Social media platform with AI recommendations, content moderation, and user analytics"
    )
    
    print(f"Analysis ID: {result.analysis_id}")
    print(f"Jurisdiction: {result.jurisdiction}")
    print(f"Analysis Types: {[t.value for t in result.analysis_types]}")
    print(f"Compliance Score: {result.overall_compliance_score}/100")
    print(f"Risk Level: {result.risk_level.upper()}")
    print(f"Processing Time: {result.processing_time_ms}ms")
    
    print(f"\nData Handling Patterns:")
    for pattern in result.data_handling_patterns:
        print(f"  • {pattern}")
    
    print(f"\nCompliance Issues by Type:")
    issues_by_type = {}
    for issue in result.compliance_issues:
        issue_type = issue.compliance_type.value
        if issue_type not in issues_by_type:
            issues_by_type[issue_type] = []
        issues_by_type[issue_type].append(issue)
    
    for compliance_type, issues in issues_by_type.items():
        print(f"\n  {compliance_type.replace('_', ' ').title()} ({len(issues)} issues):")
        for issue in issues[:2]:  # Show top 2 per type
            print(f"    • {issue.description[:100]}...")
    
    print(f"\nRegulatory Context Used:")
    if result.regulatory_context:
        context_preview = result.regulatory_context[:300] + "..." if len(result.regulatory_context) > 300 else result.regulatory_context
        print(f"  {context_preview}")
    
    print(f"\nPriority Recommendations:")
    for i, rec in enumerate(result.recommendations[:5], 1):
        print(f"  {i}. {rec}")
    
    print(f"\nSummary: {result.summary}")
    print("\n" + "="*70 + "\n")


async def demo_batch_analysis():
    """Demonstrate batch analysis of multiple files."""
    print("=== Batch Compliance Analysis ===\n")
    
    # Create temporary files for demonstration
    test_files = [
        ("/tmp/gdpr_violations.py", GDPR_VIOLATION_CODE),
        ("/tmp/coppa_violations.js", COPPA_VIOLATION_CODE),
        ("/tmp/social_platform.py", SOCIAL_MEDIA_COMPLIANCE_CODE)
    ]
    
    # Write test files
    for file_path, content in test_files:
        with open(file_path, 'w') as f:
            f.write(content)
    
    analyzer = create_comprehensive_compliance_analyzer()
    
    try:
        print("Analyzing multiple files for compliance violations...")
        results = await analyzer.batch_analyze_files_compliance(
            file_paths=[f[0] for f in test_files],
            jurisdiction="EU",
            analysis_types=[ComplianceAnalysisType.COMPREHENSIVE]
        )
        
        print(f"Analyzed {len(results)} files:\n")
        
        for i, result in enumerate(results, 1):
            print(f"📁 File {i}: {result.file_path}")
            print(f"   Language: {result.language.value}")
            print(f"   Risk Level: {result.risk_level.upper()}")
            print(f"   Compliance Score: {result.overall_compliance_score}/100")
            print(f"   Issues Found: {len(result.compliance_issues)}")
            print(f"   Processing Time: {result.processing_time_ms}ms")
            
            # Show most critical issue
            critical_issues = [issue for issue in result.compliance_issues if issue.severity == "critical"]
            if critical_issues:
                print(f"   🚨 Critical Issue: {critical_issues[0].description[:100]}...")
            print()
    
    finally:
        # Clean up test files
        for file_path, _ in test_files:
            if os.path.exists(file_path):
                os.remove(file_path)
    
    print("="*70 + "\n")


async def demo_jurisdiction_comparison():
    """Demonstrate jurisdiction-specific analysis comparison."""
    print("=== Jurisdiction-Specific Compliance Comparison ===\n")
    
    jurisdictions = ["EU", "US-CA", "US"]
    sample_code = '''
def collect_user_data(request):
    user_data = {
        'email': request.form['email'],
        'age': int(request.form['age']),
        'location': get_user_location(request.remote_addr),
        'device_info': request.headers.get('User-Agent')
    }
    
    # Store data without explicit consent mechanism
    database.store_user_data(user_data)
    
    # Share with advertising partners
    send_to_ad_network(user_data)
    
    return "Data collected successfully"
'''
    
    print("Comparing compliance requirements across jurisdictions...")
    print("Code: Basic user data collection with sharing\n")
    
    for jurisdiction in jurisdictions:
        print(f"--- {jurisdiction} Analysis ---")
        
        analyzer = create_jurisdiction_specific_analyzer(jurisdiction)
        result = await analyzer.analyze_code_compliance(
            code=sample_code,
            language=CodeLanguage.PYTHON,
            jurisdiction=jurisdiction,
            analysis_types=[ComplianceAnalysisType.DATA_PROTECTION],
            feature_description="User data collection with third-party sharing"
        )
        
        print(f"Risk Level: {result.risk_level.upper()}")
        print(f"Compliance Score: {result.overall_compliance_score}/100")
        print(f"Issues: {len(result.compliance_issues)}")
        
        if result.compliance_issues:
            top_issue = result.compliance_issues[0]
            print(f"Primary Concern: {top_issue.description[:150]}...")
        
        print()
    
    print("="*70 + "\n")


async def main():
    """Run all compliance analysis demonstrations."""
    print("🛡️  Compliance Code Analyzer Demonstration\n")
    print("This demo shows specialized compliance analysis capabilities")
    print("using AI and RAG for regulatory context.\n")
    
    # Check if OpenAI API key is available
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY environment variable not set!")
        print("Please set your OpenAI API key to run this demo.")
        return
    
    try:
        # Run all demonstrations
        await demo_data_protection_analysis()
        await demo_child_safety_analysis()
        await demo_comprehensive_social_media_analysis()
        await demo_batch_analysis()
        await demo_jurisdiction_comparison()
        
        print("✅ All compliance analysis demonstrations completed successfully!")
        print("\n💡 Key Features Demonstrated:")
        print("   • RAG-enhanced regulatory context")
        print("   • Jurisdiction-specific compliance analysis")
        print("   • Multiple compliance domains (data protection, child safety, etc.)")
        print("   • Risk assessment and compliance scoring")
        print("   • Actionable recommendations and next steps")
        print("   • Batch analysis capabilities")
        print("   • Cross-jurisdiction compliance comparison")
        
    except Exception as e:
        print(f"❌ Error during demonstration: {e}")
        print("Make sure you have:")
        print("  1. Valid OpenAI API key set in OPENAI_API_KEY")
        print("  2. RAG database with regulatory documents indexed")
        print("  3. All required dependencies installed")


if __name__ == "__main__":
    asyncio.run(main())
