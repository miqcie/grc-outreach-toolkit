#!/usr/bin/env python3
"""
Clean GRC Professionals CSV export to focus on outreach tracking columns.
Consolidates multiple email validation columns into single email field.
"""

import csv
import sys
from pathlib import Path


def get_first_valid_email(row, email_columns):
    """Extract first valid email from multiple email/validation column pairs."""
    for email_col, validation_col in email_columns:
        email = row.get(email_col, '').strip()
        validation = row.get(validation_col, '').strip()

        # Check if we have an email and it's marked as valid or is the final Work Email column
        if email and email != '':
            # Skip if explicitly marked as invalid or "No email found"
            if validation and ('Invalid' in validation or 'No email' in validation or 'No Email' in validation):
                continue
            return email

    return ''


def clean_csv(input_file, output_file):
    """Clean the GRC CSV to focus on essential outreach tracking columns."""

    # Define email column pairs (email column, validation column)
    # Ordered by preference - earlier columns are checked first
    email_columns = [
        ('Work Email', None),  # Final consolidated email (no validation column)
        ('Find work email', 'Validate LeadMagic'),
        ('Find Work Email', 'Validate Findymail'),
        ('Find Work Email (2)', 'Validate Prospeo'),
        ('Find work email (2)', 'Validate DropContact'),
        ('Find work email (3)', 'Validate Hunter'),
        ('Find Work Email (3)', 'Validate Datagma'),
        ('Find email', 'Validate Wiza'),
    ]

    # Required columns for output
    output_columns = [
        'First Name',
        'Last Name',
        'Company Name',
        'Job Title',
        'Email',
        'LinkedIn Profile',
        'Location',
        'Outreach Status',
        'Target Customer',
        'Interview Date',
        'Interview Status',
        'Contact Survey Link',
        'Survey Response'
    ]

    records_processed = 0
    records_with_email = 0

    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(output_file, 'w', encoding='utf-8', newline='') as outfile:

        reader = csv.DictReader(infile)
        writer = csv.DictWriter(outfile, fieldnames=output_columns)
        writer.writeheader()

        for row in reader:
            records_processed += 1

            # Extract and consolidate email
            email = get_first_valid_email(row, email_columns)
            if email:
                records_with_email += 1

            # Build output row
            output_row = {
                'First Name': row.get('First Name', '').strip(),
                'Last Name': row.get('Last Name', '').strip(),
                'Company Name': row.get('Company Name', '').strip(),
                'Job Title': row.get('Job Title', '').strip(),
                'Email': email,
                'LinkedIn Profile': row.get('LinkedIn Profile', '').strip(),
                'Location': row.get('Location', '').strip(),
                'Outreach Status': '',  # Empty - to be filled during outreach
                'Target Customer': '',  # Empty - to be filled during qualification
                'Interview Date': '',  # Empty - to be filled when scheduled
                'Interview Status': '',  # Empty - to be filled after interview
                'Contact Survey Link': '',  # Empty - to be generated per contact
                'Survey Response': ''  # Empty - to be filled when received
            }

            writer.writerow(output_row)

    return records_processed, records_with_email


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python clean_grc_csv.py <input_file> <output_file>")
        sys.exit(1)

    input_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2])

    if not input_file.exists():
        print(f"❌ Error: Input file not found: {input_file}")
        sys.exit(1)

    print(f"🧹 Cleaning CSV: {input_file.name}")
    print(f"📊 Output file: {output_file.name}\n")

    total, with_email = clean_csv(input_file, output_file)

    print(f"✅ Processing complete!")
    print(f"   • Total records: {total}")
    print(f"   • Records with email: {with_email} ({with_email/total*100:.1f}%)")
    print(f"   • Records without email: {total - with_email} ({(total-with_email)/total*100:.1f}%)")
    print(f"\n📁 Cleaned file saved to: {output_file}")
