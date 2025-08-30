"""
Payment Processing Module with Geo-Specific Compliance Requirements
This module handles international payments and may require compliance
with various financial regulations across different jurisdictions.
"""

import json
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from decimal import Decimal

class InternationalPaymentProcessor:
    """
    Handles payment processing across multiple countries and currencies.
    
    COMPLIANCE AREAS:
    - PCI DSS (Payment Card Industry Data Security Standard)
    - Anti-Money Laundering (AML) regulations
    - Know Your Customer (KYC) requirements
    - Cross-border payment regulations
    - Tax reporting obligations
    - Consumer protection laws
    """
    
    def __init__(self):
        self.supported_currencies = ['USD', 'EUR', 'GBP', 'JPY', 'CAD', 'AUD', 'SGD', 'CNY']
        self.high_risk_countries = ['AF', 'BY', 'MM', 'KP', 'RU', 'IR']  # Sanctions list
        
    def process_international_payment(self, payment_data: Dict) -> Dict:
        """
        Process payments across international borders.
        
        COMPLIANCE NOTE: International payments may require:
        - AML screening and reporting (>$10,000 USD transactions)
        - OFAC sanctions list checking
        - Tax reporting in multiple jurisdictions
        - Consumer protection disclosures
        - Currency conversion regulations
        """
        user_country = payment_data.get('user_country')
        merchant_country = payment_data.get('merchant_country')
        amount = Decimal(str(payment_data.get('amount', 0)))
        currency = payment_data.get('currency', 'USD')
        
        # Check sanctions and compliance
        compliance_check = self._perform_compliance_screening(
            user_country, merchant_country, amount, currency
        )
        
        if not compliance_check['approved']:
            return {
                'status': 'rejected',
                'reason': compliance_check['reason'],
                'compliance_flags': compliance_check['flags']
            }
        
        # Process payment
        transaction_id = self._generate_transaction_id()
        
        # Store transaction for regulatory reporting
        self._store_transaction_for_reporting(payment_data, transaction_id)
        
        return {
            'status': 'approved',
            'transaction_id': transaction_id,
            'compliance_flags': compliance_check['flags'],
            'reporting_requirements': compliance_check['reporting_required']
        }
    
    def collect_kyc_information(self, user_data: Dict) -> Dict:
        """
        Collect Know Your Customer information for compliance.
        
        COMPLIANCE NOTE: KYC requirements vary by jurisdiction:
        - EU: Strong Customer Authentication (SCA) under PSD2
        - US: Bank Secrecy Act requirements
        - Singapore: MAS guidelines for digital payments
        - Japan: JFSA anti-money laundering regulations
        """
        required_fields = ['full_name', 'date_of_birth', 'address', 'government_id']
        user_country = user_data.get('country')
        
        # Enhanced KYC for high-risk jurisdictions
        if user_country in ['CN', 'RU', 'IR']:
            required_fields.extend(['source_of_funds', 'employment_details'])
        
        # Age verification for financial services
        if self._calculate_age(user_data.get('date_of_birth')) < 18:
            return {
                'status': 'rejected',
                'reason': 'Minors cannot use payment services without parental consent',
                'required_documents': ['parental_consent', 'guardian_verification']
            }
        
        return {
            'status': 'approved',
            'required_fields': required_fields,
            'verification_level': self._determine_verification_level(user_country)
        }
    
    def handle_cross_border_fees(self, from_country: str, to_country: str, amount: Decimal) -> Dict:
        """
        Calculate and disclose cross-border payment fees.
        
        COMPLIANCE NOTE: Fee disclosure requirements:
        - EU: Payment Services Directive 2 (PSD2) fee transparency
        - US: Remittance Rule (CFPB) for international transfers
        - UK: Payment Services Regulations fee disclosure
        - Australia: ePayments Code fee disclosure requirements
        """
        base_fee = amount * Decimal('0.025')  # 2.5% base fee
        
        # EU PSD2 requirements
        if from_country in ['EU', 'DE', 'FR', 'IT', 'ES'] or to_country in ['EU', 'DE', 'FR', 'IT', 'ES']:
            return {
                'total_fee': base_fee,
                'fee_breakdown': {
                    'processing_fee': base_fee * Decimal('0.8'),
                    'compliance_fee': base_fee * Decimal('0.2')
                },
                'disclosure_required': True,
                'regulatory_notice': 'PSD2 fee transparency requirements apply',
                'exchange_rate_disclosure': True
            }
        
        # US Remittance Rule requirements
        if from_country == 'US' or to_country == 'US':
            return {
                'total_fee': base_fee,
                'pre_payment_disclosure': True,
                'receipt_required': True,
                'cancellation_rights': '30 minutes after payment initiation',
                'error_resolution_rights': True
            }
        
        return {
            'total_fee': base_fee,
            'disclosure_required': True
        }
    
    def store_transaction_data(self, transaction_data: Dict) -> None:
        """
        Store transaction data with appropriate retention policies.
        
        COMPLIANCE NOTE: Data retention requirements:
        - US: 5 years for AML purposes (Bank Secrecy Act)
        - EU: 5 years under AML Directive
        - Singapore: 5 years under AMLA
        - PCI DSS: Secure deletion after business need expires
        """
        retention_period = self._get_retention_period(transaction_data['user_country'])
        
        # Encrypt sensitive payment data
        encrypted_data = self._encrypt_payment_data(transaction_data)
        
        # Store with automatic deletion schedule
        storage_record = {
            'transaction_id': transaction_data['transaction_id'],
            'encrypted_data': encrypted_data,
            'retention_until': datetime.now() + timedelta(days=retention_period),
            'jurisdiction': transaction_data['user_country'],
            'compliance_category': 'financial_transaction'
        }
        
        # This would store in secure payment database
        self._store_encrypted_transaction(storage_record)
    
    def _perform_compliance_screening(self, user_country: str, merchant_country: str, 
                                    amount: Decimal, currency: str) -> Dict:
        """Perform AML and sanctions screening."""
        flags = []
        
        # OFAC sanctions screening
        if user_country in self.high_risk_countries or merchant_country in self.high_risk_countries:
            flags.append('OFAC_SANCTIONS_CHECK_REQUIRED')
        
        # Large transaction reporting
        usd_equivalent = self._convert_to_usd(amount, currency)
        if usd_equivalent >= 10000:
            flags.append('CTR_REPORTING_REQUIRED')  # Currency Transaction Report
        
        # Cross-border reporting
        if user_country != merchant_country:
            flags.append('CROSS_BORDER_REPORTING')
        
        return {
            'approved': user_country not in self.high_risk_countries,
            'flags': flags,
            'reason': 'Sanctions screening' if not flags else None,
            'reporting_required': 'CTR_REPORTING_REQUIRED' in flags
        }
    
    def _calculate_age(self, date_of_birth: str) -> int:
        """Calculate age from date of birth."""
        if not date_of_birth:
            return 0
        birth_date = datetime.strptime(date_of_birth, '%Y-%m-%d')
        today = datetime.now()
        return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    
    def _determine_verification_level(self, country: str) -> str:
        """Determine required verification level based on country regulations."""
        high_verification_countries = ['US', 'EU', 'UK', 'SG', 'JP']
        return 'enhanced' if country in high_verification_countries else 'standard'
    
    def _get_retention_period(self, country: str) -> int:
        """Get data retention period in days based on country regulations."""
        retention_map = {
            'US': 1825,    # 5 years (Bank Secrecy Act)
            'EU': 1825,    # 5 years (AML Directive)
            'UK': 1825,    # 5 years (Money Laundering Regulations)
            'SG': 1825,    # 5 years (AMLA)
            'AU': 2555,    # 7 years (AML/CTF Act)
        }
        return retention_map.get(country, 1825)  # Default 5 years
    
    def _convert_to_usd(self, amount: Decimal, currency: str) -> Decimal:
        """Convert amount to USD for reporting thresholds."""
        # Simplified conversion rates
        rates = {
            'EUR': Decimal('1.10'),
            'GBP': Decimal('1.25'),
            'JPY': Decimal('0.007'),
            'CAD': Decimal('0.75'),
            'SGD': Decimal('0.74')
        }
        return amount * rates.get(currency, Decimal('1.0'))
    
    def _generate_transaction_id(self) -> str:
        """Generate unique transaction ID."""
        return hashlib.sha256(f"{datetime.now().isoformat()}{hash(datetime.now())}".encode()).hexdigest()[:16]
    
    def _encrypt_payment_data(self, data: Dict) -> str:
        """Encrypt sensitive payment data (PCI DSS requirement)."""
        # This would use proper encryption in production
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    
    def _store_encrypted_transaction(self, record: Dict) -> None:
        """Store encrypted transaction with compliance metadata."""
        # This would store in secure payment database
        pass

# Example usage demonstrating compliance-sensitive payment operations
def main():
    processor = InternationalPaymentProcessor()
    
    # Test international payment (triggers cross-border compliance)
    payment_data = {
        'user_country': 'DE',  # Germany (EU regulations)
        'merchant_country': 'US',  # Cross-border transaction
        'amount': 15000,  # Large amount (triggers reporting)
        'currency': 'EUR',
        'user_age': 25
    }
    
    result = processor.process_international_payment(payment_data)
    print(f"Payment result: {result}")
    
    # Test KYC for minor (should be rejected)
    minor_kyc = {
        'country': 'US',
        'date_of_birth': '2010-05-15',  # 14 years old
        'full_name': 'Test Minor'
    }
    
    kyc_result = processor.collect_kyc_information(minor_kyc)
    print(f"KYC result for minor: {kyc_result}")

if __name__ == "__main__":
    main()
