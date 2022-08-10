from time import thread_time
from typing import List
from unicodedata import name
import discord
from discord.ext import commands
import random
import requests
import json

with open('data/database.json') as d:
    database = json.load(d)

with open('data/pictures.json') as f:
    pictures = json.load(f)


class randompic(commands.Cog):


    def __init__(self, client):
        self.client = client
    
    #Command to request images from Unsplash API
    @commands.command(aliases=['randpic', 'rp'])
    async def randompic(self, ctx, *word):


        word = list(word)

        name = " ".join(word)
        title = "%20".join(word)

        link = f"https://api.unsplash.com/search/photos?client_id=jGIDUVYIJWjBK2uUEteKA0z8DIOasANTPGSS49XeECc&query={title}&page=0"
        data = requests.get(link).json()


        if data["total_pages"] == 0:
            await ctx.send(f"There are no pictures for {name} on Unsplash :/" \
                            "\nUse `b.add` to add pictures to the bots online database!")

        else:
            ok = random.randint(0, 9)

            photo = data["results"][ok]["urls"]["regular"]
            creator = data["results"][ok]["user"]["name"]
            create_date = data["results"][ok]["updated_at"][:-10]
            socials = data["results"][ok]["user"]["portfolio_url"]
            invite_link = database["invite_link"]


            embed = discord.Embed(title=f"**{name.capitalize()}**", color=0x4ADEDE)

            embed.add_field(
                name = "Description",
                value = f'**Photo by:** {creator} on Unsplash' \
                        f'\n**Created on:** {create_date}' \
                        f'\n**Socials:** {socials}',
                inline = False
            )
            

            embed.set_footer(text=f"Invite the Random Picture Bot using this link! > {invite_link}")
            embed.set_image(url=photo)


            await ctx.send(embed=embed)
    
    #Command to add images to pictures.json if none are found on Unsplash API
    @commands.command(aliases=['a'])
    async def add(self, ctx, *np,):

        np = list(np)
        print(np)

        unsplash_link = f"https://api.unsplash.com/search/photos?client_id=jGIDUVYIJWjBK2uUEteKA0z8DIOasANTPGSS49XeECc&query={np[0]}&page=0"

        print(unsplash_link)

        data = requests.get(unsplash_link).json()

        if data["total_pages"] == 0:
            if np[0] not in pictures:
                pictures[np[0]] = []
                print(pictures[np[0]])
            pictures[np[0]].append(np[1])


        with open('data/pictures.json', 'w') as f:
            json.dump(pictures,f,indent=4)
        
        print("Pictures.json was updated.")
        

        ctx.send(f"{np[0]} was added to the Bot's database.")
    
    # Command for images from pictures.json
    @commands.command(aliases=["p"])
    async def picture(self, ctx, *word):

        embed=discord.Embed(
            title="",
            color=0xFFC0CB
        )

        #Return the requested image from pictures.json

        # if name in pictures:

        #     photo = pictures[name][random.randint(0, len(pictures[name] - 1))]
        #     embed = discord.Embed(title=f"**{name.capitalize()}**", color=0x4ADEDE)

        #     embed.add_field(
        #         name = "Description",
        #         value = f'**Photo of:** {name}',
        #         inline = False
        #     )

        #     await ctx.send(photo)


        await ctx.send(embed=embed)


def setup(client):
    client.add_cog(randompic(client))