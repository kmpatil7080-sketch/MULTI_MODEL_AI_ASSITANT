
import streamlit as st
from services.groq_service import get_ai_response
from services.image_service import generate_image
from rag.pdf_service import process_pdf, ask_pdf
from agents.agent_service import run_agent
import hashlib
# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Multimodal AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

DEVELOPER = "Kamlesh Maruti Patil"

PAGES = [
    "Home",
    "AI Chat",
    "Image Generator",
    "PDF Assistant",
    "AI Agent",
    "About Developer"
]

if "nav" not in st.session_state:
    st.session_state.nav = "Home"


def navigate(page):
    st.session_state.nav = page


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #050507;
    color: #ffffff;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #0b0912;
    border-right: 1px solid #292039;
}

[data-testid="stSidebar"] p {
    color: #c4bdd5;
}

h1, h2, h3 {
    color: #ffffff !important;
}

p {
    color: #bcb5ca;
}

.brand {
    text-align: center;
    padding: 12px 0 25px;
}

.brand-robot {
    font-size: 65px;
    animation: floatRobot 3s ease-in-out infinite;
    filter: drop-shadow(0 0 15px #923cff);
}

.brand-title {
    font-size: 23px;
    font-weight: 800;
    color: #d8b5ff;
}

.brand-subtitle {
    font-size: 12px;
    color: #aaa0bd;
}

@keyframes floatRobot {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-12px); }
}

.topbar {
    padding: 8px 4px 18px;
    border-bottom: 1px solid #21182e;
    margin-bottom: 20px;
}

.topbar-title {
    font-size: 21px;
    font-weight: 800;
    color: white;
}

.online {
    color: #34e6a0;
    font-size: 13px;
}

.hero {
    background:
        radial-gradient(circle at 80% 50%, #38205d 0%, transparent 35%),
        linear-gradient(120deg, #100a1c, #080810 75%);
    border: 1px solid #58318c;
    border-radius: 22px;
    padding: 35px;
    min-height: 280px;
    box-shadow: 0 0 25px #7724a522;
}

.eyebrow {
    color: #c58aff;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}

.hero-title {
    font-size: clamp(28px, 4vw, 44px);
    font-weight: 800;
    line-height: 1.2;
    margin-top: 15px;
}

.gradient-text {
    background: linear-gradient(90deg, #bd78ff, #8a5cff, #e879f9);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-subtitle {
    font-size: 17px;
    color: #c8c0d5;
    margin-top: 12px;
}

.hero-robot {
    text-align: center;
    font-size: 125px;
    animation: floatRobot 3s ease-in-out infinite;
    filter: drop-shadow(0 0 25px #9b42ff);
}

.robot-caption {
    text-align: center;
    color: #d2aaff;
    font-size: 13px;
}

.section-heading {
    font-size: 21px;
    font-weight: 800;
    margin: 28px 0 16px;
}

.feature-card {
    background: linear-gradient(145deg, #171020, #0d0b13);
    border: 1px solid #50316d;
    border-radius: 18px;
    padding: 23px;
    min-height: 185px;
    transition: all 0.3s ease;
}

.feature-card:hover {
    transform: translateY(-6px);
    border-color: #c05cff;
    box-shadow: 0 0 24px #9d35ff44;
}

.feature-icon {
    font-size: 35px;
    margin-bottom: 15px;
}

.feature-title {
    font-size: 18px;
    font-weight: 800;
    color: white;
}

.feature-description {
    font-size: 13px;
    color: #aaa0bd;
    margin-top: 8px;
    line-height: 1.5;
}

.status-card {
    background: #100d17;
    border: 1px solid #382447;
    border-radius: 15px;
    padding: 18px;
    min-height: 105px;
}

.status-title {
    color: #b7a8cc;
    font-size: 13px;
}

.status-value {
    color: white;
    font-size: 22px;
    font-weight: 800;
    margin-top: 8px;
}

.activity-card {
    background: #100d17;
    border: 1px solid #30213e;
    border-radius: 16px;
    padding: 20px;
    min-height: 170px;
}

.activity-item {
    padding: 10px 0;
    border-bottom: 1px solid #282032;
    color: #d4ccdf;
    font-size: 13px;
}

.developer {
    background: #171020;
    border: 1px solid #58318c;
    border-radius: 15px;
    padding: 14px;
    margin-top: 20px;
}

div.stButton > button {
    background: linear-gradient(100deg, #8c32e8, #5725bd);
    color: white;
    border: 1px solid #a75aff;
    border-radius: 12px;
    font-weight: 700;
    min-height: 43px;
    transition: all 0.25s ease;
}

div.stButton > button:hover {
    background: linear-gradient(100deg, #a64cff, #7138e8);
    border-color: #e0aaff;
    box-shadow: 0 0 18px #913cff66;
    transform: translateY(-2px);
    color: white;
}

[data-testid="stRadio"] label {
    color: #ded5ec;
}

hr {
    border-color: #30213e;
}

#MainMenu, footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div class="brand">
        <div class="brand-robot">🤖</div>
        <div class="brand-title">MULTIMODAL<br>AI ASSISTANT</div>
        <div class="brand-subtitle">Smarter • Creative • Powerful</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.caption("MAIN NAVIGATION")

    st.radio(
        "Navigation",
        PAGES,
        key="nav",
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("""
    <div class="developer">
        <div style="color:#bd8aff;font-size:11px;">
            DEVELOPED BY
        </div>
        <div style="color:white;font-weight:700;margin-top:8px;">
            Kamlesh Maruti Patil
        </div>
        <div style="color:#aaa0bd;font-size:12px;">
            AI Developer
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# TOP BAR
# ==========================================

st.markdown("""
<div class="topbar">
    <span class="topbar-title">✺ Multimodal AI Assistant</span>
    <span style="float:right" class="online">● Online</span>
</div>
""", unsafe_allow_html=True)


# ==========================================
# HOME PAGE
# ==========================================

if st.session_state.nav == "Home":

    left, right = st.columns([1.65, 1])

    with left:
        st.markdown("""
        <div class="hero">
            <div class="eyebrow">✦ NEXT-GEN AI WORKSPACE</div>
            <div class="hero-title">
                Welcome to<br>
                <span class="gradient-text">
                    Multimodal AI Assistant
                </span>
            </div>
            <div style="font-size:23px;font-weight:700;margin-top:12px;">
                Build. Create. Explore.
            </div>
            <div class="hero-subtitle">
                Your intelligent workspace for conversational AI,
                image generation, document intelligence and AI agents.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="hero" style="text-align:center;">
            <div class="hero-robot">🤖</div>
            <div class="robot-caption">
                Your AI companion is ready!
            </div>
        </div>
        """, unsafe_allow_html=True)

    # FEATURE CARDS IN MIDDLE

    st.markdown(
        '<div class="section-heading">✦ Explore Your AI Tools</div>',
        unsafe_allow_html=True
    )

    features = [
        ("💬", "AI Chat", "Chat with your intelligent AI assistant."),
        ("🎨", "Image Generator", "Create stunning images from text."),
        ("📄", "PDF Assistant", "Upload and ask questions about PDFs."),
        ("🤖", "AI Agent", "Automate tasks using intelligent tools.")
    ]

    columns = st.columns(4)

    for column, feature in zip(columns, features):

        with column:

            st.markdown(f"""
            <div class="feature-card">
                <div class="feature-icon">{feature[0]}</div>
                <div class="feature-title">{feature[1]}</div>
                <div class="feature-description">
                    {feature[2]}
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.write("")

            st.button(
                "Open →",
                key=f"open_{feature[1]}",
                use_container_width=True,
                on_click=navigate,
                args=(feature[1],)
            )

    # STATUS CARDS

    st.markdown(
        '<div class="section-heading">Workspace Overview</div>',
        unsafe_allow_html=True
    )

    status = [
        ("AI MODULES", "04", "Core capabilities"),
        ("DOCUMENTS", "Enabled", "PDF Q&A available"),
        ("AI AGENTS", "Ready", "Integration pending"),
        ("WORKSPACE", "Active", "Local application")
    ]

    cols = st.columns(4)

    for col, item in zip(cols, status):
        with col:
            st.markdown(f"""
            <div class="status-card">
                <div class="status-title">{item[0]}</div>
                <div class="status-value">{item[1]}</div>
                <div class="status-title">{item[2]}</div>
            </div>
            """, unsafe_allow_html=True)

    # BOTTOM SECTION

    st.markdown(
        '<div class="section-heading">Quick Access & Recent Activity</div>',
        unsafe_allow_html=True
    )

    quick, recent = st.columns(2)

    with quick:
        st.markdown("""
        <div class="activity-card">
            <h3>⚡ Quick Access</h3>
            <div class="activity-item">🚀 Explore AI tools</div>
            <div class="activity-item">📚 Build your knowledge assistant</div>
            <div class="activity-item">✨ Create with AI</div>
        </div>
        """, unsafe_allow_html=True)

    with recent:
        st.markdown("""
        <div class="activity-card">
            <h3>✦ Recent Activity</h3>
            <div class="activity-item">
                🟢 Application initialized
            </div>
            <div class="activity-item">
                🟣 AI workspace ready
            </div>
            <div class="activity-item">
                🔵 Waiting for your next task
            </div>
        </div>
        """, unsafe_allow_html=True)



# ==========================================
# AI CHAT
# ==========================================

elif st.session_state.nav == "AI Chat":

    st.title("💬 AI Companion")
    st.caption("Your friendly AI assistant — remembers the conversation while this session is open")

    # Store the conversation during the current Streamlit session
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Display the conversation so far
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Accept a new message
    user_prompt = st.chat_input("Message your AI Companion...")

    if user_prompt:
        st.session_state.chat_messages.append({
            "role": "user",
            "content": user_prompt
        })

        with st.chat_message("user"):
            st.markdown(user_prompt)

        # Send the full conversation to Groq so the model has context
        with st.chat_message("assistant"):
            with st.spinner("Your AI Companion is thinking..."):
                ai_response = get_ai_response(st.session_state.chat_messages)

            st.markdown(ai_response)

        st.session_state.chat_messages.append({
            "role": "assistant",
            "content": ai_response
        })

    # Clear the conversation
    if st.button("🗑️ Clear Chat", use_container_width=False):
        st.session_state.chat_messages = []
        st.rerun()


# ==========================================
# IMAGE GENERATOR
# ==========================================

elif st.session_state.nav == "Image Generator":

    st.title("🎨 AI Image Generator")
    st.caption("Turn your imagination into visuals with Cloudflare Workers AI")

    prompt = st.text_area(
        "Describe the image you want to create",
        placeholder="A friendly cartoon AI robot in a futuristic purple workspace...",
        max_chars=2048,
        key="image_prompt"
    )

    generate_clicked = st.button(
        "✨ Generate Image",
        use_container_width=True,
        type="primary"
    )

    if generate_clicked:
        if not prompt.strip():
            st.warning("Please describe the image you want to create.")
        else:
            try:
                with st.spinner("Creating your image... This may take a little while."):
                    st.session_state.generated_image = generate_image(prompt)
                    st.session_state.generated_image_prompt = prompt.strip()
                st.success("Your image is ready!")
            except Exception as error:
                st.error(f"Image generation failed: {error}")

    if st.session_state.get("generated_image") is not None:
        st.markdown("### Your generated image")
        st.image(
            st.session_state.generated_image,
            caption=st.session_state.get("generated_image_prompt", "Generated image"),
            use_container_width=True
        )

        image_buffer = __import__("io").BytesIO()
        st.session_state.generated_image.save(image_buffer, format="PNG")
        st.download_button(
            label="⬇️ Download Image",
            data=image_buffer.getvalue(),
            file_name="ai_generated_image.png",
            mime="image/png",
            use_container_width=True
        )


# ==========================================
# PDF ASSISTANT
# ==========================================

elif st.session_state.nav == "PDF Assistant":

    st.title("📄 PDF Assistant")
    st.caption("Upload a document, then ask questions about its contents")

    uploaded_file = st.file_uploader(
        "Upload a PDF document",
        type=["pdf"],
        key="pdf_uploader"
    )

    current_pdf_bytes = uploaded_file.getvalue() if uploaded_file else None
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
            st.warning("This is a new document. Process it before asking questions.")

        if st.button("📚 Process PDF", type="primary", use_container_width=True):
            try:
                with st.spinner("Reading your PDF and preparing searchable content... This may take a few minutes the first time."):
                    collection, chunk_count = process_pdf(current_pdf_bytes)
                    st.session_state.pdf_collection = collection
                    st.session_state.pdf_file_hash = current_pdf_hash
                    st.session_state.pdf_file_name = uploaded_file.name
                    st.session_state.pdf_chat_messages = []
                st.success(
                    f"PDF processed successfully! Created {chunk_count} searchable sections."
                )
            except Exception as error:
                st.error(f"PDF processing failed: {error}")

    pdf_is_ready = (
        st.session_state.get("pdf_collection") is not None
        and current_pdf_hash is not None
        and current_pdf_hash == st.session_state.get("pdf_file_hash")
    )

    if pdf_is_ready:
        st.success(f"Ready to answer questions about: {st.session_state.get('pdf_file_name', 'your PDF')}")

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
                    with st.spinner("Searching the PDF and preparing an answer..."):
                        relevant_context = ask_pdf(
                            st.session_state.pdf_collection,
                            pdf_question
                        )

                        pdf_messages = [
                            {
                                "role": "system",
                                "content": (
                                    "You are a careful PDF question-answering assistant. "
                                    "Answer using only the supplied PDF excerpts. "
                                    "If the excerpts do not contain the answer, say that "
                                    "the information was not found in the uploaded PDF. "
                                    "Do not invent facts. Mention page numbers when they "
                                    "are available in the excerpts. Be clear and concise."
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

        if st.button("🗑️ Clear PDF conversation"):
            st.session_state.pdf_chat_messages = []
            st.rerun()

    elif uploaded_file is None:
        st.info("Upload a PDF above to get started.")


# ==========================================
# AI AGENT
# ==========================================

elif st.session_state.nav == "AI Agent":

    st.title("🤖 AI Agent")
    st.caption("Give your agent a task. It can choose and run approved tools.")

    st.markdown("### Available tools")
    tool_col1, tool_col2, tool_col3 = st.columns(3)
    with tool_col1:
        st.markdown("**🧮 Calculator**\n\nPerforms arithmetic calculations.")
    with tool_col2:
        st.markdown("**🕒 Date & time**\n\nChecks your computer's local date and time.")
    with tool_col3:
        st.markdown("**🔤 Word counter**\n\nCounts words and characters in text.")

    agent_task = st.text_area(
        "What would you like the AI Agent to do?",
        placeholder=(
            "For example: Calculate 245 multiplied by 18, then explain the result. "
            "Or: Count the words in this paragraph: ..."
        ),
        height=140,
        key="agent_task_input"
    )

    if st.button("🚀 Run Agent", use_container_width=True, type="primary"):
        if not agent_task.strip():
            st.warning("Please enter a task for your AI Agent.")
        else:
            try:
                with st.spinner("The agent is thinking and using tools if needed..."):
                    st.session_state.agent_result = run_agent(agent_task)
                st.session_state.agent_last_task = agent_task
            except Exception as error:
                st.error(f"AI Agent failed: {error}")

    if st.session_state.get("agent_result"):
        st.markdown("### Agent response")
        st.markdown(st.session_state.agent_result)

        if st.button("🗑️ Clear Agent Result"):
            st.session_state.pop("agent_result", None)
            st.session_state.pop("agent_last_task", None)
            st.rerun()

    st.caption("The agent only has access to the three tools listed above. It does not browse the web or perform actions on external accounts.")


# ==========================================
# ABOUT DEVELOPER
# ==========================================

elif st.session_state.nav == "About Developer":

    st.title("About the Developer")

    st.markdown(f"""
    <div class="hero">
        <div class="eyebrow">PROJECT DEVELOPER</div>
        <h1>{DEVELOPER}</h1>
        <p>
            Developer of the Multimodal AI Assistant.
            This project combines conversational AI,
            image generation, document intelligence
            and intelligent AI agent workflows.
        </p>
    </div>
    """, unsafe_allow_html=True)
