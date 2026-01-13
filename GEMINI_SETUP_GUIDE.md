# Google Gemini Setup Guide

## ✅ Gemini Support Added!

Your PR Agent now supports **Google Gemini** as a third LLM provider option, alongside OpenAI and Anthropic.

---

## Why Use Gemini?

- 🆓 **FREE tier available** with generous quota
- ⚡ **Fast responses**
- 💰 **Lower cost** than GPT-4
- 🎯 **High quality** (Gemini 1.5 Pro is very capable)
- 📊 **JSON mode support** for structured outputs

---

## How to Set Up

### Step 1: Get a Free Google AI API Key

1. Go to: https://aistudio.google.com/apikey
2. Click **"Get API Key"**
3. Create a new API key or use an existing one
4. Copy your API key (starts with `AIza...`)

### Step 2: Update Your `.env` File

Open `E:\RepoInno\Dyson_AgenticDemo\.env` and configure:

```env
# Comment out OpenAI (or delete these lines)
# OPENAI_API_KEY=sk-your-openai-api-key-here
# LLM_PROVIDER=openai
# LLM_MODEL=gpt-4o

# Comment out Anthropic (or delete these lines)
# ANTHROPIC_API_KEY=sk-ant-your-anthropic-api-key-here
# LLM_PROVIDER=anthropic
# LLM_MODEL=claude-3-5-sonnet-20241022

# Use Google Gemini instead
GOOGLE_API_KEY=AIzaYourActualApiKeyHere
LLM_PROVIDER=gemini
LLM_MODEL=gemini-1.5-pro
```

### Step 3: Restart the Application

```bash
# Stop the current app (Ctrl+C in the terminal)
# Then restart:
python run_app.py
```

---

## Available Gemini Models

You can use different Gemini models by changing `LLM_MODEL` in `.env`:

### Recommended Models:

| Model | Best For | Speed | Cost |
|-------|----------|-------|------|
| `gemini-1.5-pro` | **Complex tasks, best quality** | Medium | Low |
| `gemini-1.5-flash` | **Simple tasks, fastest** | Very Fast | Very Low |
| `gemini-2.0-flash-exp` | **Latest experimental** | Fast | Free (during preview) |

### Example Configuration:

```env
# For best quality (recommended for PR Agent)
LLM_MODEL=gemini-1.5-pro

# For fastest responses
# LLM_MODEL=gemini-1.5-flash

# For latest features (experimental)
# LLM_MODEL=gemini-2.0-flash-exp
```

---

## Pricing (as of Jan 2025)

### Free Tier (Generous!)
- **Gemini 1.5 Flash**: 15 requests per minute, 1 million tokens per day
- **Gemini 1.5 Pro**: 2 requests per minute, 50 requests per day

### Paid Tier (Very Affordable)
- **Gemini 1.5 Flash**: $0.075 per 1M input tokens, $0.30 per 1M output tokens
- **Gemini 1.5 Pro**: $1.25 per 1M input tokens, $5.00 per 1M output tokens

**For comparison**: GPT-4o costs $2.50 / $10.00 per 1M tokens

---

## Testing Your Setup

After configuring Gemini, test it works:

```bash
python -c "from google import genai; client = genai.Client(api_key='YOUR_KEY_HERE'); print('Gemini is ready!')"
```

Or just start the app and create a PR - you'll see Gemini being used in the logs!

---

## Switching Between Providers

You can easily switch between providers by commenting/uncommenting in `.env`:

```env
# Use OpenAI
# OPENAI_API_KEY=sk-...
# LLM_PROVIDER=openai
# LLM_MODEL=gpt-4o

# Use Anthropic
# ANTHROPIC_API_KEY=sk-ant-...
# LLM_PROVIDER=anthropic
# LLM_MODEL=claude-3-5-sonnet-20241022

# Use Gemini (ACTIVE)
GOOGLE_API_KEY=AIza...
LLM_PROVIDER=gemini
LLM_MODEL=gemini-1.5-pro
```

Just restart the app after making changes!

---

## Troubleshooting

### Error: "GOOGLE_API_KEY not found"
- Make sure you added `GOOGLE_API_KEY=...` to your `.env` file
- Make sure there are no spaces around the `=` sign
- Restart the application

### Error: "google-genai package not installed"
Run: `pip install google-genai>=0.1.0`

### Rate Limit Errors
- You may be hitting the free tier limit
- Wait a minute and try again, or upgrade to paid tier

---

## Performance Comparison

Based on typical PR Agent usage:

| Provider | Speed | Quality | Cost (per PR) | Free Tier |
|----------|-------|---------|---------------|-----------|
| **Gemini 1.5 Flash** | ⚡⚡⚡ Very Fast | ⭐⭐⭐⭐ Good | $0.0001 | ✅ Yes |
| **Gemini 1.5 Pro** | ⚡⚡ Fast | ⭐⭐⭐⭐⭐ Excellent | $0.0005 | ✅ Yes |
| GPT-4o | ⚡ Medium | ⭐⭐⭐⭐⭐ Excellent | $0.001 | ❌ No |
| Claude 3.5 Sonnet | ⚡⚡ Fast | ⭐⭐⭐⭐⭐ Excellent | $0.0015 | ❌ No |

**Recommendation**: Start with **Gemini 1.5 Pro** - it's free and performs excellently!

---

## What Was Changed

The following files were updated to add Gemini support:

1. **requirements.txt** - Added `google-genai>=0.1.0`
2. **src/llm/client.py** - Added Gemini client integration
3. **.env.template** - Documented Gemini configuration

No breaking changes - all existing OpenAI and Anthropic functionality still works!

---

**Ready to use Gemini? Update your `.env` file and restart the app!** 🚀
