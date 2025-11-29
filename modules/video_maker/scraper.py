import logging
import os
import yt_dlp

logger = logging.getLogger("VIDEO_SCRAPER")

class VideoScraper:
    def __init__(self, output_dir="output/raw_videos"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def download_video(self, url: str) -> str:
        """
        Downloads a video from a given URL (TikTok, Reels, YouTube Shorts).
        Returns the path to the downloaded file.
        """
        ydl_opts = {
            'outtmpl': f'{self.output_dir}/%(id)s.%(ext)s',
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'quiet': True,
            'no_warnings': True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                logger.info(f"Downloaded video: {filename}")
                return filename
        except Exception as e:
            logger.error(f"Error downloading video {url}: {e}")
            return None

    def search_and_download(self, query: str, limit: int = 1):
        """
        Searches for videos (simulated via direct URL for now as yt-dlp search is limited)
        or downloads from a list of known sources.
        For MVP, we might need a separate searcher or use yt-dlp "ytsearch:" prefix.
        """
        # TODO: Implement robust search. For now, using ytsearch
        search_query = f"ytsearch{limit}:{query} shorts"
        
        ydl_opts = {
            'outtmpl': f'{self.output_dir}/%(id)s.%(ext)s',
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'quiet': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([search_query])
                # Note: getting filenames from search download is trickier, 
                # usually requires a hook or listing dir.
                return True
        except Exception as e:
            logger.error(f"Search download failed: {e}")
            return False
