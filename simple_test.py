"""
Simple Test Feature for GitHub Actions Compliance Analysis
This is a minimal test to verify the GitHub Actions workflow executes successfully.
"""

def process_user_data(user_location, personal_info):
    """
    Process user data including location information.
    
    COMPLIANCE NOTE: This function processes user location data which may require:
    - User consent under GDPR (European Union)
    - Disclosure requirements under CCPA (California)
    - Age verification for minors in various jurisdictions
    """
    # Store user location (may require data retention policies)
    stored_data = {
        'location': user_location,
        'personal_info': personal_info,
        'timestamp': '2025-01-01T00:00:00Z'
    }
    
    # Return processed data
    return stored_data

def collect_child_data(child_age, parental_consent):
    """
    Collect data from children with appropriate safeguards.
    
    COMPLIANCE NOTE: Child data collection requires:
    - Parental consent under COPPA (US, children under 13)
    - Enhanced protections under GDPR (EU, children under 16)
    - Youth Protection Act compliance (South Korea, under 14)
    """
    if child_age < 13 and not parental_consent:
        return {"error": "Parental consent required for children under 13"}
    
    return {"status": "approved", "data_collected": True}

# Test the functions
if __name__ == "__main__":
    # Test location processing
    result = process_user_data("California, US", {"name": "Test User"})
    print(f"Location processing result: {result}")
    
    # Test child data collection
    child_result = collect_child_data(12, False)
    print(f"Child data collection result: {child_result}")
