# Finance Shorts YouTube Automation Bot

## Features
- Fetches trending finance/money topics
- Generates AI scripts for YouTube Shorts
- Creates videos with text overlay
- Generates AI thumbnails (optional)
- Creates SEO-friendly titles, descriptions, hashtags
- Uploads videos automatically to YouTube
- Fully automated, runs twice daily via Railway scheduler

## Setup
1. Deploy this folder to Railway (blank project or GitHub repo)
2. Add environment variables:
   - YOUTUBE_API_KEY
   - STABLE_DIFFUSION_API (optional)
3. Add Scheduler:
   - Command: python finance_shorts_bot.py
   - Frequency: Every 12 hours

## Dependencies
See requirements.txt
