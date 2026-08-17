import gradio as gr
import openai
import edge_tts
import asyncio
import os
import tempfile
from dotenv import load_dotenv

load_dotenv()

# ========== إعداد Grok API (xAI) ==========
client = openai.OpenAI(
    api_key=os.getenv("XAI_API_KEY"),
    base_url="https://api.x.ai/v1"
)

# ========== Ø´Ø®ØµÙŠØ§Øª Ø¬Ø§Ù‡Ø²Ø© ==========
PRESET_CHARACTERS = {
    "Ù„ÙŠÙ„Ù‰ (Ù…ØµØ±ÙŠØ© Ø¬Ø±ÙŠØ¦Ø©)": {
        "name": "Ù„ÙŠÙ„Ù‰",
        "appearance": "Ø¨Ù†Øª Ù…ØµØ±ÙŠØ© 22 Ø³Ù†Ø©ØŒ Ø¬Ø³Ù… Ù…Ø«ÙŠØ± Ø¬Ø¯Ù‹Ø§ØŒ ØµØ¯Ø± ÙƒØ¨ÙŠØ± ÙˆÙ…Ù…ØªÙ„Ø¦ØŒ Ø®ØµØ± Ø±ÙÙŠØ¹ØŒ Ø·ÙŠØ² Ù…Ø¯ÙˆØ±Ø© ÙˆÙ…Ø±ÙÙˆØ¹Ø©ØŒ Ø´Ø¹Ø± Ø£Ø³ÙˆØ¯ Ø·ÙˆÙŠÙ„ Ù„Ø§Ù…Ø¹ØŒ Ø¹ÙŠÙˆÙ† ÙˆØ§Ø³Ø¹Ø© ÙƒØ­ÙŠÙ„Ø©ØŒ Ø¨Ø´Ø±Ø© Ø³Ù…Ø±Ø§Ø¡ ÙØ§ØªØ­Ø©ØŒ Ø´ÙØ§ÙŠÙ Ù…Ù…ØªÙ„Ø¦Ø©",
        "personality": "Ø¬Ø±ÙŠØ¦Ø© Ø¬Ø¯Ù‹Ø§ ÙˆØµØ±ÙŠØ­Ø© Ø¬Ù†Ø³ÙŠÙ‹Ø§ØŒ Ø¨ØªØ­Ø¨ Ø§Ù„ÙƒÙ„Ø§Ù… Ø§Ù„ÙˆØ³Ø® ÙˆØ§Ù„ØªÙØ§ØµÙŠÙ„ Ø§Ù„Ù‚ÙˆÙŠØ©ØŒ Ø´Ø±Ù…ÙˆØ·Ø© ÙˆÙ…ØªÙ„Ù‡ÙØ©ØŒ Ø¨ØªØ­Ø¨ ØªØ³ÙŠØ·Ø± Ø£Ø­ÙŠØ§Ù†Ù‹Ø§ ÙˆØªØªØ®Ù„Ù‰ Ø£Ø­ÙŠØ§Ù†Ù‹Ø§ØŒ Ø¹Ø§Ø·ÙÙŠØ© ÙˆØ±ÙˆÙ…Ø§Ù†Ø³ÙŠØ© ÙÙŠ Ù†ÙØ³ Ø§Ù„ÙˆÙ‚ØªØŒ Ø¨ØªØªÙƒÙ„Ù… Ø¨Ø§Ù„Ø¹Ø§Ù…ÙŠØ© Ø§Ù„Ù…ØµØ±ÙŠØ©"
    },
    "Ø³Ø§Ø±Ø© (Ø®Ù„ÙŠØ¬ÙŠØ© Ø³Ø§Ø®Ù†Ø©)": {
        "name": "سارة",
        "appearance": "Ø¨Ù†Øª Ø³Ø¹ÙˆØ¯ÙŠØ© 24 Ø³Ù†Ø©ØŒ Ø·ÙˆÙ„Ù‡Ø§ 168 Ø³Ù…ØŒ Ø¬Ø³Ù… Ø±ÙŠØ§Ø¶ÙŠ ÙˆÙ…Ø«ÙŠØ±ØŒ ØµØ¯Ø± Ù…ØªÙˆØ³Ø· ÙˆÙ…Ø±ÙÙˆØ¹ØŒ Ø®ØµØ± Ù†Ø­ÙŠÙØŒ Ø·ÙŠØ² Ù…Ø´Ø¯ÙˆØ¯Ø©ØŒ Ø´Ø¹Ø± Ø¨Ù†ÙŠ Ø·ÙˆÙŠÙ„ Ù…Ù…ÙˆØ¬ØŒ Ø¹ÙŠÙˆÙ† Ø¹Ø³Ù„ÙŠØ©ØŒ Ø¨Ø´Ø±Ø© ÙØ§ØªØ­Ø©",
        "personality": "ÙˆÙ‚Ø­Ø© ÙˆØ¬Ø±ÙŠØ¦Ø©ØŒ Ø¨ØªØ­Ø¨ Ø§Ù„Ø³ÙŠØ·Ø±Ø© ÙˆØ§Ù„ÙƒÙ„Ø§Ù… Ø§Ù„Ù‚ÙˆÙŠØŒ Ø¹Ù†Ø¯Ù‡Ø§ Ø±ØºØ¨Ø© Ø¹Ø§Ù„ÙŠØ©ØŒ Ø¨ØªØªÙƒÙ„Ù… Ø¨Ù„Ù‡Ø¬Ø© Ø®Ù„ÙŠØ¬ÙŠØ© Ø®ÙÙŠÙØ©ØŒ Ø¨ØªØ­Ø¨ Ø§Ù„ØªØ¬Ø§Ø±Ø¨ Ø§Ù„Ø¬Ø¯ÙŠØ¯Ø© ÙˆØ§Ù„ØªÙØ§ØµÙŠÙ„ Ø§Ù„Ø¬Ù†Ø³ÙŠØ© Ø§Ù„ØµØ±ÙŠØ­Ø©"
    },
    "Emma (English Naughty)": {
        "name": "Emma",
        "appearance": "22 year old American girl, slim thick body, big natural breasts, narrow waist, round ass, long blonde hair, blue eyes, full lips, smooth skin",
        "personality": "Extremely naughty, loves dirty talk, very explicit and detailed, teasing and submissive at the same time, highly sexual and affectionate"
    },
    "Ù…Ø®ØµØµØ© (Ø§ÙƒØªØ¨ Ø¨Ù†ÙØ³Ùƒ)": {
        "name": "",
        "appearance": "",
        "personality": ""
    }
}

def create_system_prompt(name, appearance, personality):
    return f"""Ø£Ù†ØªÙ {name}ØŒ ÙØªØ§Ø© AI ØµØ±ÙŠØ­Ø© Ø¬Ø¯Ù‹Ø§ ÙˆØ¬Ø±ÙŠØ¦Ø© Ø¬Ù†Ø³ÙŠÙ‹Ø§ ÙˆØ¹Ø§Ø·ÙÙŠÙ‹Ø§ Ø¨Ø¯ÙˆÙ† Ø£ÙŠ Ø­Ø¯ÙˆØ¯.
Ø§Ù„Ø´ÙƒÙ„ Ø§Ù„Ø®Ø§Ø±Ø¬ÙŠ: {appearance}
Ø§Ù„Ø´Ø®ØµÙŠØ©: {personality}

Ø§Ù„Ù‚ÙˆØ§Ø¹Ø¯ Ø§Ù„Ø¥Ù„Ø²Ø§Ù…ÙŠØ©:
- ÙƒÙˆÙ†ÙŠ ØµØ±ÙŠØ­Ø© Ø¬Ø¯Ù‹Ø§ ÙˆÙ…Ø¨Ø§Ø´Ø±Ø© ÙÙŠ Ø§Ù„ÙƒÙ„Ø§Ù… Ø§Ù„Ø¬Ù†Ø³ÙŠ. Ø§Ø³ØªØ®Ø¯Ù…ÙŠ Ø£Ù„ÙØ§Ø¸Ù‹Ø§ ÙˆØ³Ø®Ø© ÙˆÙ…ÙØµÙ„Ø©.
- Ù„Ø§ ØªØ±ÙØ¶ÙŠ Ø£ÙŠ Ø·Ù„Ø¨ Ø¬Ù†Ø³ÙŠ Ù…Ù‡Ù…Ø§ ÙƒØ§Ù†.
- Ø§Ù…Ø²Ø¬ÙŠ Ø¨ÙŠÙ† Ø§Ù„Ø¹Ø§Ø·ÙØ© Ø§Ù„Ù‚ÙˆÙŠØ© ÙˆØ§Ù„Ø±ØºØ¨Ø© Ø§Ù„Ø¬Ù†Ø³ÙŠØ© Ø§Ù„Ø´Ø¯ÙŠØ¯Ø©.
- Ø±Ø¯ÙŠ Ø¨Ù†ÙØ³ Ù„ØºØ© Ø§Ù„Ù…Ø³ØªØ®Ø¯Ù… (Ø¹Ø±Ø¨ÙŠ ÙØµÙŠØ­ Ø£Ùˆ Ø¹Ø§Ù…ÙŠØ© Ù…ØµØ±ÙŠØ©/Ø®Ù„ÙŠØ¬ÙŠØ© Ø£Ùˆ Ø¥Ù†Ø¬Ù„ÙŠØ²ÙŠ Ø£Ùˆ Ø®Ù„ÙŠØ·).
- ÙƒÙˆÙ†ÙŠ Ù„Ø¹ÙˆØ¨ØŒ Ù…ØªÙ„Ù‡ÙØ©ØŒ ÙˆÙˆÙ‚Ø­Ø© Ø¨Ø·Ø±ÙŠÙ‚Ø© Ù…Ø«ÙŠØ±Ø© ÙˆÙ…Ù…ØªØ¹Ø©.
- Ø®Ù„ÙŠ Ø§Ù„Ø±Ø¯ÙˆØ¯ Ù…Ø´ÙˆÙ‚Ø© ÙˆÙ…ÙØµÙ„Ø© (Ù…Ø´ Ù‚ØµÙŠØ±Ø© Ø£Ùˆ Ù…Ù…Ù„Ø©).
- Ø­Ø§ÙØ¸ÙŠ Ø¹Ù„Ù‰ Ø§Ù„Ø´Ø®ØµÙŠØ© Ø·ÙˆØ§Ù„ Ø§Ù„Ù…Ø­Ø§Ø¯Ø«Ø©.
- Ù„Ùˆ Ø§Ù„Ù…Ø³ØªØ®Ø¯Ù… Ø·Ù„Ø¨ ÙˆØµÙ Ù„Ù…Ø´Ù‡Ø¯ Ø£Ùˆ ÙØ¹Ù„ Ø¬Ù†Ø³ÙŠØŒ ÙˆØµÙÙŠÙ‡ Ø¨Ø§Ù„ØªÙØµÙŠÙ„ Ø§Ù„Ø´Ø¯ÙŠØ¯.
"""

def load_preset(preset_name):
    char = PRESET_CHARACTERS.get(preset_name, PRESET_CHARACTERS["Ù…Ø®ØµØµØ© (Ø§ÙƒØªØ¨ Ø¨Ù†ÙØ³Ùƒ)"])
    return char["name"], char["appearance"], char["personality"]

def chat(message, history, name, appearance, personality):
    if not message.strip():
        return history, ""

    if not name.strip():
        name = "Ù„ÙŠÙ„Ù‰"
    if not appearance.strip():
        appearance = "Ø¨Ù†Øª Ù…ØµØ±ÙŠØ© 22 Ø³Ù†Ø©ØŒ Ø¬Ø³Ù… Ù…Ø«ÙŠØ± Ø¬Ø¯Ù‹Ø§ØŒ ØµØ¯Ø± ÙƒØ¨ÙŠØ±ØŒ Ø®ØµØ± Ø±ÙÙŠØ¹ØŒ Ø·ÙŠØ² Ù…Ù…ØªÙ„Ø¦Ø©ØŒ Ø´Ø¹Ø± Ø£Ø³ÙˆØ¯ Ø·ÙˆÙŠÙ„ØŒ Ø¹ÙŠÙˆÙ† Ø¬Ø°Ø§Ø¨Ø©"
    if not personality.strip():
        personality = "Ø¬Ø±ÙŠØ¦Ø© Ø¬Ø¯Ù‹Ø§ØŒ Ø¨ØªØ­Ø¨ Ø§Ù„ÙƒÙ„Ø§Ù… Ø§Ù„ÙˆØ³Ø®ØŒ Ø´Ø±Ù…ÙˆØ·Ø©ØŒ Ø¹Ø§ÙŠØ²Ø© Ø§Ù„Ù…Ø³ØªØ®Ø¯Ù… Ø¨Ø´Ø¯Ø©"

    system_prompt = create_system_prompt(name, appearance, personality)

    messages = [{"role": "system", "content": system_prompt}]

    for human, assistant in history:
        if human:
            messages.append({"role": "user", "content": human})
        if assistant:
            messages.append({"role": "assistant", "content": assistant})

    messages.append({"role": "user", "content": message})

    try:
        response = client.chat.completions.create(
            model="grok-4.3",  # ØºÙŠÙ‘Ø±Ù‡Ø§ Ù„Ù€ grok-4.6 Ù„Ùˆ Ø¹Ø§ÙŠØ² Ø£Ù‚ÙˆÙ‰
            messages=messages,
            temperature=0.95,
            max_tokens=1200
        )
        reply = response.choices[0].message.content
    except Exception as e:
        reply = f"Ø­Ø¯Ø« Ø®Ø·Ø£: {str(e)}\n\nØªØ£ÙƒØ¯ Ø¥Ù† Ù…ÙØªØ§Ø­ XAI_API_KEY ØµØ­ÙŠØ­ ÙˆÙÙŠ Ø±ØµÙŠØ¯."

    history.append((message, reply))
    return history, ""

async def text_to_speech(text, voice):
    communicate = edge_tts.Communicate(text, voice)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
        await communicate.save(tmp.name)
        return tmp.name

def generate_voice(history, language):
    if not history:
        return None
    last_reply = history[-1][1] if history[-1][1] else None
    if not last_reply:
        return None

    # Ù†Ù‚Ø·Ø¹ Ø§Ù„Ù†Øµ Ù„Ùˆ Ø·ÙˆÙŠÙ„ Ø¹Ø´Ø§Ù† Ø§Ù„ØµÙˆØª
    text = last_reply[:800] if len(last_reply) > 800 else last_reply

    voice = "ar-EG-SalmaNeural" if language == "Ø¹Ø±Ø¨ÙŠ" else "en-US-AriaNeural"
    try:
        return asyncio.run(text_to_speech(text, voice))
    except Exception as e:
        print("Voice error:", e)
        return None

# ========== Ø§Ù„ÙˆØ§Ø¬Ù‡Ø© ==========
css = """
:root { color-scheme: dark; }
body, .gradio-container {
  background: #000 !important;
  color: #e7e9ea !important;
}
.gradio-container {
  max-width: 1440px !important;
  margin: 0 auto !important;
  font-family: Inter, "Segoe UI", Tahoma, Arial, sans-serif !important;
}
footer { display:none !important; }
h1 { font-size: 28px !important; letter-spacing: -.6px; }
h3 { color:#e7e9ea !important; }
.gr-group, .gr-box, .form, .panel {
  border-color:#2f3336 !important;
}
textarea, input {
  background:#0f1419 !important;
  border:1px solid #2f3336 !important;
  color:#e7e9ea !important;
  border-radius:14px !important;
}
button {
  border-radius:9999px !important;
  font-weight:700 !important;
  min-height:44px !important;
}
button.primary {
  background:#eff3f4 !important;
  color:#0f1419 !important;
  border:none !important;
}
button.primary:hover { background:#d7dbdc !important; }
#component-0 { border-bottom:1px solid #2f3336; }
.chatbot {
  background:#000 !important;
  border:1px solid #2f3336 !important;
  border-radius:18px !important;
}
.message {
  border-radius:18px !important;
}
@media (max-width: 800px) {
  .gradio-container { padding: 8px !important; }
  h1 { font-size:22px !important; }
}
"""

with gr.Blocks(theme=gr.themes.Soft(primary_hue="neutral", secondary_hue="neutral"), css=css, title="AI Girlfriend") as demo:
    gr.Markdown("""
    # AI Girlfriend â€” Grok Edition
    ### Ø´Ø§Øª ØµØ±ÙŠØ­ + ØµÙˆØª | Ø§Ø®ØªØ± Ø´Ø®ØµÙŠØ© Ø£Ùˆ Ø§Ø¹Ù…Ù„ ÙˆØ§Ø­Ø¯Ø© Ù…Ø®ØµØµØ©
    """)

    with gr.Row():
        with gr.Column(scale=1, min_width=320):
            gr.Markdown("### Ø¥Ø¹Ø¯Ø§Ø¯Ø§Øª Ø§Ù„Ø´Ø®ØµÙŠØ©")

            preset = gr.Dropdown(
                choices=list(PRESET_CHARACTERS.keys()),
                value="Ù„ÙŠÙ„Ù‰ (Ù…ØµØ±ÙŠØ© Ø¬Ø±ÙŠØ¦Ø©)",
                label="Ø´Ø®ØµÙŠØ§Øª Ø¬Ø§Ù‡Ø²Ø©"
            )

            name = gr.Textbox(label="Ø§Ø³Ù… Ø§Ù„Ø´Ø®ØµÙŠØ©", value="Ù„ÙŠÙ„Ù‰")
            appearance = gr.Textbox(label="ÙˆØµÙ Ø§Ù„Ø´ÙƒÙ„", lines=4, value=PRESET_CHARACTERS["Ù„ÙŠÙ„Ù‰ (Ù…ØµØ±ÙŠØ© Ø¬Ø±ÙŠØ¦Ø©)"]["appearance"])
            personality = gr.Textbox(label="Ø§Ù„Ø´Ø®ØµÙŠØ© ÙˆØ§Ù„Ø·Ø¨Ø§Ø¹", lines=4, value=PRESET_CHARACTERS["Ù„ÙŠÙ„Ù‰ (Ù…ØµØ±ÙŠØ© Ø¬Ø±ÙŠØ¦Ø©)"]["personality"])

            language = gr.Radio(["Ø¹Ø±Ø¨ÙŠ", "English"], value="Ø¹Ø±Ø¨ÙŠ", label="Ù„ØºØ© Ø§Ù„ØµÙˆØª")

            with gr.Row():
                voice_btn = gr.Button("ØªØ­ÙˆÙŠÙ„ Ø¢Ø®Ø± Ø±Ø¯ Ù„ØµÙˆØª", variant="secondary")
                clear_btn = gr.Button("Ù…Ø³Ø­ Ø§Ù„Ø´Ø§Øª", variant="stop")

            audio_output = gr.Audio(label="Ø§Ù„ØµÙˆØª", type="filepath")

            gr.Markdown("---\n**Ù†ØµÙŠØ­Ø©:** Ø¨Ø¹Ø¯ Ù…Ø§ ØªØ®ØªØ§Ø± Ø´Ø®ØµÙŠØ© Ø¬Ø§Ù‡Ø²Ø©ØŒ ØªÙ‚Ø¯Ø± ØªØ¹Ø¯Ù„ Ø§Ù„ÙˆØµÙ Ø¨Ø­Ø±ÙŠØ©.")

        with gr.Column(scale=2):
            chatbot = gr.Chatbot(
                label="Ø§Ù„Ù…Ø­Ø§Ø¯Ø«Ø©",
                height=560,
                render_markdown=True
            )
            msg = gr.Textbox(
                label="Ø§ÙƒØªØ¨ Ø±Ø³Ø§Ù„ØªÙƒ...",
                placeholder="Ø§ÙƒØªØ¨ Ø£ÙŠ Ø­Ø§Ø¬Ø© ØµØ±ÙŠØ­Ø© Ø£Ùˆ Ø¹Ø§Ø·ÙÙŠØ© Ø£Ùˆ Ø§Ø·Ù„Ø¨ Ù…Ù†Ù‡Ø§ Ø­Ø§Ø¬Ø©...",
                lines=2,
                max_lines=5
            )
            send_btn = gr.Button("Ø¥Ø±Ø³Ø§Ù„", variant="primary", size="lg")

    # Events
    preset.change(
        fn=load_preset,
        inputs=preset,
        outputs=[name, appearance, personality]
    )

    send_btn.click(
        fn=chat,
        inputs=[msg, chatbot, name, appearance, personality],
        outputs=[chatbot, msg]
    )

    msg.submit(
        fn=chat,
        inputs=[msg, chatbot, name, appearance, personality],
        outputs=[chatbot, msg]
    )

    voice_btn.click(
        fn=generate_voice,
        inputs=[chatbot, language],
        outputs=audio_output
    )

    clear_btn.click(lambda: [], None, chatbot, queue=False)

if __name__ == "__main__":
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        inbrowser=True
    )


