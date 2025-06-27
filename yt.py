from pytubefix import YouTube
from pytubefix.cli import on_progress
import pyperclip



url = "https://www.youtube.com/watch?v=tCDvOQI3pco"




def download(url):
    yt = YouTube(url)
    yt.streams.get_lowest_resolution().download()


def title(url):
    yt = YouTube(url)
    return yt.title