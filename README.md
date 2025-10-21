# GRC Outreach Toolkit 🎯

Open-source toolkit for customer discovery and GTM (Go-To-Market) engineering, built as part of the [Startup Virginia Idea Factory](https://startupvirginia.org/idea-factory/) program.

This toolkit helps entrepreneurs and founders conduct systematic customer discovery interviews with GRC (Governance, Risk & Compliance) professionals to validate product ideas, understand market needs, and build effective go-to-market strategies.

## 🎓 About This Project

Created during the Startup Virginia Idea Factory program to support **customer discovery** and **problem validation** in the GRC/cybersecurity market. The Idea Factory is a 10-week program that helps entrepreneurs validate their ideas through structured customer interviews and lean startup methodology.

This toolkit emerged from the need to:
- Systematically reach GRC professionals for discovery interviews
- Track interview progress and learnings
- Validate problem-solution fit before building
- Build a foundation for GTM strategy

## 🚀 Features

- **CSV Cleaner**: Transform messy LinkedIn exports into clean interview tracking lists
- **Email Enrichment**: Find verified contact information for interview outreach
- **Interview Tracking**: Manage discovery interview pipeline and responses
- **LinkedIn Templates**: Proven templates for requesting customer discovery interviews

## 📦 What's Included

### Scripts

1. **`clean_grc_csv.py`** - Clean and standardize prospect lists
   - Consolidates contact data from multiple sources
   - Adds interview tracking fields
   - Prepares data for systematic outreach

2. **`enrich_emails.py`** - Find and verify contact information
   - Hunter.io API integration for email discovery
   - Batch processing and verification
   - Respects rate limits and API quotas

3. **`linkedin_templates.md`** - Customer discovery outreach templates
   - Interview request templates
   - Follow-up sequences
   - Optimized for GRC/security professionals

## 🛠️ Installation

### Prerequisites

- Python 3.7+
- [UV](https://github.com/astral-sh/uv) (recommended) or pip
- Hunter.io API key (free tier: 50 searches/month)

### Quick Start

```bash
# Clone the repository
git clone https://github.com/miqcie/grc-outreach-toolkit.git
cd grc-outreach-toolkit

# No installation needed with UV!
# Scripts run directly using uvx
```

## 📚 Usage

### Step 1: Clean Your Contact List

Export contacts from LinkedIn Sales Navigator or prospecting tools, then clean:

```bash
python clean_grc_csv.py linkedin_export.csv contacts_clean.csv
```

**Output structure** includes:
- Contact information (name, company, title)
- Interview tracking fields (status, date, notes)
- Survey response tracking
- Target customer qualification

### Step 2: Enrich with Contact Information

Get your Hunter.io API key:
1. Sign up at [hunter.io](https://hunter.io/users/sign_up) (free tier available)
2. Get API key from [hunter.io/api_keys](https://hunter.io/api_keys)

Run enrichment:

```bash
export HUNTER_API_KEY="your_key_here"
uvx --from requests --from python-dotenv python enrich_emails.py \
  --input contacts_clean.csv \
  --output contacts_enriched.csv
```

### Step 3: Conduct Discovery Interviews

Use the LinkedIn templates in `linkedin_templates.md` to:
1. Request 20-30 minute discovery interviews
2. Focus on learning about their problems (not pitching solutions)
3. Track learnings in your CSV
4. Iterate based on what you learn

## 💡 Customer Discovery Workflow

```bash
# 1. Identify your target customer segment
# (e.g., "CISOs at mid-market SaaS companies")

# 2. Export 50-100 contacts from LinkedIn

# 3. Clean the export
python clean_grc_csv.py linkedin_export.csv interview_prospects.csv

# 4. Enrich with emails
uvx --from requests python enrich_emails.py \
  --input interview_prospects.csv \
  --output interview_prospects_enriched.csv

# 5. Start outreach (aim for 10-15 interviews per week)
# 6. Track interview status and key learnings
# 7. Adjust your hypothesis based on feedback
# 8. Repeat with new segments as needed
```

## 📊 Tracking Structure

The toolkit creates a systematic tracking system:

| Column | Purpose | When to Fill |
|--------|---------|--------------|
| First Name, Last Name | Contact identity | Auto-populated |
| Company Name, Job Title | Qualification | Auto-populated |
| Email | Primary contact method | Enrichment script |
| LinkedIn Profile | Alternative contact | Auto-populated |
| Outreach Status | Pipeline stage | Track: Not Contacted → Reached Out → Responded → Scheduled → Completed |
| Target Customer | Fit assessment | After research: Yes/No/Maybe |
| Interview Date | Scheduling | When confirmed |
| Interview Status | Outcome | After interview: Completed/No-show/Rescheduled |
| Contact Survey Link | Follow-up research | If using surveys |
| Survey Response | Survey completion | When received |

## 🎯 Use Cases

### Startup Virginia Idea Factory Program
- **Weeks 1-3**: Identify customer segments, build contact lists
- **Weeks 4-7**: Conduct 20-40 discovery interviews
- **Weeks 8-10**: Validate problem-solution fit, refine GTM strategy

### General Customer Discovery
- Problem validation interviews
- Solution validation and feedback
- Pricing and packaging research
- Early adopter recruitment
- Market sizing and segmentation

### GTM Engineering
- Build systematic outreach processes
- Test messaging and positioning
- Identify early adopters and design partners
- Validate sales channels and tactics

## 🎓 Customer Discovery Best Practices

**Interview goals**:
- Understand their current workflow and pain points
- Learn what they've tried before
- Discover what "good enough" looks like
- Identify budget and decision-making process

**What NOT to do**:
- Don't pitch your solution in discovery interviews
- Don't ask leading questions
- Don't talk more than you listen (80/20 rule)
- Don't skip the hard questions about money and priorities

**Great discovery questions**:
- "Walk me through your current process for [X]..."
- "What's the hardest part about [problem area]?"
- "What have you tried so far to solve this?"
- "If you could wave a magic wand, what would change?"
- "How much does this problem cost you (time/money)?"

## 🔒 Privacy & Ethics

This toolkit is for **legitimate customer discovery** and research.

✅ **Appropriate uses**:
- Customer discovery interviews for startups
- Market research and validation
- Early adopter recruitment
- Problem-solution fit testing

❌ **Not for**:
- Sales pitches disguised as "research"
- Spam or unsolicited bulk emails
- Data harvesting or resale
- Misleading interview requests

**Best practices**:
- Be transparent about your purpose
- Respect people's time (keep interviews to agreed length)
- Offer value (share insights, make intros, etc.)
- Follow up with learnings
- Track and honor opt-outs

## 🤝 Contributing

This is an open-source project to help entrepreneurs and founders build better products through customer discovery.

**Contribution ideas**:
- Additional enrichment providers
- Interview tracking integrations (Notion, Airtable, etc.)
- Analytics for discovery insights
- Templates for different industries
- Survey integration tools

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- [Startup Virginia Idea Factory](https://startupvirginia.org/idea-factory/) for program support
- The GRC/cybersecurity community for generous interview participation
- [Hunter.io](https://hunter.io) for email discovery API
- Built with [UV](https://github.com/astral-sh/uv)

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/miqcie/grc-outreach-toolkit/issues)
- **Questions**: Open a discussion or issue

## ⚠️ Disclaimer

This toolkit uses third-party APIs. You are responsible for:
- Complying with service terms of use
- Following applicable laws (GDPR, CAN-SPAM, etc.)
- Conducting ethical customer research
- Respecting participant privacy

---

**Built for entrepreneurs doing the hard work of customer discovery** 🚀

Part of the Startup Virginia Idea Factory cohort.
