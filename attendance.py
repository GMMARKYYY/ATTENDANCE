import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime
import pytz

# Bot Setup
class AttendanceBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # Sync slash commands (/timein and /timeout)
        await self.tree.sync()
        print("Slash commands synced!")

bot = AttendanceBot()
PH_TZ = pytz.timezone('Asia/Manila')

# --- MODAL (Pop-up Textbox for Accomplishments) ---
class TimeoutModal(discord.ui.Modal, title="Daily Accomplishments"):
    def __init__(self, target_staff: discord.Member):
        super().__init__()
        self.target_staff = target_staff

    # Private textbox visible only to the user running the command
    accomplishments = discord.ui.TextInput(
        label="What tasks did you accomplish today?",
        style=discord.TextStyle.paragraph,
        placeholder="Example:\n- Completed banner design\n- Replied to client inquiries",
        required=True,
        max_length=1500
    )

    # Triggered when the Submit button is clicked
    async def on_submit(self, interaction: discord.Interaction):
        now_ph = datetime.now(PH_TZ)
        formatted_time = now_ph.strftime("%B %d, %Y | %I:%M %p")

        embed = discord.Embed(
            title="🔴 STAFF TIME-OUT",
            color=discord.Color.red()
        )
        embed.add_field(name="Staff", value=self.target_staff.mention, inline=True)
        embed.add_field(name="Real Time (PHT)", value=f"`{formatted_time}`", inline=True)
        embed.add_field(name="✅ Accomplishments", value=f"```\n{self.accomplishments.value}\n```", inline=False)
        embed.set_footer(text=f"Logged by: {interaction.user.display_name}")

        # Publicly post the time-out message in the channel
        await interaction.response.send_message(embed=embed)

# --- COMMAND 1: /timein ---
@bot.tree.command(name="timein", description="Time in for today's shift")
@app_commands.describe(staff="Mention the staff member")
async def timein(interaction: discord.Interaction, staff: discord.Member):
    # Security check: prevent users from timing in for someone else
    if interaction.user.id != staff.id:
        await interaction.response.send_message(
            "❌ You can only time in using your own Discord account!", 
            ephemeral=True # Visible only to the user
        )
        return

    now_ph = datetime.now(PH_TZ)
    formatted_time = now_ph.strftime("%B %d, %Y | %I:%M %p")

    embed = discord.Embed(
        title="🟢 STAFF TIME-IN",
        color=discord.Color.green()
    )
    embed.add_field(name="Staff", value=staff.mention, inline=True)
    embed.add_field(name="Real Time (PHT)", value=f"`{formatted_time}`", inline=True)

    await interaction.response.send_message(embed=embed)

# --- COMMAND 2: /timeout ---
@bot.tree.command(name="timeout", description="Time out and submit your daily accomplishments")
@app_commands.describe(staff="Mention the staff member")
async def timeout(interaction: discord.Interaction, staff: discord.Member):
    # Security check
    if interaction.user.id != staff.id:
        await interaction.response.send_message(
            "❌ You can only time out using your own Discord account!", 
            ephemeral=True
        )
        return

    # Open the private Pop-up Modal
    await interaction.response.send_modal(TimeoutModal(target_staff=staff))

@bot.event
async def on_ready():
    print(f"{bot.user} is now online!")

# Paste your newly reset Bot Token below
bot.run("MTU3NjkxODY5MDIzNzEyNDcwOA.GHipJG.gOtaKqmVo9pv0shJz5mJyLvvVqN8NMp6nwkSRU")