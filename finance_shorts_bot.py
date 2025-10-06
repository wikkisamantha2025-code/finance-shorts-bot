import os
import requests
from datetime import datetime
from moviepy.editor import TextClip, CompositeVideoClip, ColorClip
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from transformers import pipeline
from pytrends.request import TrendReq
from dotenv import load_dotenv

# ------------------------------
# LOAD ENV VARIABLES
# ------------------------------
load_dotenv()
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
STABLE_DIFFUSION_API = os.getenv("STABLE_DIFFUSION_API")
SHORT_DURATION = 15

# ------------------------------
# STEP 1: FETCH TRENDING FINANCE TOPICS
# ------------------------------
pytrends = TrendReq(hl='en-US', tz=360)
pytrends.build_payload(kw_list=["finance", "money", "investing"])
trending_data = pytrends.related_queries()["finance"]["top"]
topics = trending_data["query"].head(5).tolist() if trending_data is not None else ["Save Money Fast", "Investing Tips 2025"]
video_topics = topics[:2]

# ------------------------------
# STEP 2: GENERATE SCRIPT
# ------------------------------
generator = pipeline('text-generation', model='gpt2')

def generate_script(topic):
    prompt = f"Write a 50-word engaging YouTube Short script about {topic} in finance/money."
    result = generator(prompt, max_length=80)
    return result[0]['generated_text']

# ------------------------------
# STEP 3: GENERATE SEO TITLE, DESCRIPTION & HASHTAGS
# ------------------------------
seo_generator = pipeline('text-generation', model='gpt2')

def generate_seo_details(topic):
    title_prompt = f"Generate a catchy YouTube Short title about {topic} for finance/money."
    title = seo_generator(title_prompt, max_length=20)[0]['generated_text'].strip()
    
    desc_prompt = f"Generate an SEO-friendly YouTube video description (50-100 words) for a short about {topic} in finance/money including tips and advice."
    description = seo_generator(desc_prompt, max_length=120)[0]['generated_text'].strip()
    
    hashtags_prompt = f"Generate 5 relevant hashtags for a YouTube Short about {topic} in finance/money."
    hashtags = seo_generator(hashtags_prompt, max_length=30)[0]['generated_text'].replace('\n',' ').strip()
    
    return title, description, hashtags

# ------------------------------
# STEP 4: CREATE VIDEO
# ------------------------------
def create_video(script_text, video_filename):
    bg_clip = ColorClip(size=(720,1280), color=(0,0,0), duration=SHORT_DURATION)
    txt_clip = TextClip(script_text, fontsize=50, color='white', method='caption', size=(700,1200))
    txt_clip = txt_clip.set_duration(SHORT_DURATION).set_position('center')
    video = CompositeVideoClip([bg_clip, txt_clip])
    video.write_videofile(video_filename, fps=24)

# ------------------------------
# STEP 5: CREATE AI THUMBNAIL
# ------------------------------
def create_ai_thumbnail(topic, thumb_filename):
    if not STABLE_DIFFUSION_API:
        bg_clip = ColorClip(size=(1280,720), color=(255,0,0), duration=1)
        txt_clip = TextClip(topic, fontsize=80, color='white', method='caption', size=(1200,600))
        txt_clip = txt_clip.set_duration(1).set_position('center')
        thumbnail = CompositeVideoClip([bg_clip, txt_clip])
        thumbnail.save_frame(thumb_filename)
        return
    
    url = "https://stablediffusionapi.com/api/v3/text2img"
    data = {
        "key": STABLE_DIFFUSION_API,
        "prompt": f"Eye-catching YouTube thumbnail for finance video: {topic}",
        "width": "1280",
        "height": "720"
    }
    response = requests.post(url, json=data).json()
    image_url = response['output'][0]['url']
    img_data = requests.get(image_url).content
    with open(thumb_filename, 'wb') as f:
        f.write(img_data)

# ------------------------------
# STEP 6: UPLOAD TO YOUTUBE
# ------------------------------
youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)

def upload_youtube(video_file, title, description, hashtags, thumb_file):
    full_description = f"{description}\n\n{hashtags}"
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {"title": title,
                        "description": full_description,
                        "tags":["Finance","Money","Investing"]},
            "status": {"privacyStatus":"public"}
        },
        media_body=MediaFileUpload(video_file)
    )
    response = request.execute()
    print("Uploaded video ID:", response['id'])
    youtube.thumbnails().set(videoId=response['id'], media_body=MediaFileUpload(thumb_file)).execute()

# ------------------------------
# STEP 7: FULL AUTOMATION
# ------------------------------
for i, topic in enumerate(video_topics):
    print(f"Processing video: {topic}")
    script = generate_script(topic)
    video_file = f"video_{i}.mp4"
    thumb_file = f"thumb_{i}.jpg"
    
    create_video(script, video_file)
    create_ai_thumbnail(topic, thumb_file)
    
    title, description, hashtags = generate_seo_details(topic)
    upload_youtube(video_file, title, description, hashtags, thumb_file)
    print(f"Uploaded {topic} successfully!")
