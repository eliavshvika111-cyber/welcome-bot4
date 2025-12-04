import discord
from discord.ext import commands
import os
from datetime import datetime

intents = discord.Intents.default()
intents.members = True
intents.invites = True

bot = commands.Bot(command_prefix="!", intents=intents)

# טעינת הערכים מ־Railway
GUILD_ID = int(os.environ["GUILD_ID"])
CHANNEL_ID = int(os.environ["CHANNEL_ID"])

invites_cache = {}

@bot.event
async def on_ready():
    print(f"Bot is online as {bot.user}")

    guild = bot.get_guild(GUILD_ID)
    if guild:
        invites_cache[guild.id] = await guild.invites()
        print("Invite cache loaded for server:", guild.name)
    else:
        print("❌ GUILD_ID לא תקין או שהבוט לא נמצא בשרת")


def find_used_invite(before, after):
    for old in before:
        for new in after:
            if old.code == new.code and old.uses < new.uses:
                return new
    return None


@bot.event
async def on_member_join(member):
    if member.guild.id != GUILD_ID:
        return

    guild = member.guild
    channel = guild.get_channel(CHANNEL_ID)

    if channel is None:
        print("❌ CHANNEL_ID שגוי — הבוט לא מוצא את הערוץ!")
        return

    before = invites_cache.get(guild.id, [])
    after = await guild.invites()

    used = find_used_invite(before, after)
    invites_cache[guild.id] = after

    invite_code = used.code if used else "לא ידוע"
    inviter = used.inviter.mention if used else "לא ידוע"
    uses = used.uses if used else "0"

    avatar = member.avatar.url if member.avatar else member.default_avatar.url

    embed = discord.Embed(
        title="ברוך הבא לשרת! 👋",
        description=f"{member.mention} הצטרף אלינו עכשיו 😊",
        color=discord.Color.blue(),
        timestamp=datetime.utcnow()
    )

    embed.set_thumbnail(url=avatar)

    embed.add_field(
        name="⏰ נכנסת בתאריך",
        value=datetime.utcnow().strftime("%A, %B %d, %Y at %I:%M %p"),
        inline=False
    )

    embed.add_field(
        name="✉️ פרטי ההזמנה",
        value=f"מי הזמין: {inviter}\n"
              f"קוד הזמנה: **{invite_code}**\n"
              f"שימושים כעת: **{uses}**",
        inline=False
    )

    embed.set_footer(text=f"{guild.name} | {datetime.utcnow().date()}")

    await channel.send(embed=embed)


bot.run(os.environ["TOKEN"])