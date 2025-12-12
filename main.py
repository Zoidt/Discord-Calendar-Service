import discord
from os import getenv
from dotenv import load_dotenv
import aiohttp
from datetime import datetime
import pytz

# Load environment variables from .env file
load_dotenv()

DISCORD_TOKEN = getenv('DISCORD_TOKEN')
BOTPRESS_WEBHOOK_URL = getenv('BOTPRESS_WEBHOOK_URL')  # Your Botpress webhook endpoint

# --- CONFIGURATION ---
# !! IMPORTANT: Change this to the name of the channel your bot should listen to !!
TARGET_CHANNEL_NAME = "calendar-agent"

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)


@client.event
async def on_ready():
    print(f'Logged in as {client.user}')
    print(f"Listening for messages in channel: '{TARGET_CHANNEL_NAME}'")
    if not BOTPRESS_WEBHOOK_URL:
        print("Warning: BOTPRESS_WEBHOOK_URL not configured. Messages will not be forwarded.")


@client.event
async def on_message(message):
    # Ignore messages sent by the bot itself
    if message.author == client.user:
        return

    # Check if the message is in the designated channel
    if message.channel.name == TARGET_CHANNEL_NAME:
        if not BOTPRESS_WEBHOOK_URL:
            print("Botpress webhook URL not configured. Skipping message processing.")
            return

        message_content = message.content
        print(f"Received message in '{TARGET_CHANNEL_NAME}': \"{message_content}\"")

        # Add thinking reaction to show the bot is processing
        await message.add_reaction('🤔')

        try:
            # Get current time in Eastern timezone for context
            eastern_tz = pytz.timezone('America/New_York')
            current_time_et = datetime.now(eastern_tz)

            # Prepare payload to send to Botpress
            payload = {
                "message": message_content,
                "user_id": str(message.author.id),
                "username": message.author.name,
                "channel_id": str(message.channel.id),
                "channel_name": message.channel.name,
                "message_id": str(message.id),
                "timestamp": message.created_at.isoformat(),
                "current_time_et": current_time_et.isoformat(),
                "guild_id": str(message.guild.id) if message.guild else None,
                "guild_name": message.guild.name if message.guild else None
            }

            print(f"Sending payload to Botpress: {payload}")

            # Forward message to Botpress
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    BOTPRESS_WEBHOOK_URL,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    # Remove thinking reaction
                    try:
                        await message.remove_reaction('🤔', client.user)
                    except discord.NotFound:
                        pass

                    if response.status >= 200 and response.status < 300:
                        print(f"Successfully forwarded to Botpress: {response.status}")
                        response_data = await response.json()
                        print(f"Botpress response: {response_data}")
                        
                        # Add success reaction
                        await message.add_reaction('✅')
                        
                        # Optional: Send Botpress response back to Discord if needed
                        if response_data.get('reply'):
                            await message.channel.send(response_data['reply'])
                    else:
                        error_text = await response.text()
                        print(f"Botpress webhook failed: {response.status} - {error_text}")
                        await message.add_reaction('⚠️')
                        await message.channel.send(
                            f"Error forwarding to Botpress: {response.status}"
                        )

        except aiohttp.ClientError as e:
            print(f"Network error connecting to Botpress: {e}")
            try:
                await message.remove_reaction('🤔', client.user)
            except discord.NotFound:
                pass
            await message.add_reaction('❌')
            await message.channel.send("Error: Could not connect to Botpress service.")

        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            import traceback
            traceback.print_exc()
            try:
                await message.remove_reaction('🤔', client.user)
            except discord.NotFound:
                pass
            await message.add_reaction('❌')
            await message.channel.send(f"An unexpected error occurred: {str(e)[:1000]}")


def main():
    if not DISCORD_TOKEN:
        print("DISCORD_TOKEN not found in .env file. Bot cannot start.")
        return
    if not BOTPRESS_WEBHOOK_URL:
        print("Warning: BOTPRESS_WEBHOOK_URL not found. Bot will start but won't forward messages.")
    
    client.run(DISCORD_TOKEN)


if __name__ == '__main__':
    main()