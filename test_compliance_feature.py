"""
Test Feature: User Location and Data Processing
This feature processes user location data and personal information
which may require geo-specific compliance considerations.
"""

import json
from datetime import datetime
from typing import Dict, List, Optional

class UserLocationProcessor:
    """
    Processes user location data and personal information.
    This feature may require compliance with various geo-specific regulations
    such as GDPR (EU), CCPA (California), PIPEDA (Canada), etc.
    """
    
    def __init__(self):
        self.supported_countries = ['US', 'EU', 'CA', 'UK', 'AU', 'JP', 'KR', 'SG']
        
    def collect_user_location(self, user_id: str, ip_address: str) -> Dict:
        """
        Collects precise GPS coordinates and IP-based location data.
        
        COMPLIANCE NOTE: This function collects location data which may require:
        - User consent under GDPR (EU)
        - Disclosure under CCPA (California) 
        - Age verification for minors in various jurisdictions
        """
        location_data = {
            'user_id': user_id,
            'ip_address': ip_address,
            'timestamp': datetime.now().isoformat(),
            'gps_coordinates': self._get_gps_coordinates(ip_address),
            'country_code': self._detect_country(ip_address),
            'region': self._detect_region(ip_address)
        }
        
        # Store location data (may require data retention policies)
        self._store_location_data(location_data)
        
        return location_data
    
    def process_personal_data(self, user_data: Dict) -> Dict:
        """
        Processes personal information including age, location, and preferences.
        
        COMPLIANCE NOTE: Processing personal data may require:
        - Parental consent for users under 13 (COPPA - US)
        - Age verification for users under 16 (GDPR - EU) 
        - Special handling for users under 14 (South Korea Youth Protection Act)
        - Data localization requirements in certain countries
        """
        processed_data = {
            'user_id': user_data.get('user_id'),
            'age': user_data.get('age'),
            'location': user_data.get('location'),
            'preferences': user_data.get('preferences', {}),
            'marketing_consent': user_data.get('marketing_consent', False)
        }
        
        # Apply age-based restrictions
        if processed_data['age'] and processed_data['age'] < 18:
            processed_data = self._apply_minor_protections(processed_data)
            
        # Apply location-based restrictions
        country = processed_data.get('location', {}).get('country')
        if country in ['CN', 'RU', 'IN']:  # Countries with data localization laws
            processed_data = self._apply_data_localization(processed_data, country)
            
        return processed_data
    
    def share_data_with_partners(self, user_data: Dict, partner_countries: List[str]) -> bool:
        """
        Shares user data with international partners.
        
        COMPLIANCE NOTE: Cross-border data transfers may require:
        - Adequacy decisions or Standard Contractual Clauses (GDPR)
        - Data Processing Agreements (various jurisdictions)
        - User consent for international transfers
        - Compliance with data localization laws
        """
        user_country = user_data.get('location', {}).get('country')
        
        # Check if cross-border transfer is allowed
        for partner_country in partner_countries:
            if not self._is_transfer_allowed(user_country, partner_country):
                return False
                
        # Log the transfer for audit purposes
        self._log_data_transfer(user_data['user_id'], partner_countries)
        
        return True
    
    def _get_gps_coordinates(self, ip_address: str) -> Dict:
        """Extract GPS coordinates from IP address."""
        # Simulated GPS extraction
        return {'lat': 37.7749, 'lng': -122.4194}
    
    def _detect_country(self, ip_address: str) -> str:
        """Detect country from IP address."""
        # Simulated country detection
        return 'US'
    
    def _detect_region(self, ip_address: str) -> str:
        """Detect region/state from IP address.""" 
        # Simulated region detection
        return 'California'
    
    def _store_location_data(self, location_data: Dict) -> None:
        """Store location data with appropriate retention policies."""
        # This would store data - may need compliance with data retention laws
        pass
    
    def _apply_minor_protections(self, user_data: Dict) -> Dict:
        """Apply special protections for minor users."""
        # Remove sensitive data for minors
        user_data['marketing_consent'] = False
        user_data['data_sharing_allowed'] = False
        return user_data
    
    def _apply_data_localization(self, user_data: Dict, country: str) -> Dict:
        """Apply data localization requirements."""
        user_data['data_localization_required'] = True
        user_data['allowed_storage_regions'] = [country]
        return user_data
    
    def _is_transfer_allowed(self, from_country: str, to_country: str) -> bool:
        """Check if data transfer between countries is allowed."""
        # Simplified transfer rules
        restricted_pairs = [
            ('EU', 'US'),  # Requires Privacy Shield or SCCs
            ('CN', 'US'),  # Data localization laws
            ('RU', 'US'),  # Data localization laws
        ]
        return (from_country, to_country) not in restricted_pairs
    
    def _log_data_transfer(self, user_id: str, partner_countries: List[str]) -> None:
        """Log data transfer for compliance auditing."""
        transfer_log = {
            'user_id': user_id,
            'partner_countries': partner_countries,
            'timestamp': datetime.now().isoformat(),
            'compliance_check': 'passed'
        }
        # This would be logged for audit purposes
        pass

# Example usage that demonstrates compliance-sensitive operations
def main():
    processor = UserLocationProcessor()
    
    # Collect user location (may require consent)
    location_data = processor.collect_user_location('user123', '192.168.1.1')
    
    # Process personal data (age verification required)
    user_data = {
        'user_id': 'user123',
        'age': 15,  # Minor - special protections required
        'location': {'country': 'EU', 'region': 'Germany'},
        'preferences': {'language': 'de', 'timezone': 'CET'},
        'marketing_consent': True
    }
    
    processed_data = processor.process_personal_data(user_data)
    
    # Attempt cross-border data sharing (may require additional consent)
    partner_countries = ['US', 'SG', 'AU']
    transfer_allowed = processor.share_data_with_partners(processed_data, partner_countries)
    
    print(f"Data processing completed. Cross-border transfer allowed: {transfer_allowed}")

if __name__ == "__main__":
    main()
# Additional compliance test
