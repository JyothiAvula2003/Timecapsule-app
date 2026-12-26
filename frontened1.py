import streamlit as st
import requests
import html
import random
import textwrap
from datetime import date, datetime

# ---------------- CONFIGURATION ----------------

API_URL = "http://127.0.0.1:8001"

st.set_page_config(
    page_title="TimeCapsule | My Little Time Garden",
    page_icon="💌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

.stApp {
    background: linear-gradient(135deg,#fff5f8,#f8f0ff,#fff8f0);
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

.main-title {
    font-family: 'Playfair Display', serif;
    font-size: 58px;
    font-weight: 700;
    text-align: center;
    color: #b83280;
    margin-bottom: 0;
}

.subtitle {
    text-align: center;
    color: #96718e;
    font-size: 17px;
    margin-bottom: 25px;
}

.hero {
    background: linear-gradient(120deg,#fbcfe8,#e9d5ff,#fce7f3);
    padding: 35px;
    border-radius: 25px;
    text-align: center;
    box-shadow: 0 10px 30px rgba(190,24,93,0.10);
    margin: 20px 0;
}

.hero h2 {
    color: #9d174d;
    font-family: 'Playfair Display', serif;
    font-size: 32px;
}

.hero p {
    color: #831843;
    font-size: 16px;
}

.section-heading {
    color: #9d174d;
    font-family: 'Playfair Display', serif;
    font-size: 27px;
    font-weight: 600;
    margin-top: 15px;
}

.metric-card {
    background: rgba(255,255,255,0.85);
    border: 1px solid #fbcfe8;
    border-radius: 18px;
    padding: 20px;
    text-align: center;
    box-shadow: 0 5px 15px rgba(190,24,93,0.06);
}

.metric-card h2 {
    color: #be185d;
    font-size: 30px;
    margin: 5px;
}

.metric-card p {
    color: #96718e;
    font-size: 14px;
}

.memory-card {
    background: rgba(255,255,255,0.94);
    border: 1px solid #fbcfe8;
    border-radius: 20px;
    padding: 23px;
    margin: 8px 0 12px 0;
    box-shadow: 0 6px 20px rgba(190,24,93,0.07);
    animation: appear 0.7s ease;
}

.memory-title {
    color: #be185d;
    font-family: 'Playfair Display', serif;
    font-size: 23px;
    font-weight: bold;
}

.memory-info {
    color: #96718e;
    font-size: 14px;
}

.quote-card {
    background: #fff;
    border-left: 5px solid #e879b9;
    padding: 22px;
    border-radius: 15px;
    color: #9d174d;
    font-size: 17px;
    box-shadow: 0 4px 15px rgba(190,24,93,0.06);
}

.feature-card {
    background: rgba(255,255,255,0.85);
    padding: 24px;
    border-radius: 20px;
    border: 1px solid #fbcfe8;
    min-height: 150px;
    margin-bottom: 15px;
}

.feature-card h3 {
    color: #be185d;
    font-family: 'Playfair Display', serif;
}

.feature-card p {
    color: #96718e;
}

.footer {
    text-align: center;
    color: #b83280;
    padding: 30px 5px;
    font-size: 14px;
}

.stButton > button {
    background: linear-gradient(100deg,#ec4899,#c084fc);
    color: white;
    border: none;
    border-radius: 13px;
    font-weight: 600;
    padding: 10px 18px;
    transition: 0.3s;
}

.stButton > button:hover {
    background: linear-gradient(100deg,#be185d,#9333ea);
    color: white;
    transform: translateY(-2px);
}

.stTextInput input,
.stTextArea textarea {
    border-radius: 12px;
    border: 1px solid #fbcfe8;
    background: #fffafd;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#fce7f3,#f3e8ff);
}

.stProgress > div > div > div {
    background: #ec4899;
}

@keyframes appear {
    from {opacity: 0; transform: translateY(18px);}
    to {opacity: 1; transform: translateY(0);}
}

@keyframes float {
    0%,100% {transform: translateY(0);}
    50% {transform: translateY(-9px);}
}

.floating {
    display: inline-block;
    animation: float 3s ease-in-out infinite;
}
</style>
""", unsafe_allow_html=True)


# ---------------- QUOTES AND PROMPTS ----------------

quotes = [
    "One day, you will look back and smile at how far you have come. 💗",
    "Your dreams are worth every little effort. 🌷",
    "Dear future me, never forget how much you have grown. ✨",
    "Beautiful things take time. Keep believing in yourself. 🦋",
    "Today is the beginning of another beautiful chapter. 💌",
    "Keep your heart full of dreams and your mind full of hope. 🌸",
    "Small steps every day create beautiful journeys. 💕"
]

prompts = [
    "What is one thing you are grateful for today?",
    "What is your biggest dream right now?",
    "What advice would you give your future self?",
    "Describe your happiest memory.",
    "What new skill do you want to learn?",
    "Where do you imagine yourself in five years?",
    "What is something you want to achieve this year?",
    "Write about a person who inspires you."
]

daily_quote = random.Random(date.today().toordinal()).choice(quotes)


# ---------------- API FUNCTIONS ----------------

def get_data(endpoint):

    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            timeout=5
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.ConnectionError:
        st.error("💔 FastAPI is not running. Start your backend first.")

    except requests.exceptions.Timeout:
        st.error("The backend is taking too long to respond.")

    except requests.exceptions.RequestException as e:
        st.error(f"Backend error: {e}")

    return None


def post_data(endpoint, data):

    try:
        response = requests.post(
            f"{API_URL}{endpoint}",
            json=data,
            timeout=5
        )
        return response

    except requests.exceptions.RequestException as e:
        st.error(f"Could not save your letter: {e}")
        return None


def delete_letter(letter_id):

    try:
        response = requests.delete(
            f"{API_URL}/letters/{letter_id}",
            timeout=5
        )

        if response.status_code == 200:
            st.success("Letter deleted successfully! 💗")
            st.rerun()
        else:
            st.error(response.text)

    except requests.exceptions.RequestException as e:
        st.error(f"Delete failed: {e}")



def open_letter(letter_id):
    try:
        response = requests.get(
            f"{API_URL}/letters/{letter_id}",
            timeout=5
        )

        if response.status_code == 200:
            opened = response.json()

            st.balloons()

            st.markdown("""
                <div class="hero">
                    <div style="font-size:55px;">💌</div>
                    <h2>Dear Future Me...</h2>
                    <p>A little message from your past self.</p>
                </div>
            """, unsafe_allow_html=True)

            with st.container():
                st.markdown(
                    f"## 💗 {opened['title']}"
                )

                st.markdown("---")

                st.markdown(
                    opened["message"]
                )

                st.markdown("---")

                st.caption(
                    f"🌷 Written on: {opened['created_date']}"
                )

        else:
            st.error(response.text)

    except requests.exceptions.RequestException as e:
        st.error(f"Could not open letter: {e}")

    
# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">💌 TimeCapsule</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">A little garden of memories, dreams and letters 🌷</div>',
    unsafe_allow_html=True
)

# ---------------- SIDEBAR ----------------

st.sidebar.markdown(
    "<h1 style='color:#be185d;text-align:center;'>🌸 TimeCapsule</h1>",
    unsafe_allow_html=True
)

st.sidebar.markdown(
    "<p style='text-align:center;color:#96718e;'>Your little time garden</p>",
    unsafe_allow_html=True
)

st.sidebar.divider()

page = st.sidebar.radio(
    "✨ Explore your space",
    [
        "🏡 Home",
        "✍️ Write a Letter",
        "💌 My Letters",
        "🗓️ Memory Calendar",
        "✨ Daily Inspiration",
        "🌱 My Journey",
        "ℹ️ About TimeCapsule"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("""
<div style="text-align:center;padding:15px;color:#9d174d;">
    <div style="font-size:38px;">🦋</div>
    <b>Little reminder</b>
    <p>Be proud of the person you are becoming.</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.caption("Made with 💗 for your future self")


# ---------------- GET DATA ----------------

stats = get_data("/stats")
letters = get_data("/letters")


# ---------------- HOME PAGE ----------------

if page == "🏡 Home":

    st.markdown("""
    <div class="hero">
        <div class="floating" style="font-size:55px;">💌</div>
        <h2>Dear Future Me...</h2>
        <p>
            Every letter is a little piece of today,<br>
            waiting to become a beautiful memory tomorrow.
        </p>
        <p><b>Write today. Open tomorrow. Remember forever. 💗</b></p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">🌷 Welcome to Your Little Garden</div>',
        unsafe_allow_html=True
    )

    st.write(
        "A special place where today's thoughts become tomorrow's memories."
    )

    if stats is not None:

        col1, col2, col3 = st.columns(3)

        metrics = [
            ("💌", stats["total_letters"], "Total Letters"),
            ("🔒", stats["locked_letters"], "Sealed Letters"),
            ("💖", stats["unlocked_letters"], "Unlocked Letters")
        ]

        for col, item in zip([col1, col2, col3], metrics):
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <div style="font-size:28px;">{item[0]}</div>
                    <h2>{item[1]}</h2>
                    <p>{item[2]}</p>
                </div>
                """, unsafe_allow_html=True)

    st.write("")

    st.markdown(f"""
    <div class="quote-card">
        <b>✨ Today's little inspiration</b><br><br>
        "{daily_quote}"
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">🎀 Explore Your Memories</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="feature-card">
            <div style="font-size:35px;">🌸</div>
            <h3>Your Dreams</h3>
            <p>Save all the beautiful things you wish to achieve.</p>
        </div>
        <div class="feature-card">
            <div style="font-size:35px;">💗</div>
            <h3>Your Memories</h3>
            <p>Keep the moments you never want to forget.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
            <div style="font-size:35px;">🦋</div>
            <h3>Your Feelings</h3>
            <p>Write down what is in your heart today.</p>
        </div>
        <div class="feature-card">
            <div style="font-size:35px;">✨</div>
            <h3>Your Future Goals</h3>
            <p>Send a little reminder to your future self.</p>
        </div>
        """, unsafe_allow_html=True)

    st.info("💌 Tip: Schedule a letter for your next birthday or New Year!")


# ---------------- WRITE LETTER PAGE ----------------

elif page == "✍️ Write a Letter":

    st.markdown(
        '<div class="section-heading">💌 Write Your Heart Out</div>',
        unsafe_allow_html=True
    )

    st.write("Write your thoughts and send a little message to your future self. 🌷")

    with st.container(border=True):

        st.markdown("### 🎀 Your New Letter")

        with st.form("letter_form", clear_on_submit=True):

            title = st.text_input(
                "Give your letter a beautiful title",
                placeholder="Example: Dear Future Me..."
            )

            message = st.text_area(
                "Write your message",
                placeholder="Dear Future Me,\n\nI hope you are happy and doing well...",
                height=250
            )

            open_date = st.date_input(
                "📅 Choose the day to open this letter",
                value=date.today(),
                min_value=date.today()
            )

            st.caption("Your letter will remain sealed until the chosen date.")

            submitted = st.form_submit_button("💗 Seal My Letter")

            if submitted:

                if not title.strip():
                    st.warning("Please enter a letter title.")

                elif not message.strip():
                    st.warning("Please write your letter.")

                else:

                    letter = {
                        "title": title.strip(),
                        "message": message.strip(),
                        "open_date": str(open_date)
                    }

                    response = post_data("/letters", letter)

                    if response is not None:

                        if response.status_code in [200, 201]:
                            st.success("Your letter is sealed! 💌")
                            st.balloons()
                        else:
                            st.error(f"Could not save letter: {response.text}")


# ---------------- MY LETTERS PAGE ----------------

elif page == "💌 My Letters":

    st.markdown(
        '<div class="section-heading">💌 Your Little Collection</div>',
        unsafe_allow_html=True
    )

    st.write("Every envelope holds a little piece of you. 🌸")

    if letters is not None:

        if len(letters) == 0:
            st.info("Your time garden is waiting for its first letter! 🌷")

        else:

            locked_letters = [
                letter for letter in letters
                if letter["status"] == "Locked"
            ]

            unlocked_letters = [
                letter for letter in letters
                if letter["status"] == "Unlocked"
            ]

            tab1, tab2 = st.tabs([
                f"🔒 Sealed ({len(locked_letters)})",
                f"💖 Ready to Open ({len(unlocked_letters)})"
            ])

            with tab1:

                if not locked_letters:
                    st.info("No sealed letters right now. 💗")

                for letter in locked_letters:

                    safe_title = html.escape(letter["title"])

                    st.markdown(f"""
                    <div class="memory-card">
                        <div style="font-size:38px;">💌</div>
                        <div class="memory-title">{safe_title}</div>
                        <p class="memory-info">
                            📅 Opening date: {letter['open_date']}
                        </p>
                        <p style="color:#be185d;font-weight:bold;">
                            🔒 {letter['days_left']} days until your letter opens
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                    if st.button(
                        "🗑️ Delete Letter",
                        key=f"delete_locked_{letter['id']}"
                    ):
                        delete_letter(letter["id"])

            with tab2:

                if not unlocked_letters:
                    st.info("Your future letters are waiting for their special day. 🦋")

                for letter in unlocked_letters:

                    safe_title = html.escape(letter["title"])

                    st.markdown(f"""
                    <div class="memory-card">
                        <div style="font-size:38px;">💗</div>
                        <div class="memory-title">{safe_title}</div>
                        <p class="memory-info">
                            📅 Opening date: {letter['open_date']}
                        </p>
                        <p style="color:#16a34a;font-weight:bold;">
                            ✨ Ready to open!
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                    col1, col2 = st.columns(2)

                    with col1:
                        if st.button(
                            "💌 Open My Letter",
                            key=f"open_{letter['id']}"
                        ):
                            open_letter(letter["id"])

                    with col2:
                        if st.button(
                            "🗑️ Delete Letter",
                            key=f"delete_open_{letter['id']}"
                        ):
                            delete_letter(letter["id"])


# ---------------- MEMORY CALENDAR ----------------

elif page == "🗓️ Memory Calendar":

    st.markdown(
        '<div class="section-heading">🗓️ Your Memory Calendar</div>',
        unsafe_allow_html=True
    )

    st.write("Choose a date and discover which letters are waiting for you. 💗")

    selected_date = st.date_input(
        "Select a date",
        value=date.today()
    )

    if letters is not None:

        matching_letters = [
            letter for letter in letters
            if letter["open_date"] == str(selected_date)
        ]

        st.markdown(
            f"### 🌸 Letters scheduled for {selected_date.strftime('%d %B %Y')}"
        )

        if matching_letters:

            for letter in matching_letters:

                safe_title = html.escape(letter["title"])

                st.markdown(f"""
                <div class="memory-card">
                    <div style="font-size:35px;">💌</div>
                    <div class="memory-title">{safe_title}</div>
                    <p class="memory-info">
                        Status: {html.escape(letter['status'])}
                    </p>
                </div>
                """, unsafe_allow_html=True)

                if letter["status"] == "Unlocked":
                    if st.button(
                        "Open This Memory",
                        key=f"calendar_open_{letter['id']}"
                    ):
                        open_letter(letter["id"])

        else:
            st.info("No letters scheduled for this date. 🌷")

        st.divider()

        st.markdown("### 📅 All Upcoming Memories")

        upcoming = sorted(
            [
                letter for letter in letters
                if letter["status"] == "Locked"
            ],
            key=lambda x: x["open_date"]
        )

        if upcoming:

            for letter in upcoming:

                st.markdown(f"""
                <div class="memory-card">
                    <b>💌 {html.escape(letter['title'])}</b>
                    <p class="memory-info">
                        Opening date: {letter['open_date']}
                    </p>
                    <p style="color:#be185d;">
                        🔒 {letter['days_left']} days remaining
                    </p>
                </div>
                """, unsafe_allow_html=True)

        else:
            st.success("You have no upcoming sealed letters!")


# ---------------- DAILY INSPIRATION ----------------

elif page == "✨ Daily Inspiration":

    st.markdown(
        '<div class="section-heading">✨ A Little Inspiration for You</div>',
        unsafe_allow_html=True
    )

    st.write("Take a moment for yourself. Read, reflect and write. 🌸")

    st.markdown(f"""
    <div class="hero">
        <div style="font-size:50px;">🦋</div>
        <h2>Today's Quote</h2>
        <p style="font-size:19px;">"{daily_quote}"</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🌷 Need an idea for your next letter?")

    if "current_prompt" not in st.session_state:
        st.session_state.current_prompt = random.choice(prompts)

    st.markdown(f"""
    <div class="quote-card">
        <b>💭 Your writing prompt</b><br><br>
        {st.session_state.current_prompt}
    </div>
    """, unsafe_allow_html=True)

    if st.button("🔄 Give Me Another Idea"):
        st.session_state.current_prompt = random.choice(prompts)
        st.rerun()

    st.divider()

    st.markdown("### 💗 Little Things to Remember")

    reminders = [
        "Celebrate your small achievements.",
        "Be patient with your journey.",
        "Your dreams deserve attention.",
        "Every new day is a fresh beginning.",
        "Keep learning and growing."
    ]

    for reminder in reminders:
        st.markdown(f"- 🌸 {reminder}")


# ---------------- MY JOURNEY ----------------

elif page == "🌱 My Journey":

    st.markdown(
        '<div class="section-heading">🌱 Look How Far You Have Come!</div>',
        unsafe_allow_html=True
    )

    st.write("Every letter is another chapter in your journey. 💗")

    if stats is not None:

        total = stats["total_letters"]
        locked = stats["locked_letters"]
        unlocked = stats["unlocked_letters"]

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("💌 Total Letters", total)

        with col2:
            st.metric("🔒 Sealed Letters", locked)

        with col3:
            st.metric("💖 Opened Letters", unlocked)

        st.divider()

        st.markdown("### 📊 Your Letter Progress")

        if total > 0:
            progress = unlocked / total
            st.progress(progress)
            st.write(f"{progress * 100:.0f}% of your letters have been opened.")
        else:
            st.info("Write your first letter to begin your journey! 🌷")

        st.markdown("### 🏆 Your Little Milestones")

        milestones = [
            (1, "🌱 First Letter", "You started your TimeCapsule journey."),
            (5, "🌸 Memory Collector", "You have written five letters."),
            (10, "🦋 Dream Keeper", "You have written ten letters."),
            (25, "💎 Memory Master", "You have written twenty-five letters.")
        ]

        for target, name, description in milestones:

            if total >= target:
                st.success(f"🏆 {name} — {description}")
            else:
                st.info(
                    f"🔒 {name} — Write {target - total} more letter(s) to unlock."
                )

    if letters is not None and len(letters) > 0:

        st.divider()
        st.markdown("### 📅 Your Recent Letters")

        recent_letters = sorted(
            letters,
            key=lambda x: x["created_date"],
            reverse=True
        )

        for letter in recent_letters[:5]:

            st.markdown(f"""
            <div class="memory-card">
                💌 <b>{html.escape(letter['title'])}</b>
                <p class="memory-info">
                    Created: {letter['created_date']}
                </p>
            </div>
            """, unsafe_allow_html=True)


# ---------------- ABOUT PAGE ----------------

elif page == "ℹ️ About TimeCapsule":

    st.markdown(
        '<div class="section-heading">🌷 About TimeCapsule</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="hero">
        <div style="font-size:65px;">💌</div>
        <h2>Your Little Time Garden</h2>
        <p>
            TimeCapsule is a place where you can write letters
            to your future self and open them on a special day.
        </p>
        <p><b>Write today. Open tomorrow. Remember forever. 💗</b></p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### ✨ What can you do here?")

    features = [
        ("✍️", "Write Letters", "Write personal messages for your future self."),
        ("🔒", "Seal Memories", "Choose a future date to open your letters."),
        ("💌", "Open Letters", "Read your messages when their opening date arrives."),
        ("🗓️", "Memory Calendar", "Explore your scheduled memories by date."),
        ("✨", "Daily Inspiration", "Find quotes and ideas for your next letter."),
        ("🌱", "Track Your Journey", "Celebrate your writing milestones.")
    ]

    for emoji, title, description in features:

        st.markdown(f"""
        <div class="memory-card">
            <h3 style="color:#be185d;">{emoji} {title}</h3>
            <p class="memory-info">{description}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### 🛠️ Technologies Used")

    tech1, tech2, tech3 = st.columns(3)

    with tech1:
        st.markdown("""
        <div class="feature-card">
            <h3>🐍 Python</h3>
            <p>Application programming</p>
        </div>
        """, unsafe_allow_html=True)

    with tech2:
        st.markdown("""
        <div class="feature-card">
            <h3>⚡ FastAPI</h3>
            <p>Backend and API</p>
        </div>
        """, unsafe_allow_html=True)

    with tech3:
        st.markdown("""
        <div class="feature-card">
            <h3>🌸 Streamlit</h3>
            <p>Interactive frontend</p>
        </div>
        """, unsafe_allow_html=True)

    st.info("💗 Thank you for visiting your little TimeCapsule garden!")


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    <div style="font-size:30px;">🌷 💌 🦋</div>
    <b>Made with love for your future self.</b>
    <br>
    Every letter tells a story. Every day creates a memory.
    <br><br>
    TimeCapsule © 2026
</div>
""", unsafe_allow_html=True)
