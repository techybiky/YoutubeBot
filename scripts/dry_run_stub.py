import sys, types, wave, struct, uuid, os

# stub reddit fetcher
fake_reddit = types.ModuleType('server.reddit_module')
fake_reddit.fetch_top_posts = lambda limit: [
    {'id': 'test1', 'title': 'Test title', 'selftext': 'Test body', 'url': 'https://picsum.photos/1080/1920'}
]
sys.modules['server.reddit_module'] = fake_reddit

# stub uploader
fake_up = types.ModuleType('server.upload_module')
fake_up.upload_to_youtube = lambda *a, **k: 'U_TEST'
sys.modules['server.upload_module'] = fake_up

# stub rewrite module
fake_rewrite = types.ModuleType('server.rewrite_module')
fake_rewrite.rewrite_to_short = lambda title, body, max_words=90: f"{title} — {body}"[:max_words]
sys.modules['server.rewrite_module'] = fake_rewrite

# stub voice module that writes a short silent wav and returns its path
fake_voice = types.ModuleType('server.voice_module')

def gen_voice(script, out_path):
    tmp = f"test_voice_{uuid.uuid4().hex}.wav"
    fr = 22050
    nframes = fr // 10
    with wave.open(tmp, 'w') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(fr)
        frames = [0] * nframes
        w.writeframes(struct.pack('<' + 'h' * len(frames), *frames))
    return tmp

fake_voice.generate_voice = gen_voice
sys.modules['server.voice_module'] = fake_voice

# stub animation module
fake_anim = types.ModuleType('server.animation_module')

def gen_anim(prompt, audio, out_path, num_frames=12, fps=24):
    tmp = f"test_video_{uuid.uuid4().hex}.mp4"
    # write a minimal mp4-ish header so the file exists
    with open(tmp, 'wb') as f:
        f.write(b"\x00\x00\x00\x18ftypmp42")
    return tmp

fake_anim.generate_animation = gen_anim
sys.modules['server.animation_module'] = fake_anim

# stub video module (legacy)
fake_video = types.ModuleType('server.video_module')

def create_video(audio, script, image_url, out_path):
    tmp = f"legacy_vid_{uuid.uuid4().hex}.mp4"
    with open(tmp, 'wb') as f:
        f.write(b"\x00\x00\x00\x18ftypmp42")
    return tmp

fake_video.create_video = create_video
sys.modules['server.video_module'] = fake_video

# Create a fake 'server' package module so intra-package imports succeed
pkg = types.ModuleType('server')
sys.modules['server'] = pkg

# Load pipeline.py as 'server.pipeline' directly from its file path
import importlib.util
pipeline_path = os.path.join(os.getcwd(), 'server', 'pipeline.py')
spec = importlib.util.spec_from_file_location('server.pipeline', pipeline_path)
pipeline = importlib.util.module_from_spec(spec)
sys.modules['server.pipeline'] = pipeline
spec.loader.exec_module(pipeline)

print(pipeline.run_full_pipeline(1))
