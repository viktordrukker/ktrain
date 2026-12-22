"""The two voices to design, and what the reference recording says."""
BASE = ("A woman about thirty years old, native Russian speaker with no accent, reading a book to one small child "
        "sitting close to her. Calm, unhurried, honest and natural, with a slight smile. Not an announcer, not theatrical, not excited. ")
VOICES = {
    "mama": BASE + "Low, warm, soft timbre, gentle chest voice, quiet and intimate.",
    "skazka": BASE + "Medium-low warm velvety timbre, a kind storyteller, melodic and lively but gentle intonation.",
}
REF_TEXT = ("Здравствуй, моя хорошая. Садись поближе, я тебе почитаю. Жила-была маленькая машинка. "
            "Как ты думаешь, куда она поехала?")

# how VoxCPM2 is asked to say a line (Qwen3's cloning model takes no such instruction)
STYLE = {"hello": "warm, glad to see the child, quietly smiling", "ask": "gentle, curious, inviting, unhurried",
         "name": "clear, calm, friendly", "story": "calm storyteller reading a book, soft and interested",
         "serious": "calm, quiet, a little serious", "tender": "very tender, soft, loving, slow",
         "praise": "warm, proud, quietly happy", "whisper": "almost whispering, very soft, sleepy, slow"}
