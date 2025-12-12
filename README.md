# Discord-Calendar-Service

# Setup
## Prerequisites

1. **Create a Discord Bot**
   - Go to the [Discord Developer Portal](https://discord.com/developers/applications)
   - Click "New Application" and give it a name
   - Go to the "Bot" section and click "Add Bot"
   - Copy the bot token (you'll need this later)
   - Under "Privileged Gateway Intents", enable "Message Content Intent"

2. **Add Bot to Your Server**
   - In the Developer Portal, go to "OAuth2" > "URL Generator"
   - Select scopes: `bot`
   - Select permissions: `Read Messages/View Channels`, `Send Messages`, `Add Reactions`
   - Copy the generated URL and open it in your browser
   - Select your server and authorize the bot

3. **Get Required API Keys**
   - Get a [Gemini API key](https://makersuite.google.com/app/apikey) from Google AI Studio
   - Create a [Make.com](https://www.make.com/) account and get a webhook URL

## Environment Setup

Create a `.env` file in the project root with the following variables:
DISCORD_TOKEN
GEMINI_API_KEY
MAKE_WEBHOOK_URL



# Make Scenario
This is the scenario you want to setup on make: 