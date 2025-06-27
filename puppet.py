from pytubefix import YouTube
from pytubefix.cli import on_progress

url = "https://youtu.be/SQCSxqScSVQ?si=AGAJuQi9U8UOQLCn"

yt = YouTube(url)

stream = yt.streams.get_by_resolution

print(stream)

