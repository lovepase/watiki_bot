#--------------------
# do this once at program startup
#--------------------
import socket
origGetAddrInfo = socket.getaddrinfo

def getAddrInfoWrapper(host, port, family=0, socktype=0, proto=0, flags=0):
    return origGetAddrInfo(host, port, socket.AF_INET, socktype, proto, flags)

# replace the original socket.getaddrinfo by our version
socket.getaddrinfo = getAddrInfoWrapper

#--------------------

import discord
from discord.opus import Encoder
import urllib
import csv
import sys,io

import subprocess
import shlex

class FFmpegPCMAudio(discord.AudioSource):
    def __init__(self, source, *, executable='ffmpeg', pipe=False, stderr=None, before_options=None, options=None):
        stdin = None if not pipe else source
        args = [executable]
        if isinstance(before_options, str):
            args.extend(shlex.split(before_options))
        args.append('-i')
        args.append('-' if pipe else source)
        args.extend(('-f', 's16le', '-ar', '48000', '-ac', '2', '-loglevel', 'warning'))
        if isinstance(options, str):
            args.extend(shlex.split(options))
        args.append('pipe:1')
        self._process = None
        try:
            self._process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr)
            self._stdout = io.BytesIO(
                self._process.communicate(input=stdin)[0]
            )
        except FileNotFoundError:
            raise discord.ClientException(executable + ' was not found.') from None
        except subprocess.SubprocessError as exc:
            raise discord.ClientException('Popen failed: {0.__class__.__name__}: {0}'.format(exc)) from exc
    def read(self):
        ret = self._stdout.read(Encoder.FRAME_SIZE)
        if len(ret) != Encoder.FRAME_SIZE:
            return b''
        return ret
    def cleanup(self):
        proc = self._process
        if proc is None:
            return
        proc.kill()
        if proc.poll() is None:
            proc.communicate()

        self._process = None

class Sitei():
	def __init__(self, url, time):
		self.url = url
		self.time = time

bot = discord.Client()

emotedic = {}
sitei = Sitei('無し',0)
@bot.event
async def on_ready():
	print(bot.user.name)


with open('analects.csv', encoding='utf-8') as f1:
	reader = csv.reader(f1)
	l1 = [row for row in reader][0]
with open('soundURL.csv', encoding='utf-8') as f2:
	reader2 = csv.reader(f2)
	l2 = [row for row in reader2][0]
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
emotedic=dict(zip(l1,l2))

@bot.event
async def on_message(message):
	if message.author.bot:
		return
	for dd in emotedic.keys():
		if dd in message.content:
			try:
				data = urllib.request.urlopen(emotedic[dd]).read()
				message.guild.voice_client.play(FFmpegPCMAudio(data, pipe = True))
			except discord.errors.ClientException:
				pass
	if message.content.startswith("!j "):
		command = message.content.replace("!j ","").split(' ')[0]
		args = message.content.replace("!j ","").split(' ')[1:]
		if command == "join":
			if message.guild.voice_client is not None:
				message.guild.voice_client.disconnect()
			if message.author.voice is not None:
				return await message.author.voice.channel.connect(), await message.add_reaction(emoji='✅')
			if message.author.voice is None:
				return await message.channel.send("You must be in a voice channel")
		if command == "leave":
			if message.author.voice is not None:
				urllib.request.urlcleanup()
				return await message.add_reaction(emoji='✅'), await message.guild.voice_client.disconnect()
			if message.author.voice is None:
				return await message.channel.send("You must be in the same voice channel as bot to disconnect it via command")
		if command == "end":
			return await message.add_reaction(emoji='✅'), await bot.close()

bot.run('ODc0ODA2MjkwNTc5MzI5MDM0.YRMU2A.AzSXXQvweXwWaSdo-KvzGL_uKwo')