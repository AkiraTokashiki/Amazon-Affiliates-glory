import logging
import os
from moviepy.editor import VideoFileClip, AudioFileClip
from moviepy.video.fx.all import crop

logger = logging.getLogger("VIDEO_EDITOR")

class VideoEditor:
    def __init__(self, output_dir="output/final_videos"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def process_video(self, video_path: str, audio_path: str, output_filename: str = None) -> str:
        """
        Removes watermark (via crop) and replaces audio.
        """
        if not output_filename:
            output_filename = f"final_{os.path.basename(video_path)}"
        
        output_path = os.path.join(self.output_dir, output_filename)
        
        try:
            # Load Video
            video = VideoFileClip(video_path)
            
            # 1. Remove Watermark (Simple Crop)
            # TikTok watermarks are usually at top/bottom. We crop 10% from top and bottom.
            w, h = video.size
            cropped_video = crop(video, y1=int(h*0.1), y2=int(h*0.9))
            
            # 2. Replace Audio
            if audio_path and os.path.exists(audio_path):
                new_audio = AudioFileClip(audio_path)
                
                # Loop audio if video is longer, or cut audio if video is shorter?
                # Usually for viral shorts, we want the video to match the audio length
                # OR loop the video to match audio.
                # Strategy: Trim video to audio length (if audio is main content)
                
                final_duration = min(cropped_video.duration, new_audio.duration)
                final_video = cropped_video.subclip(0, final_duration)
                final_video = final_video.set_audio(new_audio.subclip(0, final_duration))
            else:
                logger.warning("Audio path invalid, keeping original audio (processed video only).")
                final_video = cropped_video

            # Write Output
            final_video.write_videofile(output_path, codec="libx264", audio_codec="aac", logger=None)
            
            # Cleanup
            video.close()
            if 'new_audio' in locals(): new_audio.close()
            
            logger.info(f"Video processed successfully: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Error processing video: {e}")
            return None
