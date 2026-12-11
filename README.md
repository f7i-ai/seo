# SEO Content Generator & Prismic Uploader

A comprehensive system for automated SEO content generation and publishing to Prismic CMS. This system generates high-quality, SEO-optimized blog posts using AI and automatically publishes them to your Prismic repository.

## 🚀 Features

### Content Generation
- **AI-Powered Research**: Uses Gemini 3.1 Pro (or configurable model) on Vertex AI for deep keyword research and competitive analysis; content generation uses a separate faster model (Gemini 3 Flash)
- **High-Quality Content**: Generates 2500-4000 word blog posts with proper structure and SEO optimization
- **Image Generation**: Creates hero images using OpenAI's GPT-4 Image Generation
- **Link Validation**: Automatically validates internal and external links
- **SERP Analysis**: Analyzes search engine results to identify content gaps and opportunities

### Prismic Integration
- **Automated Upload**: Seamlessly uploads content to Prismic CMS with proper formatting
- **Asset Management**: Handles image uploads to Prismic Asset API
- **Structured Content**: Creates properly formatted slices and rich text content
- **Duplicate Prevention**: Checks for existing content to avoid duplicates

### Background Processing
- **Scheduled Execution**: Automated background agent for continuous content generation
- **Queue Management**: Processes multiple keywords with configurable concurrency
- **Monitoring & Logging**: Comprehensive logging and status monitoring
- **Email Notifications**: Optional email alerts for processing status

## 📋 Prerequisites

### Required API Keys
- **Google Cloud access for Gemini (Vertex AI)**: For content generation and research. No Gemini API key; see "Set up Gemini" below
- **OpenAI API Key**: For image generation (optional; hero images can use Gemini)
- **Prismic Write Token**: For uploading content to Prismic CMS

### System Requirements
- **Python 3.10+**: For content generation
- **Node.js 16+**: For Prismic upload functionality
- **npm**: For Node.js dependencies

### AEO Benchmark Tool (`aeo_benchmark.py`)

The AEO (Answer Engine Optimization) benchmark measures Factory AI visibility across AI answer engines (ChatGPT, Gemini, Claude, Perplexity). It uses the same Python environment and `requirements.txt` as the content generator.

**Required access** (set at least one engine; Gemini is required for scoring):
- **Vertex AI** (see "Set up Gemini" below): Required — used for Gemini queries and for scoring all responses
- **`OPENAI_API_KEY`**: For ChatGPT engine
- **`ANTHROPIC_API_KEY`**: For Claude engine
- **`PERPLEXITY_API_KEY`**: For Perplexity engine

**Optional**:
- **`CLARITY_API_TOKEN`**: For AI referral traffic data (Microsoft Clarity). Omit to skip traffic fetch.
- **`SERPER_API_KEY`**: Not needed for the main benchmark — each engine uses its native web search by default.

**Usage**:
```bash
python aeo_benchmark.py                          # Full run, all engines
python aeo_benchmark.py --engines chatgpt,claude # Select engines
python aeo_benchmark.py --limit 10               # First N prompts (testing)
python aeo_benchmark.py --stage purchase_intent  # Single stage only
python aeo_benchmark.py --resume                 # Skip already-completed prompts
python aeo_benchmark.py --no-search              # Disable web search
```

Results are written to `aeo_results/YYYY-MM-DD/` (scorecard, summary, trends).

## 🛠️ Installation

### 1. Clone and Setup Python Environment

```bash
cd seo/
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Install Node.js Dependencies

```bash
npm install
```

### 3. Environment Configuration

Create a `.env` file in the `seo/` directory:

```bash
# Gemini on Vertex AI (see "Set up Gemini" below)
GOOGLE_CLOUD_PROJECT=your-google-cloud-project-id
# GOOGLE_CLOUD_LOCATION=global
# VERTEX_API_KEY=the_team_key   # only if you are not signing in with gcloud

# Required API Keys
OPENAI_API_KEY=your_openai_api_key_here
PRISMIC_API_KEY=your_prismic_write_token_here

# Optional: Gemini model split (see "Model choice" below)
# GEMINI_RESEARCH_MODEL=gemini-3.1-pro-preview
# GEMINI_CONTENT_MODEL=gemini-3-flash-preview
# Optional: Use the Deep Research agent for research (slow; set to 1 to enable)
# USE_DEEP_RESEARCH=1

# Optional: Enable debug mode
DEBUG=true
```

### Set up Gemini (Vertex AI)

All Gemini calls go through Vertex AI, so they are billed to Google Cloud. AI Studio keys are not used.

**New to the team?** Ask the project owner to give your work account access and to send you the project id. There is no key to share. Usage is billed to the company, so use it for work only.

Already set up before this change? Pull the latest code, run `pip install -r requirements.txt` again, and follow the steps below.

1. Get the project id from the project owner. Vertex AI must already be turned on in that project.
2. Put the project id in `.env`:
   ```bash
   GOOGLE_CLOUD_PROJECT=your-google-cloud-project-id
   ```
3. Sign in, using **one** of these:
   - **Your own Google account** (preferred). Install the [gcloud CLI](https://cloud.google.com/sdk/docs/install), then run:
     ```bash
     gcloud auth application-default login
     ```
     `gcloud auth login` on its own is not enough. Your account needs the **Vertex AI User** role (`roles/aiplatform.user`) on the project; ask whoever manages the project to add it.
   - **The team key**. Add `VERTEX_API_KEY=...` to `.env`. The key decides which project is billed and always uses the global location. If it is set, it wins over your gcloud sign-in.
4. Check it works:
   ```bash
   python -c "from dotenv import load_dotenv; load_dotenv(); from gemini_client import get_client; client = get_client(); print(client.models.generate_content(model='gemini-3-flash-preview', contents='Say OK').text)"
   ```

`GOOGLE_CLOUD_LOCATION` is optional and defaults to `global`. Leave it alone unless you know a model is offered in your region.

The client is made in one place, `gemini_client.py`. Use `get_client()` in new scripts.

### Model choice

| Role | Default model | Used for |
|------|----------------|----------|
| **Research** | `gemini-3.1-pro-preview` | Keyword + SERP analysis (1 call per keyword) |
| **Content** | `gemini-3-flash-preview` | Article generation, expansion, internal links (2–4 calls per keyword) |
| **Images** | `gemini-3-pro-image` | Hero and page images |

Override the text models with `GEMINI_RESEARCH_MODEL`, `GEMINI_RESEARCH_MODEL_FAST` and `GEMINI_CONTENT_MODEL`. If your `.env` still names `gemini-3-pro-preview`, `gemini-2.5-flash` or `gemini-2.0-flash`, remove it: those did not work on Vertex AI when checked in December 2026.

**Deep Research** is a preview *agent* (Interactions API). Set `USE_DEEP_RESEARCH=1` to use it for research. It is slow, and has not been run end to end on Vertex AI. Try it with your gcloud sign-in rather than the team key.

### 4. Prepare Keyword Data

Create a CSV file named `kw.csv` with your keywords. The system supports various CSV formats from SEO tools like Ahrefs. Required columns:
- `Keyword` (or similar): The target keyword
- Optional SERP data columns: `Title`, `URL`, `Position`, `Traffic`, etc.

Example CSV structure:
```csv
Keyword,Position,Traffic,Difficulty,Volume
maintenance management software,5,120,45,1200
predictive maintenance,3,80,55,2100
cmms software,8,200,65,3500
```

## 🎯 Usage

### Interactive Mode (Recommended for First Time)

```bash
python seo_content_generator.py
```

This will prompt you for:
- CSV file path
- Sitemap URL (default: https://f7i.ai/sitemap.xml)
- Prismic upload preference (y/n/test)

### Non-Interactive Mode

```bash
python run_seo_bot.py
```

Automatically processes keywords from `kw.csv` with default settings.

### Background Agent Mode

For continuous automated processing:

```bash
# Run once
python background_agent.py --run-once

# Start background service
python background_agent.py

# Check status
python background_agent.py --status
```

### Manual Prismic Upload

Upload individual files to Prismic:

```bash
# Test mode (validates without uploading)
node prismic_uploader.js generated_content/my-keyword.json --skip-upload

# Actual upload
node prismic_uploader.js generated_content/my-keyword.json

# Batch upload all files
node prismic_uploader.js --batch

# Debug mode
node prismic_uploader.js generated_content/my-keyword.json --debug
```

## ⚙️ Configuration

### Background Agent Configuration

Edit `agent_config.yaml` to customize the background agent:

```yaml
# Processing settings
max_keywords_per_run: 3
concurrent_workers: 1
retry_attempts: 3
retry_delay: 60

# Scheduling
run_interval_hours: 24
run_at_hour: 2

# Rate limiting
rate_limit_delay: 15

# Email notifications
email_notifications: false
smtp_server: "smtp.gmail.com"
smtp_port: 587
notification_recipients:
  - "admin@yourdomain.com"
```

### Content Requirements

The system is configured to generate content that meets these SEO standards:
- **Word Count**: 2500-4000 words minimum
- **Meta Title**: Under 60 characters
- **Meta Description**: 150-160 characters
- **Internal Links**: 3-5 per article
- **External Links**: 2-3 to authoritative sources

## 📊 Generated Content Structure

### Files Created
For each keyword, the system creates:
- `{keyword}.json`: Metadata and Prismic-formatted content
- `{keyword}.md`: Human-readable markdown content
- `{keyword}.png`: Generated hero image

### Content Format
Generated blog posts include:
- SEO-optimized meta title and description
- Comprehensive article body with proper H2/H3 structure
- Naturally embedded internal and external links
- Industry-relevant hero image
- Keyword-focused content optimized for search intent

## 🔧 Prismic Setup

### Required Prismic Configuration

Your Prismic repository needs these slices:
- **TitleAndBody**: Main content slice with title, category, featured image, and markdown body
- **ProfileTim**: Author profile slice

### Slice Structure
The `TitleAndBody` slice should have these fields:
- `title`: Rich Text (H1)
- `category`: Text (for keyword)
- `featuredimage`: Image
- `markdownmainbody`: Rich Text (StructuredText with preformatted support)

## 📈 Monitoring & Logging

### Log Files
- `logs/agent_YYYYMMDD.log`: Daily log files with detailed processing information
- Console output: Real-time processing status

### Status Monitoring
```bash
# Check background agent status
python background_agent.py --status

# View recent logs
tail -f logs/agent_$(date +%Y%m%d).log
```

## 🚨 Troubleshooting

### Common Issues

#### "Rich text field must be an array" Error
**Solution**: This error has been fixed in the latest version. The system now properly formats markdown content as StructuredText arrays.

#### Rate Limiting Issues
**Solution**: Increase `rate_limit_delay` in `agent_config.yaml` or reduce `concurrent_workers`.

#### Missing Dependencies
```bash
# Python dependencies
pip install -r requirements.txt

# Node.js dependencies
npm install
```

#### API Key Issues
Verify your API keys in the `.env` file:
```bash
# Test Gemini: see step 4 of "Set up Gemini (Vertex AI)" above

# Test OpenAI API
python -c "import openai; import os; client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY')); print('OpenAI API: OK')"
```

#### Prismic Upload Failures
1. Verify `PRISMIC_API_KEY` is a write token (not read-only)
2. Check repository name in `prismic_uploader.js`
3. Ensure required slices exist in your Prismic repository
4. Use `--debug` flag for detailed error information

### Debug Mode
Enable detailed logging:
```bash
# Environment variable
export DEBUG=true

# Or add to .env file
echo "DEBUG=true" >> .env

# Run with debug output
node prismic_uploader.js generated_content/test.json --debug
```

## 📚 Architecture Overview

### System Components
1. **SEOContentGenerator**: Main Python class handling research and content generation
2. **PrismicUploader**: Node.js script for CMS integration
3. **BackgroundAgent**: Automated processing service
4. **Content Models**: Pydantic models for type safety and validation

### Processing Flow
1. Load keywords from CSV file
2. Check for existing content (avoid duplicates)
3. Research keyword using the configured research model (default: Gemini 3.1 Pro) with SERP analysis
4. Generate comprehensive blog post content
5. Create hero image using OpenAI
6. Validate and clean all links
7. Format content for Prismic CMS
8. Upload to Prismic with proper slice structure

### Data Models
The system uses strict Pydantic models for:
- Content requirements and validation
- Blog post structure
- Research data
- Prismic formatting
- Processing results

## 🤝 Contributing

### Development Setup
```bash
# Install with development dependencies
pip install -r requirements.txt
mypy --install-types

# Run type checking
mypy seo_content_generator.py

# Run the tests (no network or keys needed)
python -m pytest tests

# Test single keyword
python seo_content_generator.py
```

### Code Quality
- **Type Hints**: All functions use proper type annotations
- **Error Handling**: Comprehensive exception handling with retries
- **Logging**: Detailed logging for debugging and monitoring
- **Validation**: Pydantic models ensure data integrity

## 📄 License

This project is part of the f7i.ai marketing system and is proprietary to Factory AI. https://f7i.ai

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review log files for detailed error information
3. Use debug mode for additional diagnostic information
4. Contact the development team with specific error messages and log excerpts

---

**Note**: This system is optimized for industrial maintenance and CMMS-related content generation. The AI models are specifically prompted for B2B industrial audiences and technical content.
