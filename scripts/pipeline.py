import asyncio, json, os, subprocess, sys, tempfile
from pathlib import Path
import edge_tts
from PIL import Image, ImageDraw, ImageFont
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT = Path(__file__).resolve().parents[1]
W, H = 1080, 1920
VOICE = "pt-BR-AntonioNeural"

def run(args):
    subprocess.run(args, check=True)

def font(size, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, size) if Path(p).exists() else ImageFont.load_default()

def wrap(draw, text, f, limit):
    lines, current = [], ""
    for word in text.split():
        candidate = (current + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=f)[2] <= limit:
            current = candidate
        else:
            if current: lines.append(current)
            current = word
    if current: lines.append(current)
    return lines

def card(text, index, path):
    colors = [(17, 36, 78), (28, 52, 91), (47, 37, 88)]
    im = Image.new("RGB", (W, H), colors[index % 3])
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((650, -160, 1260, 450), fill=(75, 160, 235, 65))
    d.ellipse((-250, 1250, 500, 2050), fill=(255, 170, 80, 55))
    d.rounded_rectangle((65, 320, 1015, 1580), radius=64, fill=(7, 15, 34, 190), outline=(255,255,255,80), width=4)
    f = font(86, True)
    lines = wrap(d, text.upper(), f, 820)
    y = (H - len(lines) * 112) // 2
    for line in lines:
        b = d.textbbox((0,0), line, font=f, stroke_width=3)
        d.text(((W-(b[2]-b[0]))//2, y), line, font=f, fill="white", stroke_width=3, stroke_fill=(0,0,0,180))
        y += 112
    d.text((W//2, 1690), "UNIVERSO ANIMADO", font=font(38, True), anchor="mm", fill=(255,220,120))
    im.save(path)

async def voice(text, path):
    await edge_tts.Communicate(text, VOICE, rate="+3%").save(str(path))

def render(item, folder):
    clips = []
    for i, scene in enumerate(item["scenes"]):
        img, audio, clip = folder/f"scene{i}.png", folder/f"voice{i}.mp3", folder/f"clip{i}.mp4"
        card(scene["text"], i, img)
        asyncio.run(voice(scene["narration"], audio))
        run(["ffmpeg","-y","-loop","1","-i",str(img),"-i",str(audio),"-vf",f"scale={W}:{H},format=yuv420p","-c:v","libx264","-tune","stillimage","-c:a","aac","-b:a","128k","-shortest","-movflags","+faststart",str(clip)])
        clips.append(clip)
    listing = folder/"concat.txt"
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
    output = folder/"short.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy","-movflags","+faststart",str(output)])
    return output

def main():
    queue = json.loads((ROOT/"queue.json").read_text(encoding="utf-8"))
    state_file = ROOT/"published.json"
    state = json.loads(state_file.read_text(encoding="utf-8"))
    done = set(state.get("published_ids", []))
    item = next((x for x in queue if x["id"] not in done), None)
    if item is None:
        print("Fila vazia.")
        return
    if len(item.get("scenes", [])) != 3:
        raise ValueError("Cada Short deve ter exatamente três cenas.")
    privacy = os.getenv("YT_PRIVACY_STATUS", "private")
    if privacy not in {"private", "unlisted", "public"}:
        raise ValueError("YT_PRIVACY_STATUS inválido.")
    oauth = json.loads(os.environ["YT_CLIENT_SECRET_JSON"])
    cfg = oauth.get("installed") or oauth.get("web")
    creds = Credentials(token=None, refresh_token=os.environ["YT_REFRESH_TOKEN"], token_uri=cfg["token_uri"], client_id=cfg["client_id"], client_secret=cfg["client_secret"], scopes=["https://www.googleapis.com/auth/youtube.upload"])
    yt = build("youtube", "v3", credentials=creds)
    with tempfile.TemporaryDirectory() as tmp:
        video = render(item, Path(tmp))
        result = yt.videos().insert(part="snippet,status", body={
            "snippet": {"title": item["title"][:100], "description": item["description"][:5000], "categoryId": "27", "defaultLanguage": "pt-BR"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}
        }, media_body=MediaFileUpload(str(video), mimetype="video/mp4", resumable=True)).execute()
    state.setdefault("published_ids", []).append(item["id"])
    state.setdefault("youtube_video_ids", []).append(result["id"])
    state_file.write_text(json.dumps(state, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"Upload ({privacy}): https://youtu.be/{result['id']}")

if __name__ == "__main__":
    main()
