from faster_whisper import WhisperModel

# Use a tiny or base model for testing
model_size = "base"

# Initialize the model
print("Loading model...")
model = WhisperModel(model_size, device="cpu", compute_type="int8")

print("Transcribing vanakkam.mp3...")
segments, info = model.transcribe("vanakkam.mp3", beam_size=5, language="ta")

print("Detected language '%s' with probability %f" % (info.language, info.language_probability))

for segment in segments:
    print("[%.2fs -> %.2fs] %s" % (segment.start, segment.end, segment.text))