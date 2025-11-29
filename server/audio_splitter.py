# server/audio_splitter.py
from moviepy.editor import AudioFileClip

def split_audio_by_scenes(audio_path, scenes):
    """
    Calculates near-perfect durations per scene by weighting punctuation.
    """

    audio = AudioFileClip(audio_path)

    def weight(text):
        w = len(text)
        w += text.count(".") * 15
        w += text.count(",") * 8
        w += text.count("—") * 10
        w += text.count("…") * 12
        return w

    weights = [weight(sc["text"]) for sc in scenes]
    total_weight = sum(weights)

    durations = []
    for w in weights:
        portion = w / total_weight
        durations.append(audio.duration * portion)

    return durations
