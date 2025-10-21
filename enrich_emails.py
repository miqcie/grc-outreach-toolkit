#!/usr/bin/env python3
"""
Email Enrichment Tool for GRC Professionals
Uses Hunter.io API to find and verify email addresses.

Setup:
1. Sign up for free Hunter.io account: https://hunter.io/users/sign_up
2. Get API key from: https://hunter.io/api_keys
3. Set environment variable: export HUNTER_API_KEY="your_key_here"
   Or create .env file with: HUNTER_API_KEY=your_key_here

Usage:
    uvx --from requests --from python-dotenv python enrich_emails.py --input GRC-Professionals-Cleaned.csv --output GRC-Enriched.csv

    # Or with API key directly:
    uvx --from requests python enrich_emails.py --input GRC-Professionals-Cleaned.csv --api-key YOUR_KEY
"""

import csv
import os
import sys
import time
import argparse
from pathlib import Path
from typing import Optional, Dict, List

try:
    import requests
except ImportError:
    print("❌ requests library not found. Installing...")
    os.system("pip install requests")
    import requests

# Try to import dotenv, but don't require it
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


class HunterEmailEnricher:
    """Email enrichment using Hunter.io API."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.hunter.io/v2"
        self.session = requests.Session()

    def find_email(self, first_name: str, last_name: str, domain: str) -> Optional[Dict]:
        """
        Find email using Hunter.io Email Finder API.

        Args:
            first_name: Contact's first name
            last_name: Contact's last name
            domain: Company domain (e.g., 'google.com')

        Returns:
            Dict with email, score, sources if found, None otherwise
        """
        if not domain or domain == '':
            return None

        endpoint = f"{self.base_url}/email-finder"
        params = {
            'domain': domain,
            'first_name': first_name,
            'last_name': last_name,
            'api_key': self.api_key
        }

        try:
            response = self.session.get(endpoint, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get('data') and data['data'].get('email'):
                return {
                    'email': data['data']['email'],
                    'score': data['data'].get('score', 0),
                    'sources': len(data['data'].get('sources', [])),
                    'status': 'found'
                }
            return {'status': 'not_found'}

        except requests.exceptions.RequestException as e:
            print(f"⚠️  API error for {first_name} {last_name}: {e}")
            return {'status': 'error', 'error': str(e)}

    def verify_email(self, email: str) -> Optional[Dict]:
        """
        Verify email deliverability using Hunter.io Email Verifier.

        Args:
            email: Email address to verify

        Returns:
            Dict with verification status, score, and result
        """
        if not email or email == '' or email.startswith('❌'):
            return None

        endpoint = f"{self.base_url}/email-verifier"
        params = {
            'email': email,
            'api_key': self.api_key
        }

        try:
            response = self.session.get(endpoint, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get('data'):
                return {
                    'result': data['data'].get('result'),  # deliverable, undeliverable, risky, unknown
                    'score': data['data'].get('score', 0),
                    'regexp': data['data'].get('regexp', False),
                    'smtp_check': data['data'].get('smtp_check', False),
                    'status': 'verified'
                }
            return {'status': 'verification_failed'}

        except requests.exceptions.RequestException as e:
            print(f"⚠️  Verification error for {email}: {e}")
            return {'status': 'error', 'error': str(e)}

    def check_account_info(self) -> Dict:
        """Check Hunter.io account usage and limits."""
        endpoint = f"{self.base_url}/account"
        params = {'api_key': self.api_key}

        try:
            response = self.session.get(endpoint, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get('data'):
                return {
                    'requests_used': data['data']['requests'].get('used', 0),
                    'requests_available': data['data']['requests'].get('available', 0),
                    'plan': data['data'].get('plan_name', 'Unknown')
                }
        except:
            pass

        return {'requests_used': 0, 'requests_available': 0, 'plan': 'Unknown'}


def extract_domain_from_linkedin(linkedin_url: str, company_name: str) -> str:
    """
    Try to infer company domain from company name.
    This is a simple heuristic - Hunter will validate it.
    """
    if not company_name:
        return ''

    # Simple domain inference (you might want to enhance this)
    # Remove common suffixes
    name = company_name.lower()
    for suffix in [' inc.', ' inc', ' llc', ' ltd', ' corporation', ' corp', ', inc.', ' technologies']:
        name = name.replace(suffix, '')

    # Remove special characters and spaces
    name = ''.join(c for c in name if c.isalnum() or c == ' ')
    name = name.strip().replace(' ', '')

    if name:
        return f"{name}.com"

    return ''


def enrich_csv(input_file: Path, output_file: Path, api_key: str,
               verify_existing: bool = True, rate_limit_delay: float = 1.0):
    """
    Enrich CSV with email addresses and verification.

    Args:
        input_file: Path to input CSV
        output_file: Path to output CSV
        api_key: Hunter.io API key
        verify_existing: Whether to verify existing emails
        rate_limit_delay: Delay between API calls (seconds)
    """
    enricher = HunterEmailEnricher(api_key)

    # Check account status
    print("🔍 Checking Hunter.io account status...")
    account_info = enricher.check_account_info()
    print(f"   Plan: {account_info['plan']}")
    print(f"   Requests used: {account_info['requests_used']}")
    print(f"   Requests available: {account_info['requests_available']}\n")

    stats = {
        'total': 0,
        'had_email': 0,
        'needed_enrichment': 0,
        'emails_found': 0,
        'emails_verified': 0,
        'deliverable': 0,
        'risky': 0,
        'undeliverable': 0
    }

    enriched_rows = []

    with open(input_file, 'r', encoding='utf-8') as infile:
        reader = csv.DictReader(infile)
        rows = list(reader)
        stats['total'] = len(rows)

        for i, row in enumerate(rows, 1):
            print(f"Processing {i}/{stats['total']}: {row['First Name']} {row['Last Name']}")

            email = row.get('Email', '').strip()
            needs_enrichment = not email or email == '' or email.startswith('❌')

            # Enrich if needed
            if needs_enrichment:
                stats['needed_enrichment'] += 1

                # Try to get domain from company name
                domain = extract_domain_from_linkedin(
                    row.get('LinkedIn Profile', ''),
                    row.get('Company Name', '')
                )

                if domain:
                    print(f"   🔎 Searching for email at {domain}...")
                    result = enricher.find_email(
                        row['First Name'],
                        row['Last Name'].split()[0],  # Take first part of last name
                        domain
                    )
                    time.sleep(rate_limit_delay)  # Rate limiting

                    if result and result.get('status') == 'found':
                        email = result['email']
                        row['Email'] = email
                        row['Email Source'] = f"Hunter (score: {result['score']})"
                        stats['emails_found'] += 1
                        print(f"   ✅ Found: {email} (score: {result['score']})")
                    else:
                        print(f"   ❌ Not found")
                        row['Email Source'] = 'Not found'
                else:
                    print(f"   ⚠️  No domain available")
                    row['Email Source'] = 'No domain'
            else:
                stats['had_email'] += 1
                row['Email Source'] = 'Original data'

            # Verify existing or newly found emails
            if verify_existing and email and not email.startswith('❌'):
                print(f"   🔐 Verifying {email}...")
                verification = enricher.verify_email(email)
                time.sleep(rate_limit_delay)  # Rate limiting

                if verification and verification.get('status') == 'verified':
                    result = verification['result']
                    row['Email Verification'] = result
                    row['Email Score'] = verification['score']
                    stats['emails_verified'] += 1

                    if result == 'deliverable':
                        stats['deliverable'] += 1
                        print(f"   ✅ Deliverable (score: {verification['score']})")
                    elif result == 'risky':
                        stats['risky'] += 1
                        print(f"   ⚠️  Risky (score: {verification['score']})")
                    elif result == 'undeliverable':
                        stats['undeliverable'] += 1
                        print(f"   ❌ Undeliverable")
                else:
                    row['Email Verification'] = 'Unknown'
                    row['Email Score'] = 0

            enriched_rows.append(row)
            print()

    # Write enriched data
    if enriched_rows:
        fieldnames = list(enriched_rows[0].keys())

        with open(output_file, 'w', encoding='utf-8', newline='') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(enriched_rows)

    return stats


def main():
    parser = argparse.ArgumentParser(
        description='Enrich GRC Professionals CSV with email addresses using Hunter.io'
    )
    parser.add_argument('--input', required=True, help='Input CSV file path')
    parser.add_argument('--output', help='Output CSV file path (default: input_enriched.csv)')
    parser.add_argument('--api-key', help='Hunter.io API key (or set HUNTER_API_KEY env var)')
    parser.add_argument('--verify', action='store_true', default=True,
                       help='Verify existing emails (default: True)')
    parser.add_argument('--delay', type=float, default=1.0,
                       help='Delay between API calls in seconds (default: 1.0)')

    args = parser.parse_args()

    # Get API key
    api_key = args.api_key or os.getenv('HUNTER_API_KEY')
    if not api_key:
        print("❌ Error: No Hunter.io API key provided!")
        print("\nPlease either:")
        print("  1. Set HUNTER_API_KEY environment variable")
        print("  2. Create .env file with HUNTER_API_KEY=your_key")
        print("  3. Pass --api-key argument")
        print("\nGet your free API key at: https://hunter.io/api_keys")
        sys.exit(1)

    input_file = Path(args.input)
    if not input_file.exists():
        print(f"❌ Error: Input file not found: {input_file}")
        sys.exit(1)

    output_file = Path(args.output) if args.output else input_file.parent / f"{input_file.stem}_enriched.csv"

    print("=" * 60)
    print("📧 GRC Email Enrichment Tool")
    print("=" * 60)
    print(f"Input:  {input_file}")
    print(f"Output: {output_file}")
    print(f"Verify existing emails: {args.verify}")
    print("=" * 60)
    print()

    try:
        stats = enrich_csv(input_file, output_file, api_key, args.verify, args.delay)

        print("=" * 60)
        print("✅ ENRICHMENT COMPLETE")
        print("=" * 60)
        print(f"Total contacts processed: {stats['total']}")
        print(f"Had existing emails: {stats['had_email']}")
        print(f"Needed enrichment: {stats['needed_enrichment']}")
        print(f"New emails found: {stats['emails_found']}")
        print(f"Emails verified: {stats['emails_verified']}")
        if stats['emails_verified'] > 0:
            print(f"  • Deliverable: {stats['deliverable']}")
            print(f"  • Risky: {stats['risky']}")
            print(f"  • Undeliverable: {stats['undeliverable']}")
        print(f"\n📁 Enriched file saved: {output_file}")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error during enrichment: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
