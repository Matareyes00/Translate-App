import streamlit as st
import assemblyai as aai
import requests
import tempfile
import os
from datetime import datetime
import json

# Try to import deep-translator (free and no conflicts)
try:
    from deep_translator import GoogleTranslator
    TRANSLATE_AVAILABLE = True
except ImportError:
    TRANSLATE_AVAILABLE = False
 
# Page configuration
st.set_page_config(
   page_title="Leans Translate Tool",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modern Dark Theme CSS
st.markdown("""
<style>
    /* Dark theme for main app */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        color: #f0f0f0;
    }
    
    /* Hide Streamlit header and menu */
    header[data-testid="stHeader"] {
        background-color: transparent !important;
        display: none !important;
    }
    
    .main .block-container {
        padding-top: 2rem !important;
    }
    
    /* Remove white space at top */
    .main > div:first-child {
        padding-top: 0 !important;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
        backdrop-filter: blur(10px);
    }
    
    .main-header h1 {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .main-header p {
        font-size: 1.1rem;
        opacity: 0.95;
    }
    
    /* Result cards with dark theme */
    .result-card {
        background: rgba(40, 44, 70, 0.95);
        padding: 1.5rem;
        border-radius: 15px;
        border: 1px solid rgba(102, 126, 234, 0.5);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
        margin-bottom: 1rem;
        backdrop-filter: blur(10px);
    }
    
    .result-card h4 {
        color: #667eea;
        margin-bottom: 1rem;
        font-weight: 600;
    }
    
    /* Confidence indicators */
    .confidence-high { 
        color: #4ade80; 
        font-weight: bold;
        text-shadow: 0 0 10px rgba(74, 222, 128, 0.5);
    }
    .confidence-medium { 
        color: #fbbf24; 
        font-weight: bold;
        text-shadow: 0 0 10px rgba(251, 191, 36, 0.5);
    }
    .confidence-low { 
        color: #f87171; 
        font-weight: bold;
        text-shadow: 0 0 10px rgba(248, 113, 113, 0.5);
    }
    
    /* Input fields dark theme */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background-color: rgba(40, 44, 70, 0.9) !important;
        color: #ffffff !important;
        border: 1px solid rgba(102, 126, 234, 0.5) !important;
        border-radius: 10px;
        padding: 0.75rem;
        font-weight: 500;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
    }
    
    /* Buttons styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        box-shadow: 0 4px 16px rgba(102, 126, 234, 0.4);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }
    
    /* Selectbox dark theme */
    .stSelectbox > div > div {
        background-color: rgba(40, 44, 70, 0.9) !important;
        border: 1px solid rgba(102, 126, 234, 0.5);
        border-radius: 10px;
        color: #ffffff !important;
    }
    
    .stSelectbox label {
        color: #f0f0f0 !important;
        font-weight: 500;
    }
    
    /* Dropdown menu options */
    .stSelectbox [data-baseweb="select"] > div {
        background-color: rgba(40, 44, 70, 0.95) !important;
        color: #ffffff !important;
    }
    
    .stSelectbox [role="listbox"] {
        background-color: rgba(30, 35, 55, 0.98) !important;
        border: 1px solid rgba(102, 126, 234, 0.5) !important;
    }
    
    .stSelectbox [role="option"] {
        background-color: rgba(40, 44, 70, 0.95) !important;
        color: #ffffff !important;
    }
    
    .stSelectbox [role="option"]:hover {
        background-color: rgba(102, 126, 234, 0.4) !important;
        color: #ffffff !important;
    }
    
    .stSelectbox [aria-selected="true"] {
        background-color: rgba(102, 126, 234, 0.6) !important;
        color: #ffffff !important;
    }
    
    /* Info boxes */
    .stAlert {
        background-color: rgba(40, 44, 70, 0.95) !important;
        border-left: 4px solid #667eea;
        border-radius: 10px;
        backdrop-filter: blur(10px);
        color: #f0f0f0 !important;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: rgba(40, 44, 70, 0.9) !important;
        border-radius: 10px;
        border: 1px solid rgba(102, 126, 234, 0.5);
        color: #f0f0f0 !important;
    }
    
    .streamlit-expanderContent {
        background-color: rgba(40, 44, 70, 0.8);
        border-radius: 0 0 10px 10px;
        color: #f0f0f0;
    }
    
    /* Sidebar dark theme */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%) !important;
    }
    
    section[data-testid="stSidebar"] > div {
        background: transparent;
    }
    
    section[data-testid="stSidebar"] .stMarkdown {
        color: #f0f0f0 !important;
    }
    
    section[data-testid="stSidebar"] h3 {
        color: #667eea !important;
        font-weight: 600;
    }
    
    /* Sidebar text elements */
    section[data-testid="stSidebar"] p {
        color: #e8e8e8 !important;
    }
    
    section[data-testid="stSidebar"] .stText {
        color: #f0f0f0 !important;
        font-weight: 500;
    }
    
    section[data-testid="stSidebar"] code {
        color: #4ade80 !important;
        background-color: rgba(40, 44, 70, 0.8);
    }
    
    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Spinner */
    .stSpinner > div {
        border-top-color: #667eea !important;
    }
    
    /* Markdown text */
    .stMarkdown {
        color: #f0f0f0;
    }
    
    /* Labels and text */
    label, .stTextInput label, .stTextArea label {
        color: #f0f0f0 !important;
        font-weight: 500;
    }
    
    /* Regular text */
    p, span, div {
        color: #e8e8e8;
    }
    
    /* Specific text elements */
    .stText {
        color: #f0f0f0 !important;
    }
    
    /* Small text like Version */
    small, .css-10trblm {
        color: #b0b0b0 !important;
    }
    
    /* Divider */
    hr {
        border-color: rgba(102, 126, 234, 0.2);
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .main-header h1 {
            font-size: 1.8rem;
        }
        
        .main-header p {
            font-size: 0.9rem;
        }
        
        .result-card {
            padding: 1rem;
        }
    }
    
    /* Code blocks */
    code {
        background-color: rgba(40, 44, 70, 0.9);
        color: #4ade80;
        padding: 0.2rem 0.4rem;
        border-radius: 4px;
        font-weight: 500;
    }
    
    /* Success messages */
    .element-container .stSuccess {
        background-color: rgba(74, 222, 128, 0.15) !important;
        border-left-color: #4ade80 !important;
        color: #f0f0f0 !important;
    }
    
    /* Error messages */
    .element-container .stError {
        background-color: rgba(248, 113, 113, 0.15) !important;
        border-left-color: #f87171 !important;
        color: #f0f0f0 !important;
    }
    
    /* Warning messages */
    .element-container .stWarning {
        background-color: rgba(251, 191, 36, 0.15) !important;
        border-left-color: #fbbf24 !important;
        color: #f0f0f0 !important;
    }
    
    /* Info messages */
    .element-container .stInfo {
        background-color: rgba(102, 126, 234, 0.15) !important;
        border-left-color: #667eea !important;
        color: #f0f0f0 !important;
    }
    
    /* Placeholder text */
    ::placeholder {
        color: #a0a0a0 !important;
        opacity: 0.7;
    }
</style>
""", unsafe_allow_html=True)

# Configure AssemblyAI
@st.cache_resource
def setup_assemblyai():
    # Get API key from Streamlit secrets (secure)
    try:
        api_key = st.secrets["assemblyai"]["api_key"]
    except Exception:
        st.error("API key not configured. Contact administrator.")
        st.stop()
    
    aai.settings.api_key = api_key
    return aai.Transcriber()

# Languages for translation (English and Spanish only)
TRANSLATE_LANGUAGES = {
    "en": {"name": "🇺🇸 English", "code": "en"},
    "es": {"name": "🇪🇸 Spanish", "code": "es"}
}


# Complete list of languages to SHOW names (but not all work)
ALL_LANGUAGE_NAMES = {
    'de': 'German', 'en': 'English Global', 'en_au': 'English (Australia)', 'en_uk': 'English (United Kingdom)', 'en_us': 'English (United States)',
    'es': 'Spanish', 'fi': 'Finnish', 'fr': 'French', 'hi': 'Hindi', 'it': 'Italian', 'ja': 'Japanese',
    'ko': 'Korean', 'nl': 'Dutch', 'pl': 'Polish', 'pt': 'Portuguese', 'ru': 'Russian', 'tr': 'Turkish',
    'uk': 'Ukrainian', 'vi': 'Vietnamese', 'zh': 'Chinese',
    
    # Languages that DON'T work (only to show names if detected)
    'af': 'Afrikaans', 'am': 'Amharic', 'ar': 'Arabic', 'as': 'Assamese', 'az': 'Azerbaijani', 'be': 'Belarusian',
    'bg': 'Bulgarian', 'bn': 'Bengali', 'bs': 'Bosnian', 'ca': 'Catalan', 'co': 'Corsican', 'cs': 'Czech',
    'cy': 'Welsh', 'da': 'Danish', 'el': 'Greek', 'eo': 'Esperanto', 'et': 'Estonian', 'eu': 'Basque',
    'fa': 'Persian', 'fy': 'Frisian', 'ga': 'Irish', 'gd': 'Scottish Gaelic', 'gl': 'Galician', 'gu': 'Gujarati',
    'ha': 'Hausa', 'haw': 'Hawaiian', 'he': 'Hebrew', 'hr': 'Croatian', 'ht': 'Haitian', 'hu': 'Hungarian',
    'hy': 'Armenian', 'id': 'Indonesian', 'ig': 'Igbo', 'is': 'Icelandic', 'jw': 'Javanese', 'ka': 'Georgian',
    'kk': 'Kazakh', 'km': 'Khmer', 'kn': 'Kannada', 'ku': 'Kurdish', 'ky': 'Kyrgyz', 'la': 'Latin',
    'lb': 'Luxembourgish', 'lo': 'Lao', 'lt': 'Lithuanian', 'lv': 'Latvian', 'mg': 'Malagasy', 'mi': 'Maori',
    'mk': 'Macedonian', 'ml': 'Malayalam', 'mn': 'Mongolian', 'mr': 'Marathi', 'ms': 'Malay', 'mt': 'Maltese',
    'my': 'Myanmar', 'ne': 'Nepali', 'no': 'Norwegian', 'ny': 'Chichewa', 'or': 'Odia', 'pa': 'Punjabi',
    'ps': 'Pashto', 'fa': 'Persian', 'ro': 'Romanian', 'sa': 'Sanskrit', 'sr': 'Serbian', 
    'sn': 'Shona', 'sd': 'Sindhi', 'si': 'Sinhala', 'sk': 'Slovak', 'sl': 'Slovenian', 
    'so': 'Somali', 'su': 'Sundanese', 'sw': 'Swahili', 'sv': 'Swedish', 'tl': 'Tagalog', 
    'tg': 'Tajik', 'ta': 'Tamil', 'tt': 'Tatar', 'te': 'Telugu', 'bo': 'Tibetan', 
    'tk': 'Turkmen', 'ur': 'Urdu', 'uz': 'Uzbek', 'cy': 'Welsh', 'yi': 'Yiddish', 'yo': 'Yoruba'
}

# Use complete list to show names
LANGUAGE_NAMES = ALL_LANGUAGE_NAMES
# Authentication system
ALLOWED_DOMAINS = ["micro1.ai", "expert.micro1.ai"]

# Special users with custom names
SPECIAL_USERS = {
    "mr00@expert.micro1.ai": "Matias",
    "elias@expert.micro1.ai": "Elias", 
    "mario@micro1.ai": "Mario"
}

def validate_email(email):
    """Validate if email has an allowed domain"""
    if not email or "@" not in email:
        return False
    
    domain = email.split("@")[1].lower()
    return domain in ALLOWED_DOMAINS

def get_user_name(email):
    """Get user name based on email"""
    if not email:
        return "User"
    
    # Check special users
    if email.lower() in SPECIAL_USERS:
        return SPECIAL_USERS[email.lower()]
    
    # For other users, use part before @
    username = email.split("@")[0]
    return username.capitalize()

def show_welcome_message(user_name):
    """Show personalized welcome message"""
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin: 2rem 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    ">
        <h1 style="color: white; margin: 0; font-size: 2.5rem; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
            🎉 Hello {user_name}, happy tasking! 🚀
        </h1>
    </div>
    """, unsafe_allow_html=True)

def download_video(url):
    """Download video from URL"""
    try:
        st.info("🔗 Connecting to server...")
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        st.info("📦 Downloading file...")
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    tmp_file.write(chunk)
            
            st.success("✅ Video downloaded successfully")
            return tmp_file.name
            
    except Exception:
        st.error("Talk to maty :)")
        return None

def transcribe_video(file_path, fallback_language=None, debug_mode=False):
    """Transcribe video with AssemblyAI using automatic detection or specific language"""
    import time
    import os
    
    try:
        # File information (debug only)
        file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
        if debug_mode:
            st.info(f"📁 File: {os.path.basename(file_path)} ({file_size:,} bytes)")
            st.info("🔧 Initializing AssemblyAI...")
        
        start_time = time.time()
        transcriber = setup_assemblyai()
        
        if fallback_language:
            if debug_mode:
                st.info(f"🎯 Configuring transcription with specific language: {fallback_language}")
            
            try:
                config = aai.TranscriptionConfig(
                    language_code=fallback_language,
                    speech_model=aai.SpeechModel.universal
                )
                if debug_mode:
                    st.success(f"✅ Configuration created for: {fallback_language}")
            except Exception as config_error:
                st.error("Talk to maty :)")
                config = aai.TranscriptionConfig(
                    language_detection=True,
                    speech_model=aai.SpeechModel.universal
                )
                fallback_language = None
        else:
            if debug_mode:
                st.info("✨ Configuring transcription with automatic detection...")
            config = aai.TranscriptionConfig(
                language_detection=True,
                speech_model=aai.SpeechModel.universal
            )
        
        if debug_mode:
            st.info(f"📄 Sending file to AssemblyAI...")
            # Create progress bar for upload
            progress_bar = st.progress(0)
            status_text = st.empty()
        
        upload_start = time.time()
        
        try:
            transcript = transcriber.transcribe(file_path, config)
            upload_time = time.time() - upload_start
            
            if debug_mode:
                st.success(f"✅ File sent in {upload_time:.1f} seconds")
                st.info("🔄 Processing transcription...")
            
            # Monitor transcription progress
            poll_start = time.time()
            poll_count = 0
            
            while transcript.status not in [aai.TranscriptStatus.completed, aai.TranscriptStatus.error]:
                poll_count += 1
                elapsed = time.time() - poll_start
                
                if debug_mode:
                    status_text.text(f"Polling #{poll_count} - Elapsed time: {elapsed:.1f}s - Status: {transcript.status}")
                    progress_bar.progress(min(elapsed / 60, 0.9))
                
                # Safety timeout
                if elapsed > 120:  # 2 minutes maximum
                    st.error("Talk to maty :)")
                    return None
                
                time.sleep(2)
                
                # Refresh status
                try:
                    transcript = transcriber.get_transcript(transcript.id)
                except Exception as poll_error:
                    if debug_mode:
                        st.warning(f"⚠️ Error checking status: {str(poll_error)}")
                    time.sleep(5)
            
            total_time = time.time() - start_time
            if debug_mode:
                progress_bar.progress(1.0)
                status_text.text(f"Completed in {total_time:.1f} seconds")
            
        except Exception as transcribe_error:
            st.error("Talk to maty :)")
            return None
        
        if debug_mode:
            st.info(f"📊 Final status: {transcript.status}")
        
        if transcript.status == aai.TranscriptStatus.error:
            st.error("Talk to maty :)")
            return None
        elif transcript.status == aai.TranscriptStatus.completed:
            if debug_mode:
                st.success("✅ Transcription completed successfully")
                text_length = len(transcript.text) if transcript.text else 0
                st.info(f"📝 Transcribed text: {text_length} characters")
                
                if hasattr(transcript, 'json_response'):
                    audio_duration = transcript.json_response.get('audio_duration')
                    if audio_duration:
                        duration_seconds = audio_duration / 1000
                        st.info(f"⏱️ Audio duration: {duration_seconds:.1f} seconds")
            
            return transcript
        else:
            st.error("Talk to maty :)")
            return transcript
            
    except ImportError as e:
        st.error("Talk to maty :)")
        return None
    except AttributeError as e:
        st.error("Talk to maty :)")
        return None
    except ValueError as e:
        st.error("Talk to maty :)")
        return None
    except TypeError as e:
        st.error("Talk to maty :)")
        return None
    except Exception as e:
        st.error("Talk to maty :)")
        return None

def get_confidence_class(confidence):
    """Get CSS class for confidence"""
    if confidence >= 0.8:
        return "confidence-high"
    elif confidence >= 0.6:
        return "confidence-medium"
    else:
        return "confidence-low"

def normalize_language_code(code):
    """Normalize language code: en_us -> en, es-es -> es"""
    if not code:
        return "en"
    # Normalize separators and convert to lowercase
    normalized = code.lower().split('_')[0].split('-')[0]
    return normalized

def translate_text(text, target_lang, source_lang="auto", debug_mode=False):
    """Translate text using deep-translator with robust error handling"""
    import time
    
    if not TRANSLATE_AVAILABLE:
        st.error("Talk to maty :)")
        return "[deep-translator not available]"
    
    if not text or not text.strip():
        return "[No text to translate]"
    
    try:
        start_time = time.time()
        text_length = len(text)
        
        if debug_mode:
            st.info(f"🔄 Starting translation of {text_length} characters...")
            st.info(f"🌍 Languages: {source_lang} → {target_lang}")
        
        # Normalize language codes
        target_normalized = normalize_language_code(target_lang)
        source_normalized = normalize_language_code(source_lang) if source_lang != "auto" else "auto"
        
        if debug_mode:
            st.info(f"🔧 Normalized codes: {source_normalized} → {target_normalized}")
        
        # If source and target languages are the same, don't translate
        if source_normalized == target_normalized:
            if debug_mode:
                st.info("ℹ️ Same languages, no translation required")
            return text
        
        # Create translator
        if debug_mode:
            st.info(f"🎯 Creating GoogleTranslator({source_normalized} → {target_normalized})...")
        
        try:
            translator = GoogleTranslator(source=source_normalized, target=target_normalized)
            if debug_mode:
                st.info("✅ Translator created successfully")
        except Exception as translator_error:
            st.error("Talk to maty :)")
            return f"[Error creating translator: {str(translator_error)}]"
        
        # Perform translation
        if debug_mode:
            st.info("🔄 Executing translation...")
        
        try:
            # For long texts, show progress
            if text_length > 500:
                with st.spinner("Translating..."):
                    translated_text = translator.translate(text)
            else:
                translated_text = translator.translate(text)
                
            translation_time = time.time() - start_time
            
            if translated_text:
                if debug_mode:
                    result_length = len(translated_text)
                    st.success(f"✅ Translation completed in {translation_time:.1f}s ({result_length} characters)")
                return translated_text
            else:
                st.error("Talk to maty :)")
                return "[Empty translation]"
                
        except Exception as translate_error:
            # Try with alternative configuration
            try:
                alt_translator = GoogleTranslator(source='auto', target=target_normalized)
                translated_text = alt_translator.translate(text)
                if translated_text:
                    return translated_text
                else:
                    st.error("Talk to maty :)")
                    return f"[Translation error: {str(translate_error)}]"
            except Exception as alt_error:
                st.error("Talk to maty :)")
                return f"[Translation error: {str(translate_error)}]"
        
    except Exception as e:
        st.error("Talk to maty :)")
        return f"[Translation error: {str(e)}]"

def main():
    import os
    
    # Header with instructions button
    col1, col2 = st.columns([4, 1])
    
    with col1:
        st.markdown("""
        <div class="main-header">
            <h1>Leans Translate Tool</h1>
            <h3>Transcribe and translate videos for the project.</h3>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)  # Spacing to align with header
        
        # Instructions button with expander
        if st.button("📝 Instructions", type="secondary", use_container_width=True):
            st.session_state.show_instructions = not st.session_state.get('show_instructions', False)
    
    # Show instructions if button was clicked
    if st.session_state.get('show_instructions', False):
        with st.expander("📖 User Instructions - How to Use This Tool", expanded=True):
            st.markdown("""
            ## 🎯 What does this tool do?
            
            The **Leans Translate Tool** converts video audio to text and translates it automatically. It's perfect for:
            - Transcribing project videos
            - Translating content between English and Spanish
            - Getting clean text that you can copy and use
            
            ---
            
            ## 🚀 How to use the tool (Step by step)
            
            ### Step 1: Access the tool
            1. **Enter with your corporate email** in the field that appears. (It is mandatory to do it this way)
            2. **Press Enter** or click outside the field
            3. You'll see a welcome message: **"Hello [your name], happy tasking!"**
            
            ### Step 2: Upload your video
            1. **Copy the video URL** you need to transcribe
               - Right click on the video to translate
               - Select the option "Open in a new tab"
               - Copy the URL that appears in the tab that opened
               - The URL must start with: `https://featherstorageprod-dveschgjgvehgbh3.z01.azurefd.net/assets`
               - If your URL is different, contact an HDM
            2. **Paste the URL** in the "Video URL" field
            
            ### Step 3: Choose translation language
            1. **Select the language** you want to translate to:
               - 🇺🇸 **English**
               - 🇪🇸 **Spanish**
            2. The video language will be detected automatically, you don't need to touch anything else in this part.
            
            ### Step 4: Process the video
            1. **Click "🚀 Process Video"**
            2. **Wait** while the tool:
               - Downloads the video
               - Transcribes the audio
               - Translates the text
            3. This process can take **1-2 minutes** depending on the video.
            
            ### Step 5: Get the results
            1. **You'll see two columns:**
               - **Left**: Original transcription (video language)
               - **Right**: Translation (language you chose)
            2. **To copy the text:**
               - Click "📋 Copy Original" for the original text
               - Click "📋 Copy Translation" for the translation
            
            ---
            
            ### 🌍 Languages that work best
            - **English** (all variants)
            - **Spanish**
            - **French, German, Italian**
            - **Japanese, Chinese, Korean**
            - **And many other languages**
            
            ---
            
            ## ❌ Common problems and solutions
            
            ### "Access Denied"
            **Problem**: Your email is not authorized  
            **Solution**: Contact your HDM if you need access
            
            ### "Incorrect URL"
            **Problem**: The video URL is not valid  
            **Solution**: Make sure the URL starts with `https://featherstorageprod-dveschgjgvehgbh3.z01.azurefd.net/assets` and ask your HDM for the correct URL
            
            ### "Talk to maty :)"
            **Problem**: Internal technical error  
            **Solution**: **Contact Matias** (mr00@expert.micro1.ai)
            
            ### Translation doesn't appear
            **Problem**: Translation module is missing  
            **Solution**: **Contact technical support** - This is a system problem, not something you can fix
            
            ---
            
            ## 🔒 Important security information
            
            - **Only authorized users** can use this tool
            - **Only videos from the authorized server** can be processed
            - **Don't share your access** with unauthorized people
            - **Videos are processed temporarily** and are not saved permanently
            
            ---
            
            ## ✨ Typical workflow
            
            1. **Receive video** → Get the project video URL
            2. **Open tool** → Enter my corporate email
            3. **Process video** → Paste URL and select translation language
            4. **Get results** → Copy transcription and/or translation
            5. **Use the text** → Paste in my work document or deliverable
            
            ---
            
            **Ready to start? Just follow the steps and you'll have your transcription in minutes!** 🚀
            """)
    
    st.markdown("---")  # Separator
    
    # Authentication system
    st.markdown("### 🔐 Authentication")
    user_email = st.text_input(
        "Corporate Email",
        placeholder="Enter your corporate email"
    )
    
    # Validate email
    if user_email:
        if validate_email(user_email):
            user_name = get_user_name(user_email)
            show_welcome_message(user_name)
            
            # Continue with application
            process_video_app(user_email, user_name)
        else:
            st.error("❌ **Access Denied**")
            st.warning("⚠️ Email not authorized to use this application")
            st.stop()
    else:
        st.info("👆 Enter your corporate email to continue")
        st.stop()

def process_video_app(user_email, user_name):
    # Sidebar with user information
    with st.sidebar:
        st.markdown(f"### 👤 User: {user_name}")
        st.markdown(f"<p style='color: #e8e8e8; font-weight: 500;'>📧 {user_email}</p>", unsafe_allow_html=True)
        
        st.markdown("### 📊 System Status")
        
        # Check AssemblyAI
        try:
            import assemblyai as aai
            st.success("✅ AssemblyAI available")
            st.markdown(f"<p style='color: #b0b0b0; font-size: 0.9rem;'>Version: {aai.__version__}</p>", unsafe_allow_html=True)
        except ImportError:
            st.error("❌ AssemblyAI not available")
        
        # Check deep-translator
        if TRANSLATE_AVAILABLE:
            st.success("✅ deep-translator available")
        else:
            st.error("❌ deep-translator not available")
        
        # Check requests
        try:
            import requests
            st.success("✅ Requests available")
            st.markdown(f"<p style='color: #b0b0b0; font-size: 0.9rem;'>Version: {requests.__version__}</p>", unsafe_allow_html=True)
        except ImportError:
            st.error("❌ Requests not available")
        
        st.info("""
        **Features:**
        - Translation with Google Translate
        - Duration timestamps
        - Easy text copying
        """)
    
    # Main input
    st.markdown("### 🔗 Video URL")
    video_url = st.text_input(
        "Video URL",
        placeholder="https://featherstorageprod-dveschgjgvehgbh3.z01.azurefd.net/assets/...",
        label_visibility="collapsed"
    )
    
    # Validate video URL
    if video_url and not video_url.startswith("https://featherstorageprod-dveschgjgvehgbh3.z01.azurefd.net/assets"):
        st.error("❌ Incorrect URL. Video must be from authorized server.")
        st.stop()
    
    # Debug mode disabled for security
    debug_mode = False
    
    # Configuration variables
    manual_language = None
    show_manual_config = False
    
    # Only show configuration if debug mode
    if debug_mode:
        st.markdown("### 🔧 Debug Mode Activated")
        st.info("👁️ Advanced configuration visible - Detailed logs enabled")
        
        # Manual language option
        use_manual_language = st.checkbox("🎯 Specify language manually")
        
        if use_manual_language:
            st.info("📝 Languages supported by AssemblyAI Universal")
            
            official_languages = {
                'de': '🇩🇪 German', 'en': '🇺🇸 English Global', 'en_au': '🇦🇺 English (Australia)',
                'en_uk': '🇬🇧 English (United Kingdom)', 'en_us': '🇺🇸 English (United States)',
                'es': '🇪🇸 Spanish', 'fi': '🇫🇮 Finnish', 'fr': '🇫🇷 French',
                'hi': '🇮🇳 Hindi', 'it': '🇮🇹 Italian', 'ja': '🇯🇵 Japanese',
                'ko': '🇰🇷 Korean', 'nl': '🇳🇱 Dutch', 'pl': '🇵🇱 Polish',
                'pt': '🇵🇹 Portuguese', 'ru': '🇷🇺 Russian', 'tr': '🇹🇷 Turkish',
                'uk': '🇺🇦 Ukrainian', 'vi': '🇻🇳 Vietnamese', 'zh': '🇨🇳 Chinese'
            }
            
            manual_options = list(official_languages.keys())
            manual_names = list(official_languages.values())
            manual_selected = st.selectbox("Video language", manual_names, label_visibility="collapsed")
            manual_language = manual_options[manual_names.index(manual_selected)]
            
            st.success(f"✅ Selected language: {manual_language}")
    
    # Translation configuration (always visible but simplified)
    target_options = list(TRANSLATE_LANGUAGES.keys())
    target_names = [TRANSLATE_LANGUAGES[k]["name"] for k in target_options]
    target_selected = st.selectbox("Translate to:", target_names, key="target_lang")
    target_lang = target_options[target_names.index(target_selected)]
    
    # Processing button
    if st.button("🚀 Process Video", type="primary", use_container_width=True):
        if not video_url:
            st.error("❌ Enter a video URL")
            return
        
        # Transcription process
        with st.spinner("Processing..."):
            # Download
            progress = st.progress(0)
            st.info("📅 Downloading video...")
            progress.progress(25)
            
            temp_file = download_video(video_url)
            if not temp_file:
                return
            try:
                # Transcribe
                st.info("🎤 Transcribing audio...")
                progress.progress(50)
                
                transcript = transcribe_video(temp_file, manual_language, debug_mode)
                
                if not transcript:
                    return
                
                progress.progress(100)
                st.success("✅ Completed!")
                
                # Show results
                st.markdown("---")
                
                # Detection information
                detected_language = transcript.json_response.get('language_code', 'N/A')
                language_confidence = transcript.json_response.get('language_confidence', 0)
                audio_duration = transcript.json_response.get('audio_duration')
                
                
                language_full_name = ALL_LANGUAGE_NAMES.get(detected_language, detected_language)
                
                # Only show detailed information in debug mode
                if debug_mode:
                    st.markdown("### 🔍 Detection Information")
                    
                    if language_confidence > 0:
                        confidence_class = get_confidence_class(language_confidence)
                        st.markdown(f"""
                        **Detected language:** {detected_language} = {language_full_name}
                        <span class="{confidence_class}">({language_confidence:.0%} confidence)</span>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"**Detected language:** {detected_language} = {language_full_name}")
                    
                    if audio_duration:
                        duration_seconds = audio_duration / 1000
                        st.markdown(f"**Duration:** {duration_seconds:.1f} seconds")
                else:
                    # Show only detected language in simple form
                    st.info(f"**Detected language:** {language_full_name}")
                
                # Results in two columns
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("""
                    <div class="result-card">
                        <h4>📝 Original Transcription</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    original_text = transcript.text
                    st.text_area("Original text", value=original_text, height=200, key="original", label_visibility="collapsed")
                    
                    if st.button("📋 Copy Original"):
                        st.code(original_text, language="text")
                
                with col2:
                    st.markdown(f"""
                    <div class="result-card">
                        <h4>🔄 Translation to {TRANSLATE_LANGUAGES[target_lang]['name']}</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if TRANSLATE_AVAILABLE and original_text:
                        with st.spinner("🔄 Translating..."):
                            translated_text = translate_text(original_text, target_lang, detected_language, debug_mode)
                        
                        st.text_area("Translated text", value=translated_text, height=200, key="translated", label_visibility="collapsed")
                        
                        if st.button("📋 Copy Translation"):
                            st.code(translated_text, language="text")
                    elif not TRANSLATE_AVAILABLE:
                        st.info("""
                        **deep-translator not available**
                        
                        To enable translation:
                        1. `pip install deep-translator`
                        2. Restart the app
                        
                        ✅ Free and no configuration needed
                        """)
                    else:
                        st.info("No text to translate")
                
            except Exception as e:
                st.error("Talk to maty :)")
            finally:
                # Clean up temporary file
                if 'temp_file' in locals() and temp_file and os.path.exists(temp_file):
                    os.unlink(temp_file)

if __name__ == "__main__":
    main()
