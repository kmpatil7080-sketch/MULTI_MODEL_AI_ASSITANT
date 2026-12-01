
import streamlit as st
import hashlib
import io
import textwrap
from pathlib import Path

from services.groq_service import get_ai_response
from services.image_service import generate_image
from rag.pdf_service import process_pdf, ask_pdf
from agents.agent_service import run_agent


# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Multimodal AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

DEVELOPER = "Kamlesh Maruti Patil"
GITHUB_URL = "https://github.com/kmpatil7080-sketch"

BASE_DIR = Path(__file__).resolve().parent
PROFILE_IMAGE = BASE_DIR / "assets" / "developer_profile.jpg"

PAGES = [
    "Home",
    "AI Chat",
    "Image Generator",
    "PDF Assistant",
    "AI Agent"
]

if "nav" not in st.session_state:
    st.session_state.nav = "Home"

if "navigation_radio" not in st.session_state:
    st.session_state.navigation_radio = "Home"


def navigate(page):
    st.session_state.nav = page


def navigate_from_radio():
    st.session_state.nav = st.session_state.navigation_radio


def render_html(content):
    """Render HTML directly using Streamlit's HTML renderer."""
    st.html(textwrap.dedent(content).strip())


@st.dialog("Developer Profile Photo")
def show_full_profile_photo():
    """Show the original developer photo at a larger size."""
    if PROFILE_IMAGE.exists():
        st.image(str(PROFILE_IMAGE), use_container_width=True)
        st.caption("Full-size view of the original profile image.")
    else:
        st.warning("Profile image not found in the assets folder.")


# =====================================================
# DESIGN SYSTEM + ANIMATIONS
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #090a0f;
    --panel: #12141c;
    --panel2: #171a23;
    --border: #292d3a;
    --white: #f4f5f9;
    --muted: #9ba3b3;
    --purple: #a18aff;
    --cyan: #65d9e8;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 15% 5%, #7156b512, transparent 35%),
        radial-gradient(ellipse at 90% 80%, #36b9c00b, transparent 35%),
        var(--bg);
    color: var(--white);
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #0d0f15;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.5rem;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    color: var(--white) !important;
    font-weight: 700 !important;
    letter-spacing: -0.5px;
}

p, li {
    color: #b8bfcc;
}

[data-testid="stCaptionContainer"] {
    color: var(--muted);
}

hr {
    border-color: var(--border);
}

#MainMenu, footer {
    visibility: hidden;
}

/* ANIMATION KEYFRAMES */

@keyframes float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-9px); }
}

@keyframes glow {
    0%, 100% { box-shadow: 0 0 12px #a18aff18; }
    50% { box-shadow: 0 0 27px #a18aff45; }
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: .45; }
}

@keyframes gradientMove {
    0% { background-position: 0% 50%; }
    100% { background-position: 200% 50%; }
}

@keyframes borderGlow {
    0%, 100% { border-color: #343044; }
    50% { border-color: #7967b7; }
}

/* SIDEBAR BRAND */

.brand {
    text-align: center;
    padding: 12px 4px 25px;
}

.brand-logo {
    font-size: 43px;
    margin-bottom: 12px;
    filter: drop-shadow(0 0 12px #9b83ff75);
    animation: float 4s ease-in-out infinite;
}

.brand-title {
    font-size: 18px;
    line-height: 1.45;
    font-weight: 800;
    letter-spacing: 1px;
    color: #f4f3fa;
}

.brand-subtitle {
    font-size: 11px;
    color: #8992a4;
    margin-top: 9px;
}

/* NAVIGATION */

[data-testid="stRadio"] label {
    color: #b9c0cd !important;
    font-size: 13px;
    padding: 7px 10px;
    border-radius: 8px;
    transition: all .25s ease;
}

[data-testid="stRadio"] label:hover {
    background: #1b1e2a;
    color: white !important;
    transform: translateX(3px);
}

[data-testid="stRadio"] input {
    accent-color: #a18aff;
}

/* TOP BAR */

.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 8px 0 18px;
    margin-bottom: 24px;
    border-bottom: 1px solid var(--border);
}

.topbar-title {
    font-size: 19px;
    font-weight: 700;
    color: white;
}

.online {
    color: #62d9a4;
    font-size: 11px;
    font-weight: 700;
    white-space: nowrap;
    animation: pulse 2s ease-in-out infinite;
}

/* HERO */

.hero {
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(circle at 90% 10%, #8065d935, transparent 38%),
        linear-gradient(140deg, #171a25, #10121a);
    border: 1px solid #303443;
    border-radius: 20px;
    padding: 34px;
    min-height: 280px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    animation: borderGlow 6s ease-in-out infinite;
}

.hero::after {
    content: "";
    position: absolute;
    width: 180px;
    height: 180px;
    right: -75px;
    bottom: -100px;
    border-radius: 50%;
    background: #8d76ff22;
    filter: blur(30px);
    animation: float 5s ease-in-out infinite;
}

.eyebrow {
    color: var(--purple);
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

.hero-title {
    font-size: clamp(28px, 4vw, 46px);
    line-height: 1.2;
    font-weight: 800;
    margin-top: 18px;
    color: white;
}

.gradient-text {
    background: linear-gradient(90deg, #b29bff, #6bd8e9, #b29bff);
    background-size: 200% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientMove 5s linear infinite;
}

.hero-tagline {
    font-size: 20px;
    font-weight: 700;
    margin-top: 17px;
    color: #e8e8f0;
}

.hero-subtitle {
    color: #aeb6c6;
    font-size: 14px;
    line-height: 1.8;
    margin-top: 14px;
}

.hero-visual {
    background:
        radial-gradient(circle, #7660bc25, transparent 65%),
        #12141d;
    border: 1px solid #303443;
    border-radius: 20px;
    min-height: 280px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    padding: 20px;
    animation: glow 5s ease-in-out infinite;
}

.robot {
    font-size: 100px;
    filter: drop-shadow(0 0 20px #9b83ff65);
    animation: float 4s ease-in-out infinite;
}

.robot-caption {
    color: #b8aaff;
    font-size: 12px;
    margin-top: 15px;
}

/* SECTION HEADINGS */

.section-heading {
    color: white;
    font-size: 19px;
    font-weight: 700;
    margin: 32px 0 16px;
}

/* FEATURE CARDS */

.feature-card {
    background: linear-gradient(145deg, #171a24, #11131a);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 20px;
    min-height: 175px;
    transition: all .3s ease;
}

.feature-card:hover {
    transform: translateY(-6px);
    border-color: #8272bd;
    box-shadow: 0 10px 30px #7660bd20;
}

.feature-icon {
    font-size: 29px;
    margin-bottom: 13px;
}

.feature-title {
    color: white;
    font-size: 15px;
    font-weight: 700;
}

.feature-description {
    color: #9da5b5;
    font-size: 12px;
    line-height: 1.6;
    margin-top: 8px;
}

/* STATUS CARDS */

.status-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 17px;
    min-height: 105px;
    transition: all .25s ease;
}

.status-card:hover {
    border-color: #7967b7;
    transform: translateY(-3px);
}

.status-label {
    color: #9da5b5;
    font-size: 11px;
}

.status-value {
    color: white;
    font-size: 21px;
    font-weight: 800;
    margin: 8px 0;
}

/* ACTIVITY */

.activity-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 19px;
    min-height: 170px;
}

.activity-item {
    color: #b8bfcc;
    padding: 11px 0;
    border-bottom: 1px solid #282d39;
    font-size: 13px;
}

.activity-item:last-child {
    border-bottom: none;
}

/* DEVELOPER SIDEBAR CARD */

.developer-sidebar {
    background: linear-gradient(145deg, #1b1c2b, #11141d);
    border: 1px solid #39364f;
    border-radius: 16px;
    padding: 13px;
    margin-top: 8px;
    animation: glow 5s ease-in-out infinite;
}

.developer-label {
    color: var(--purple);
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-align: center;
    margin-bottom: 10px;
}

/* Sidebar profile photo */
[data-testid="stSidebar"] [data-testid="stImage"] {
    display: flex;
    justify-content: center;
}

[data-testid="stSidebar"] [data-testid="stImage"] img {
    width: 86px !important;
    height: 86px !important;
    object-fit: cover !important;
    border-radius: 50% !important;
    border: 3px solid #a18aff !important;
    box-shadow: 0 0 18px #a18aff55;
    animation: float 4s ease-in-out infinite;
}

/* Developer card button */
[data-testid="stSidebar"] div.stButton > button {
    width: 100%;
    min-height: 75px;
    white-space: pre-line;
    text-align: center;
    background: linear-gradient(145deg, #202236, #151824);
    border: 1px solid #4a4567;
    border-radius: 12px;
    color: white;
    font-size: 12px;
    line-height: 1.7;
    transition: all .3s ease;
}

[data-testid="stSidebar"] div.stButton > button:hover {
    background: linear-gradient(145deg, #302b4d, #1b2030);
    border-color: #a18aff;
    transform: translateY(-3px);
    box-shadow: 0 7px 22px #8d76ff30;
}

/* PROFILE PAGE */

.profile-card {
    background: linear-gradient(145deg, #171a25, #10121a);
    border: 1px solid #303443;
    border-radius: 20px;
    padding: 25px;
    text-align: center;
    animation: borderGlow 6s ease-in-out infinite;
}

.profile-name {
    color: white;
    font-size: 28px;
    font-weight: 800;
    margin-top: 10px;
}

.profile-role {
    color: var(--purple);
    font-size: 13px;
    margin-top: 8px;
    font-weight: 600;
}

.profile-description {
    color: #aeb6c6;
    font-size: 14px;
    line-height: 1.8;
    margin: 15px 0;
}

.profile-tag {
    display: inline-block;
    background: #242638;
    border: 1px solid #3a3e54;
    border-radius: 30px;
    padding: 7px 12px;
    color: #c9c2ff;
    font-size: 11px;
    margin: 4px;
    transition: all .2s ease;
}

.profile-tag:hover {
    border-color: #a18aff;
    transform: translateY(-2px);
}

.profile-link {
    display: inline-block;
    margin-top: 18px;
    padding: 11px 18px;
    background: #242638;
    border: 1px solid #7163b4;
    border-radius: 9px;
    color: #d6ceff !important;
    text-decoration: none !important;
    font-size: 13px;
    font-weight: 600;
    transition: all .25s ease;
}

.profile-link:hover {
    background: #302b49;
    box-shadow: 0 0 18px #a18aff30;
}

/* GENERAL IMAGES */

[data-testid="stImage"] img {
    border-radius: 14px;
}

/* Larger, clearer developer portrait on the About page */
.developer-photo-caption {
    color: #9ba3b3;
    font-size: 12px;
    text-align: center;
    margin-top: 8px;
}

/* BUTTONS */

div.stButton > button {
    background: linear-gradient(110deg, #7660bd, #536d9c);
    color: white;
    border: 1px solid #8978c9;
    border-radius: 9px;
    min-height: 42px;
    font-weight: 600;
    transition: all .2s ease;
}

div.stButton > button:hover {
    background: linear-gradient(110deg, #9077df, #6487bb);
    border-color: #b5a3ff;
    color: white;
    transform: translateY(-2px);
    box-shadow: 0 5px 16px #7660bd33;
}

div.stButton > button:focus {
    color: white;
    border-color: #b5a3ff;
}

/* INPUTS */

.stTextInput input,
.stTextArea textarea,
[data-baseweb="input"] input {
    background: #141722 !important;
    color: white !important;
    border: 1px solid #34394a !important;
    border-radius: 9px !important;
}

[data-baseweb="select"] > div {
    background: #141722;
    border-color: #34394a;
}

[data-testid="stFileUploader"] {
    background: #131620;
    border: 1px dashed #50566c;
    border-radius: 12px;
    padding: 12px;
}

[data-testid="stChatMessage"] {
    background: #12151e;
    border: 1px solid #272c3a;
    border-radius: 12px;
}

/* TABLET */

@media screen and (max-width: 900px) {
    .block-container {
        padding-left: 1.2rem;
        padding-right: 1.2rem;
    }

    .hero {
        padding: 24px;
    }

    .feature-card {
        padding: 16px;
    }
}

/* TABLET LAYOUT */

@media screen and (min-width: 601px) and (max-width: 900px) {
    .block-container {
        padding-left: 1.1rem;
        padding-right: 1.1rem;
    }

    .hero {
        padding: 24px;
    }

    .hero-title {
        font-size: 34px;
    }

    .feature-card {
        padding: 16px;
    }

    [data-testid="stHorizontalBlock"] {
        gap: 0.8rem;
    }
}

/* MOBILE-FIRST LAYOUT */

@media screen and (max-width: 600px) {
    .block-container {
        padding: 0.85rem 0.75rem 1.8rem;
        max-width: 100%;
    }

    [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        align-items: stretch !important;
        gap: 0.85rem !important;
    }

    [data-testid="stHorizontalBlock"] > [data-testid="column"] {
        width: 100% !important;
        min-width: 100% !important;
        flex: 1 1 100% !important;
    }

    .topbar {
        align-items: flex-start;
        flex-wrap: wrap;
        gap: 7px;
        margin-bottom: 18px;
        padding-bottom: 13px;
    }

    .topbar-title {
        font-size: 15px;
    }

    .online {
        font-size: 9px;
    }

    .hero {
        padding: 20px;
        min-height: auto;
        border-radius: 16px;
    }

    .hero-title {
        font-size: clamp(27px, 8vw, 34px);
    }

    .hero-tagline {
        font-size: 17px;
    }

    .hero-subtitle {
        font-size: 13px;
        line-height: 1.65;
    }

    .hero-visual {
        min-height: 165px;
        border-radius: 16px;
    }

    .robot {
        font-size: 68px;
    }

    .section-heading {
        font-size: 17px;
        margin: 23px 0 12px;
    }

    .feature-card {
        min-height: auto;
        padding: 17px;
    }

    .feature-icon {
        font-size: 26px;
        margin-bottom: 8px;
    }

    .feature-title {
        font-size: 14px;
    }

    .feature-description {
        font-size: 12px;
    }

    .status-card {
        min-height: auto;
        padding: 15px;
    }

    .status-value {
        font-size: 19px;
    }

    .activity-card {
        min-height: auto;
        padding: 15px;
    }

    .activity-item {
        font-size: 12px;
        line-height: 1.55;
    }

    .profile-card {
        padding: 17px;
    }

    .profile-name {
        font-size: 23px;
    }

    [data-testid="stSidebar"] {
        min-width: 0;
    }

    [data-testid="stSidebar"] [data-testid="stImage"] img {
        width: 78px !important;
        height: 78px !important;
    }

    div.stButton > button,
    [data-testid="stDownloadButton"] button {
        min-height: 46px;
        width: 100%;
        font-size: 13px;
    }

    .stTextInput input,
    .stTextArea textarea,
    [data-baseweb="input"] input {
        font-size: 16px !important;
    }

    [data-testid="stChatMessage"] {
        padding: 0.7rem;
        border-radius: 10px;
    }

    [data-testid="stFileUploader"] {
        padding: 8px;
    }

    [data-testid="stDialog"] > div {
        width: calc(100vw - 1rem) !important;
        max-width: calc(100vw - 1rem) !important;
    }

    h1 {
        font-size: 1.65rem !important;
    }

    h2 {
        font-size: 1.35rem !important;
    }

    h3 {
        font-size: 1.1rem !important;
    }
}

/* Avoid hover-only movement on touch devices */
@media (hover: none) {
    .feature-card:hover,
    .status-card:hover,
    div.stButton > button:hover {
        transform: none;
    }
}

/* Respect reduced-motion accessibility settings */
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    render_html("""
    <div class="brand">
        <div class="brand-logo">🤖</div>
        <div class="brand-title">
            MULTIMODAL<br>AI ASSISTANT
        </div>
        <div class="brand-subtitle">
            Intelligent AI Workspace
        </div>
    </div>
    """)

    st.divider()
    st.caption("NAVIGATION")

    st.radio(
        "Navigation",
        PAGES,
        key="navigation_radio",
        label_visibility="collapsed",
        on_change=navigate_from_radio
    )

    st.divider()

    render_html("""
    <div class="developer-sidebar">
        <div class="developer-label">✦ DEVELOPED BY</div>
    </div>
    """)

    if PROFILE_IMAGE.exists():
        st.image(str(PROFILE_IMAGE), width=86)
    else:
        st.warning("Profile image not found in assets folder.")

    if st.button(
        "Kamlesh Maruti Patil\nAI Developer & Project Creator\n↗ VIEW ABOUT DEVELOPER",
        key="developer_profile_button",
        use_container_width=True
    ):
        navigate("About Developer")
        st.rerun()


# =====================================================
# TOP BAR
# =====================================================

render_html("""
<div class="topbar">
    <div class="topbar-title">✦ Multimodal AI Assistant</div>
    <div class="online">● SYSTEM ONLINE</div>
</div>
""")


# =====================================================
# HOME
# =====================================================

if st.session_state.nav == "Home":

    left, right = st.columns([1.65, 1])

    with left:
        render_html("""
        <div class="hero">
            <div class="eyebrow">YOUR INTELLIGENT WORKSPACE</div>

            <div class="hero-title">
                Think Smarter.<br>
                <span class="gradient-text">Create with AI.</span>
            </div>

            <div class="hero-tagline">
                Build. Create. Explore.
            </div>

            <div class="hero-subtitle">
                One workspace for conversational AI, image generation,
                document intelligence and intelligent AI agents.
            </div>
        </div>
        """)

    with right:
        render_html("""
        <div class="hero-visual">
            <div class="robot">🤖</div>
            <div class="robot-caption">
                Your AI companion is ready.
            </div>
        </div>
        """)

    render_html("""
    <div class="section-heading">Explore Your AI Tools</div>
    """)

    features = [
        ("💬", "AI Chat", "Chat with your intelligent AI assistant."),
        ("🎨", "Image Generator", "Create visuals from your imagination."),
        ("📄", "PDF Assistant", "Ask questions about your documents."),
        ("🤖", "AI Agent", "Complete tasks using intelligent tools.")
    ]

    columns = st.columns(4)

    for column, feature in zip(columns, features):
        with column:
            render_html(f"""
            <div class="feature-card">
                <div class="feature-icon">{feature[0]}</div>
                <div class="feature-title">{feature[1]}</div>
                <div class="feature-description">{feature[2]}</div>
            </div>
            """)

            st.write("")

            st.button(
                "Open tool →",
                key=f"open_{feature[1]}",
                use_container_width=True,
                on_click=navigate,
                args=(feature[1],)
            )

    render_html("""
    <div class="section-heading">Workspace Overview</div>
    """)

    status = [
        ("AI MODULES", "04", "Available tools"),
        ("DOCUMENTS", "Ready", "PDF question answering"),
        ("AI AGENTS", "Active", "Tool-based assistance"),
        ("WORKSPACE", "Online", "Application status")
    ]

    cols = st.columns(4)

    for col, item in zip(cols, status):
        with col:
            render_html(f"""
            <div class="status-card">
                <div class="status-label">{item[0]}</div>
                <div class="status-value">{item[1]}</div>
                <div class="status-label">{item[2]}</div>
            </div>
            """)

    render_html("""
    <div class="section-heading">Quick Access & Activity</div>
    """)

    quick, recent = st.columns(2)

    with quick:
        render_html("""
        <div class="activity-card">
            <h3>⚡ Quick Access</h3>
            <div class="activity-item">🚀 Explore AI tools</div>
            <div class="activity-item">📚 Ask questions about PDFs</div>
            <div class="activity-item">✨ Generate images with AI</div>
        </div>
        """)

    with recent:
        render_html("""
        <div class="activity-card">
            <h3>✦ Workspace Status</h3>
            <div class="activity-item">🟢 Application initialized</div>
            <div class="activity-item">🟣 AI workspace ready</div>
            <div class="activity-item">🔵 Waiting for your next task</div>
        </div>
        """)


# =====================================================
# AI CHAT
# =====================================================

elif st.session_state.nav == "AI Chat":

    st.title("💬 AI Companion")
    st.caption("Have a conversation with your AI assistant.")

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_prompt = st.chat_input("Message your AI Companion...")

    if user_prompt:

        st.session_state.chat_messages.append({
            "role": "user",
            "content": user_prompt
        })

        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                ai_response = get_ai_response(
                    st.session_state.chat_messages
                )

            st.markdown(ai_response)

        st.session_state.chat_messages.append({
            "role": "assistant",
            "content": ai_response
        })

    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_messages = []
        st.rerun()


# =====================================================
# IMAGE GENERATOR
# =====================================================

elif st.session_state.nav == "Image Generator":

    st.title("🎨 AI Image Generator")
    st.caption("Turn your imagination into images.")

    prompt = st.text_area(
        "Describe the image you want to create",
        placeholder="A futuristic AI robot in a beautiful workspace...",
        max_chars=2048,
        key="image_prompt"
    )

    if st.button(
        "✨ Generate Image",
        use_container_width=True,
        type="primary"
    ):

        if not prompt.strip():
            st.warning("Please describe the image you want to create.")

        else:
            try:
                with st.spinner("Creating your image..."):
                    st.session_state.generated_image = generate_image(prompt)
                    st.session_state.generated_image_prompt = prompt.strip()

                st.success("Your image is ready!")

            except Exception as error:
                st.error(f"Image generation failed: {error}")

    if st.session_state.get("generated_image") is not None:

        st.markdown("### Your Generated Image")

        st.image(
            st.session_state.generated_image,
            caption=st.session_state.get(
                "generated_image_prompt",
                "Generated image"
            ),
            use_container_width=True
        )

        image_buffer = io.BytesIO()

        st.session_state.generated_image.save(
            image_buffer,
            format="PNG"
        )

        st.download_button(
            "⬇️ Download Image",
            data=image_buffer.getvalue(),
            file_name="ai_generated_image.png",
            mime="image/png",
            use_container_width=True
        )


# =====================================================
# PDF ASSISTANT
# =====================================================

elif st.session_state.nav == "PDF Assistant":

    st.title("📄 PDF Assistant")
    st.caption("Upload a PDF and ask questions about its contents.")

    uploaded_file = st.file_uploader(
        "Upload a PDF document",
        type=["pdf"],
        key="pdf_uploader"
    )

    current_pdf_bytes = (
        uploaded_file.getvalue()
        if uploaded_file else None
    )

    current_pdf_hash = (
        hashlib.sha256(current_pdf_bytes).hexdigest()
        if current_pdf_bytes else None
    )

    if uploaded_file is not None:

        st.info(f"Selected document: **{uploaded_file.name}**")

        if (
            st.session_state.get("pdf_file_hash")
            and current_pdf_hash != st.session_state.get("pdf_file_hash")
        ):
            st.warning(
                "This is a new document. Process it before asking questions."
            )

        if st.button(
            "📚 Process PDF",
            type="primary",
            use_container_width=True
        ):

            try:
                with st.spinner("Processing your PDF..."):

                    collection, chunk_count = process_pdf(
                        current_pdf_bytes
                    )

                    st.session_state.pdf_collection = collection
                    st.session_state.pdf_file_hash = current_pdf_hash
                    st.session_state.pdf_file_name = uploaded_file.name
                    st.session_state.pdf_chat_messages = []

                st.success(
                    f"PDF processed successfully! "
                    f"Created {chunk_count} searchable sections."
                )

            except Exception as error:
                st.error(f"PDF processing failed: {error}")

    pdf_is_ready = (
        st.session_state.get("pdf_collection") is not None
        and current_pdf_hash is not None
        and current_pdf_hash == st.session_state.get("pdf_file_hash")
    )

    if pdf_is_ready:

        st.success(
            f"Ready to answer questions about: "
            f"{st.session_state.get('pdf_file_name', 'your PDF')}"
        )

        if "pdf_chat_messages" not in st.session_state:
            st.session_state.pdf_chat_messages = []

        for message in st.session_state.pdf_chat_messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        pdf_question = st.chat_input("Ask a question about your PDF...")

        if pdf_question:

            st.session_state.pdf_chat_messages.append({
                "role": "user",
                "content": pdf_question
            })

            with st.chat_message("user"):
                st.markdown(pdf_question)

            try:
                with st.chat_message("assistant"):

                    with st.spinner("Searching your PDF..."):

                        relevant_context = ask_pdf(
                            st.session_state.pdf_collection,
                            pdf_question
                        )

                        pdf_messages = [
                            {
                                "role": "system",
                                "content": (
                                    "You are a careful PDF question-answering "
                                    "assistant. Answer using only the supplied "
                                    "PDF excerpts. If the excerpts do not contain "
                                    "the answer, say that the information was "
                                    "not found in the uploaded PDF. Do not invent "
                                    "facts. Mention page numbers when available. "
                                    "Be clear and concise."
                                )
                            },
                            {
                                "role": "user",
                                "content": (
                                    f"PDF excerpts:\n\n{relevant_context}\n\n"
                                    f"Question: {pdf_question}"
                                )
                            }
                        ]

                        pdf_answer = get_ai_response(pdf_messages)
                        st.markdown(pdf_answer)

                st.session_state.pdf_chat_messages.append({
                    "role": "assistant",
                    "content": pdf_answer
                })

            except Exception as error:
                st.error(f"Could not answer your question: {error}")

        if st.button("🗑️ Clear PDF Conversation"):
            st.session_state.pdf_chat_messages = []
            st.rerun()

    elif uploaded_file is None:
        st.info("Upload a PDF above to get started.")


# =====================================================
# AI AGENT
# =====================================================

elif st.session_state.nav == "AI Agent":

    st.title("🤖 AI Agent")
    st.caption("Give your AI agent a task and let it use its available tools.")

    st.markdown("### Available Tools")

    tool_col1, tool_col2, tool_col3 = st.columns(3)

    with tool_col1:
        st.markdown("**🧮 Calculator**")
        st.caption("Performs arithmetic calculations.")

    with tool_col2:
        st.markdown("**🕒 Date & Time**")
        st.caption("Checks your computer's local date and time.")

    with tool_col3:
        st.markdown("**🔤 Word Counter**")
        st.caption("Counts words and characters in text.")

    agent_task = st.text_area(
        "What would you like the AI Agent to do?",
        placeholder=(
            "For example: Calculate 245 multiplied by 18, "
            "then explain the result."
        ),
        height=140,
        key="agent_task_input"
    )

    if st.button(
        "🚀 Run Agent",
        use_container_width=True,
        type="primary"
    ):

        if not agent_task.strip():
            st.warning("Please enter a task for your AI Agent.")

        else:
            try:
                with st.spinner("The agent is working..."):
                    st.session_state.agent_result = run_agent(agent_task)

                st.session_state.agent_last_task = agent_task

            except Exception as error:
                st.error(f"AI Agent failed: {error}")

    if st.session_state.get("agent_result"):

        st.markdown("### Agent Response")
        st.markdown(st.session_state.agent_result)

        if st.button("🗑️ Clear Agent Result"):
            st.session_state.pop("agent_result", None)
            st.session_state.pop("agent_last_task", None)
            st.rerun()

    st.caption(
        "The agent only has access to the three tools listed above. "
        "It does not browse the web or perform actions on external accounts."
    )


# =====================================================
# ABOUT DEVELOPER
# =====================================================

elif st.session_state.nav == "About Developer":

    st.title("✦ About the Developer")
    st.caption("The person behind this AI workspace.")

    image_col, details_col = st.columns([1.15, 1.85], gap="large")

    with image_col:

        if PROFILE_IMAGE.exists():
            # Display the original image at a larger size without resizing
            # or compressing the source file.
            st.image(
                str(PROFILE_IMAGE),
                width=420
            )
            st.caption("Developer profile photo")

            if st.button(
                "🔍 View full-size photo",
                key="view_full_profile_photo",
                use_container_width=True
            ):
                show_full_profile_photo()
        else:
            render_html("""
            <div style="
                width:190px;
                height:190px;
                border-radius:50%;
                background:#202334;
                border:3px solid #9580e4;
                display:flex;
                align-items:center;
                justify-content:center;
                font-size:65px;
                margin:auto;
                animation: glow 4s ease-in-out infinite;
            ">👨‍💻</div>
            """)

    with details_col:

        render_html(f"""
        <div class="profile-name">{DEVELOPER}</div>

        <div class="profile-role">
            AI Developer & Project Creator
        </div>

        <div class="profile-description">
            Developer of the Multimodal AI Assistant.
            This project combines conversational AI,
            image generation, document intelligence and
            intelligent AI agent workflows in one workspace.
        </div>

        <div>
            <span class="profile-tag">Python</span>
            <span class="profile-tag">Streamlit</span>
            <span class="profile-tag">Generative AI</span>
            <span class="profile-tag">RAG</span>
            <span class="profile-tag">AI Agents</span>
        </div>

        <a class="profile-link"
           href="{GITHUB_URL}"
           target="_blank"
           rel="noopener noreferrer">
            View GitHub Profile ↗
        </a>
        """)

    render_html("""
    <div class="section-heading">About This Project</div>

    <div class="activity-card">
        <div class="activity-item">
            💬 <b>Conversational AI</b> — Chat with an AI assistant.
        </div>
        <div class="activity-item">
            🎨 <b>Image Generation</b> — Create images from text prompts.
        </div>
        <div class="activity-item">
            📄 <b>Document Intelligence</b> — Ask questions about PDF files.
        </div>
        <div class="activity-item">
            🤖 <b>AI Agents</b> — Use tools to complete supported tasks.
        </div>
    </div>
    """)

    st.caption(
        "Built with curiosity, creativity and a passion for AI."
    )
