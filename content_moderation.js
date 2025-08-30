/**
 * Content Moderation System with Geo-Specific Compliance
 * Handles user-generated content moderation across different jurisdictions
 * with varying legal requirements for content filtering and age restrictions.
 */

class GlobalContentModerator {
    constructor() {
        this.ageRestrictedCountries = ['KR', 'DE', 'AU', 'UK', 'FR'];
        this.strictContentCountries = ['SG', 'AE', 'CN', 'IN'];
        this.coppaApplicableRegions = ['US', 'CA'];
    }

    /**
     * Moderate user-generated content based on geographic location
     * 
     * COMPLIANCE NOTE: Content moderation requirements vary by jurisdiction:
     * - Germany: NetzDG (Network Enforcement Act) - strict hate speech removal
     * - EU: Digital Services Act - content transparency and user appeals
     * - South Korea: Youth Protection Act - age-appropriate content filtering
     * - Singapore: POFMA - misinformation and fake news regulations
     * - Australia: Online Safety Act - cyberbullying and harmful content
     * - US: COPPA - special protections for children's content
     */
    async moderateContent(content, userProfile) {
        const { text, images, videos } = content;
        const { age, country, userId } = userProfile;
        
        // Age-based content filtering (COPPA, Youth Protection Acts)
        if (age < 13 && this.coppaApplicableRegions.includes(country)) {
            return this.applyCoppaContentFiltering(content, userProfile);
        }
        
        if (age < 18 && this.ageRestrictedCountries.includes(country)) {
            return this.applyMinorContentFiltering(content, userProfile);
        }
        
        // Country-specific content regulations
        const moderationResult = await this.applyCountrySpecificRules(content, country);
        
        // Log moderation decision for transparency reporting
        this.logModerationDecision(userId, content, moderationResult, country);
        
        return moderationResult;
    }

    /**
     * Apply COPPA-compliant content filtering for US children under 13
     */
    applyCoppaContentFiltering(content, userProfile) {
        const filteredContent = {
            ...content,
            personalInfoRemoved: true,
            locationDataBlocked: true,
            contactInfoHidden: true,
            advertisingRestricted: true
        };
        
        return {
            approved: true,
            content: filteredContent,
            restrictions: [
                'No personal information collection',
                'No behavioral advertising',
                'No location data processing',
                'Parental controls enabled'
            ],
            complianceFlags: ['COPPA_MINOR_PROTECTION']
        };
    }

    /**
     * Apply age-appropriate content filtering for minors
     * 
     * COMPLIANCE NOTE: Different countries have different age thresholds:
     * - EU: 16 years for data processing consent (GDPR)
     * - South Korea: 14 years (Youth Protection Act)
     * - Germany: 16 years (JuSchG - Youth Protection Act)
     * - Australia: 18 years for certain content types
     */
    applyMinorContentFiltering(content, userProfile) {
        const { age, country } = userProfile;
        
        // South Korea Youth Protection Act - stricter for under 14
        if (country === 'KR' && age < 14) {
            return {
                approved: false,
                reason: 'Content restricted under South Korea Youth Protection Act',
                requiredActions: ['Parental verification required', 'Age-appropriate alternatives suggested'],
                complianceFlags: ['KR_YOUTH_PROTECTION_ACT']
            };
        }
        
        // EU GDPR - special protections for under 16
        if (country.startsWith('EU') && age < 16) {
            return {
                approved: true,
                content: this.sanitizeContentForMinors(content),
                restrictions: ['Limited data processing', 'No profiling', 'Enhanced privacy controls'],
                complianceFlags: ['EU_GDPR_MINOR_PROTECTION']
            };
        }
        
        return {
            approved: true,
            content: content,
            restrictions: ['Standard minor protections applied'],
            complianceFlags: ['GENERAL_MINOR_PROTECTION']
        };
    }

    /**
     * Apply country-specific content moderation rules
     */
    async applyCountrySpecificRules(content, country) {
        const rules = this.getCountryContentRules(country);
        const violations = [];
        
        // Check for hate speech (Germany NetzDG, EU DSA)
        if (rules.strictHateSpeech && this.containsHateSpeech(content.text)) {
            violations.push({
                type: 'hate_speech',
                regulation: country === 'DE' ? 'NetzDG' : 'EU_DSA',
                action: 'content_removal_required',
                timeframe: '24_hours'
            });
        }
        
        // Check for misinformation (Singapore POFMA)
        if (country === 'SG' && this.containsMisinformation(content.text)) {
            violations.push({
                type: 'misinformation',
                regulation: 'POFMA',
                action: 'fact_check_required',
                timeframe: 'immediate'
            });
        }
        
        // Check for political content restrictions
        if (this.strictContentCountries.includes(country) && this.containsPoliticalContent(content.text)) {
            violations.push({
                type: 'political_content',
                regulation: 'LOCAL_CONTENT_LAWS',
                action: 'geographic_restriction',
                timeframe: 'immediate'
            });
        }
        
        return {
            approved: violations.length === 0,
            violations: violations,
            moderationRequired: violations.some(v => v.action === 'manual_review'),
            complianceFlags: violations.map(v => v.regulation)
        };
    }

    /**
     * Get content moderation rules for specific countries
     */
    getCountryContentRules(country) {
        const ruleMap = {
            'DE': { strictHateSpeech: true, netzdgCompliance: true },
            'SG': { misinformationControl: true, pofmaCompliance: true },
            'AU': { cyberbullyingProtection: true, onlineSafetyAct: true },
            'CN': { politicalContentRestriction: true, cybersecurityLaw: true },
            'IN': { intermediaryGuidelines: true, itRules2021: true }
        };
        
        return ruleMap[country] || { standardModeration: true };
    }

    /**
     * Log moderation decisions for transparency reporting (EU DSA requirement)
     */
    logModerationDecision(userId, content, decision, country) {
        const logEntry = {
            userId: userId,
            timestamp: new Date().toISOString(),
            country: country,
            contentType: content.type,
            decision: decision.approved ? 'approved' : 'rejected',
            reasons: decision.violations || [],
            complianceFlags: decision.complianceFlags || [],
            appealable: this.isAppealable(country, decision)
        };
        
        // Store for transparency reporting (EU DSA Article 15)
        this.storeTransparencyLog(logEntry);
    }

    // Helper methods for content analysis
    containsHateSpeech(text) {
        // Simplified hate speech detection
        const hateSpeechKeywords = ['hate', 'discriminatory', 'offensive'];
        return hateSpeechKeywords.some(keyword => text.toLowerCase().includes(keyword));
    }

    containsMisinformation(text) {
        // Simplified misinformation detection
        const misinfoIndicators = ['fake news', 'conspiracy', 'false claim'];
        return misinfoIndicators.some(indicator => text.toLowerCase().includes(indicator));
    }

    containsPoliticalContent(text) {
        // Simplified political content detection
        const politicalKeywords = ['election', 'government', 'political party'];
        return politicalKeywords.some(keyword => text.toLowerCase().includes(keyword));
    }

    sanitizeContentForMinors(content) {
        // Remove or blur inappropriate content for minors
        return {
            ...content,
            text: content.text.replace(/\b(inappropriate|adult)\b/gi, '[filtered]'),
            ageAppropriate: true
        };
    }

    isAppealable(country, decision) {
        // EU DSA requires appeal mechanisms
        return country.startsWith('EU') || ['DE', 'FR', 'IT', 'ES'].includes(country);
    }

    storeTransparencyLog(logEntry) {
        // Store for regulatory transparency reporting
        console.log('Transparency log stored:', logEntry);
    }
}

// Example usage
const moderator = new GlobalContentModerator();

// Test content that should trigger compliance flags
const testContent = {
    type: 'user_post',
    text: 'Political discussion about government policies and election results',
    images: [],
    videos: []
};

const testUser = {
    userId: 'user789',
    age: 15,
    country: 'DE'  // Germany - strict content laws
};

// This should trigger German NetzDG compliance requirements
moderator.moderateContent(testContent, testUser)
    .then(result => console.log('Moderation result:', result));
