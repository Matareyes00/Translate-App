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

# Try to import Deepgram SDK (flexible for different versions)
try:
    # Try v5.0+ SDK version first (different import structure)
    from deepgram import DeepgramClient
    DEEPGRAM_AVAILABLE = True
    DEEPGRAM_VERSION = "v5.0+"
except ImportError:
    try:
        # Try v3-4 SDK version
        from deepgram import DeepgramClient, PrerecordedOptions, FileSource
        DEEPGRAM_AVAILABLE = True
        DEEPGRAM_VERSION = "v3-4"
    except ImportError:
        try:
            # Try older SDK version
            from deepgram import Deepgram, PrerecordedOptions, FileSource
            DeepgramClient = Deepgram  # Alias for compatibility
            DEEPGRAM_AVAILABLE = True
            DEEPGRAM_VERSION = "legacy"
        except ImportError:
            DEEPGRAM_AVAILABLE = False
            DEEPGRAM_VERSION = "none"
 
# Page configuration
st.set_page_config(
   page_title="Leans Translate Tool - Double Check",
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
    }
    
    /* Result cards with dark theme */
    .result-card {
        background: rgba(40, 44, 70, 0.95) !important;
        padding: 1.5rem !important;
        border-radius: 15px !important;
        border: 2px solid rgba(102, 126, 234, 0.6) !important;
        margin-bottom: 1rem !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3) !important;
        backdrop-filter: blur(10px) !important;
        outline: 1px solid rgba(102, 126, 234, 0.4) !important;
    }
    
    .result-card h4 {
        color: #667eea;
        margin-bottom: 1rem;
        font-weight: 600;
    }
    
    /* Horizontal dividers - force visibility in all versions */
    hr, .stMarkdown hr, div[data-testid="stMarkdownContainer"] hr {
        border: none !important;
        height: 3px !important;
        background: linear-gradient(90deg, transparent, rgba(102, 126, 234, 0.8), transparent) !important;
        margin: 2rem 0 !important;
        border-radius: 2px !important;
        opacity: 1 !important;
        display: block !important;
        width: 100% !important;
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
    
    /* Selectbox dropdown styling - more aggressive for web */
    .stSelectbox, .stSelectbox * {
        color: #ffffff !important;
    }
    
    .stSelectbox > div > div {
        background-color: rgba(40, 44, 70, 0.9) !important;
        color: #ffffff !important;
        border: 1px solid rgba(102, 126, 234, 0.5) !important;
        border-radius: 10px !important;
    }
    
    .stSelectbox > div > div > div {
        background-color: rgba(40, 44, 70, 0.9) !important;
        color: #ffffff !important;
    }
    
    /* More specific dropdown targeting */
    .stSelectbox [data-baseweb="select"], 
    .stSelectbox [data-baseweb="select"] * {
        background-color: rgba(40, 44, 70, 0.9) !important;
        color: #ffffff !important;
    }
    
    .stSelectbox [data-baseweb="select"] > div {
        background-color: rgba(40, 44, 70, 0.9) !important;
        color: #ffffff !important;
        border: 1px solid rgba(102, 126, 234, 0.5) !important;
    }
    
    /* Dropdown menu and options */
    .stSelectbox [role="listbox"], 
    .stSelectbox [role="listbox"] * {
        background-color: rgba(40, 44, 70, 0.95) !important;
        color: #ffffff !important;
        border: 1px solid rgba(102, 126, 234, 0.5) !important;
        border-radius: 10px !important;
    }
    
    .stSelectbox [role="option"] {
        background-color: rgba(40, 44, 70, 0.95) !important;
        color: #ffffff !important;
        padding: 8px 12px !important;
    }
    
    .stSelectbox [role="option"]:hover {
        background-color: rgba(102, 126, 234, 0.3) !important;
        color: #ffffff !important;
    }
    
    .stSelectbox [aria-selected="true"] {
        background-color: rgba(102, 126, 234, 0.5) !important;
        color: #ffffff !important;
    }
    
    /* Force text color in all selectbox elements */
    .stSelectbox div, .stSelectbox span, .stSelectbox p {
        color: #ffffff !important;
    }
    
    /* Target specific Streamlit Cloud selectors */
    div[data-testid="stSelectbox"] div {
        color: #ffffff !important;
        background-color: rgba(40, 44, 70, 0.9) !important;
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

# Configure Deepgram
@st.cache_resource
def setup_deepgram():
    # Get API key from Streamlit secrets (secure)
    try:
        api_key = st.secrets["deepgram"]["api_key"]
        
        if not api_key or api_key == "your-deepgram-api-key-here":
            st.error("❌ **Deepgram API key not configured properly.** Check .streamlit/secrets.toml")
            return None
        
        # Try different initialization methods for different SDK versions
        try:
            # Method 1: v5.0+ SDK version
            client = DeepgramClient(api_key)
            return client
        except Exception:
            try:
                # Method 2: v3-4 SDK version
                client = DeepgramClient(api_key=api_key)
                return client
            except Exception:
                try:
                    # Method 3: Legacy SDK version
                    from deepgram import Deepgram
                    client = Deepgram(api_key)
                    return client
                except Exception:
                    st.error("❌ **Deepgram client initialization failed**")
                    return None
        
    except KeyError:
        st.error("❌ **Deepgram API key not found in secrets.toml**")
        return None
    except Exception as e:
        st.error(f"❌ **Deepgram Setup Error:** {str(e)}")
        return None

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

def show_welcome_message():
    """Show welcome message"""
    pass  # Removed welcome banner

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

def transcribe_with_deepgram(file_path, language=None, debug_mode=False):
    """Transcribe video with Deepgram API"""
    
    if not DEEPGRAM_AVAILABLE:
        st.error("❌ **Deepgram SDK not available.** Install with: `pip install deepgram-sdk`")
        return None
    
    try:
        deepgram = setup_deepgram()
        if not deepgram:
            st.error("❌ **Deepgram:** Client setup failed - check API key")
            return None
        
        # Read the audio file
        with open(file_path, "rb") as file:
            buffer_data = file.read()
        
        # Configure payload and options for v5.0
        if DEEPGRAM_VERSION == "v5.0+":
            # v5.0+ uses different structure
            payload = {"buffer": buffer_data}
            
            # Configure options as dict for v5.0 (disable diarize to avoid SDK bug)
            if language and language != "auto":
                options = {
                    "model": "nova-3",
                    "language": language,
                    "smart_format": True,
                    "punctuate": True,
                    "diarize": False,  # Disabled due to SDK v5.0 bug with speaker_confidence
                    "utterances": True,
                }
            else:
                options = {
                    "model": "nova-3",
                    "detect_language": True,
                    "smart_format": True,
                    "punctuate": True,
                    "diarize": False,  # Disabled due to SDK v5.0 bug with speaker_confidence
                    "utterances": True,
                }
        else:
            # v3-4 uses FileSource and PrerecordedOptions
            payload: FileSource = {"buffer": buffer_data}
            
            if language and language != "auto":
                options = PrerecordedOptions(
                    model="nova-2-general",
                    language=language,
                    smart_format=True,
                    punctuate=True,
                    diarize=True,
                    utterances=True,
                    paragraphs=False,
                )
            else:
                options = PrerecordedOptions(
                    model="nova-2-general",
                    detect_language=True,
                    smart_format=True,
                    punctuate=True,
                    diarize=True,
                    utterances=True,
                    paragraphs=False,
                )
        
        # Make the API call
        try:
            if DEEPGRAM_VERSION == "v5.0+":
                response = deepgram.listen.v1.media.transcribe_file(
                    request=buffer_data,
                    **options  # Unpack options dict
                )
            else:
                response = deepgram.listen.prerecorded.v("1").transcribe_file(payload, options)
        except Exception as api_error:
            st.error(f"❌ **Deepgram Error:** {str(api_error)}")
            return None
        
        # Check response
        if response and hasattr(response, 'results'):
            return response
        else:
            st.error("❌ **Deepgram:** Empty or invalid response")
            return None
        
    except Exception as e:
        st.error(f"❌ **Deepgram Error:** {str(e)}")
        return None

def extract_deepgram_text(deepgram_response):
    """Extract plain text from Deepgram response"""
    try:
        if deepgram_response and deepgram_response.results:
            channels = deepgram_response.results.channels
            if channels and len(channels) > 0:
                alternatives = channels[0].alternatives
                if alternatives and len(alternatives) > 0:
                    return alternatives[0].transcript
        return ""
    except Exception:
        return ""

def get_deepgram_language_info(deepgram_response):
    """Extract language detection info from Deepgram response"""
    try:
        if deepgram_response and deepgram_response.results:
            channels = deepgram_response.results.channels
            if channels and len(channels) > 0:
                channel = channels[0]
                detected_language = getattr(channel, 'detected_language', None)
                language_confidence = getattr(channel, 'language_confidence', None)
                
                return {
                    'language': detected_language,
                    'confidence': language_confidence
                }
        return {'language': None, 'confidence': None}
    except Exception:
        return {'language': None, 'confidence': None}

def get_assemblyai_language_info(transcript):
    """Extract language detection info from AssemblyAI response"""
    try:
        if transcript and hasattr(transcript, 'json_response'):
            detected_language = transcript.json_response.get('language_code', None)
            language_confidence = transcript.json_response.get('language_confidence', None)
            
            return {
                'language': detected_language,
                'confidence': language_confidence
            }
        return {'language': None, 'confidence': None}
    except Exception:
        return {'language': None, 'confidence': None}

def create_deepgram_timestamped_text(deepgram_response):
    """Create timestamped text from Deepgram response (v5.0 compatible)"""
    try:
        if not deepgram_response or not hasattr(deepgram_response, 'results'):
            return "[No Deepgram results]"
        
        channels = deepgram_response.results.channels
        if not channels or len(channels) == 0:
            return "[No channels in Deepgram response]"
        
        alternatives = channels[0].alternatives
        if not alternatives or len(alternatives) == 0:
            return "[No alternatives in Deepgram response]"
        
        # Check if we have utterances at the top level (v5.0 structure)
        utterances = getattr(deepgram_response.results, 'utterances', [])
        
        if utterances:
            timestamped_segments = []
            for utterance in utterances:
                start_seconds = utterance.start
                minutes = int(start_seconds // 60)
                seconds = int(start_seconds % 60)
                timestamp = f"[{minutes:02d}:{seconds:02d}]"
                
                # Add text without speaker info (as requested)
                line = f"{timestamp} {utterance.transcript}"
                timestamped_segments.append(line)
            
            return '\n'.join(timestamped_segments)
        
        # Fallback: use words to create segments
        words = getattr(alternatives[0], 'words', [])
        if words:
            timestamped_segments = []
            current_segment = []
            segment_start = None
            
            for word in words:
                if segment_start is None:
                    segment_start = word.start
                
                current_segment.append(word.word)
                
                # Create segment every 5 seconds or 10 words
                if (word.start - segment_start >= 5.0) or (len(current_segment) >= 10):
                    minutes = int(segment_start // 60)
                    seconds = int(segment_start % 60)
                    timestamp = f"[{minutes:02d}:{seconds:02d}]"
                    
                    segment_text = ' '.join(current_segment)
                    line = f"{timestamp} {segment_text}"
                    timestamped_segments.append(line)
                    
                    # Reset for next segment
                    current_segment = []
                    segment_start = None
            
            # Add final segment if any
            if current_segment and segment_start is not None:
                minutes = int(segment_start // 60)
                seconds = int(segment_start % 60)
                timestamp = f"[{minutes:02d}:{seconds:02d}]"
                
                segment_text = ' '.join(current_segment)
                line = f"{timestamp} {segment_text}"
                timestamped_segments.append(line)
            
            return '\n'.join(timestamped_segments)
        
        # Final fallback: just return the transcript with [00:00]
        transcript = extract_deepgram_text(deepgram_response)
        return f"[00:00] {transcript}" if transcript else "[No text available]"
        
    except Exception as e:
        return f"[Error processing Deepgram response: {str(e)}]"

def transcribe_video(file_path, fallback_language=None, debug_mode=False, speakers_expected=None, speaker_options=None):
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
                # Build config with speaker parameters
                config_params = {
                    "language_code": fallback_language,
                    "speech_model": aai.SpeechModel.universal,
                    "speaker_labels": True,  # Enable speaker detection for better utterances
                    "auto_chapters": False,  # Disable chapters to focus on utterances
                    "word_boost": [],  # No word boosting
                    "boost_param": "default"
                }
                
                # Add speaker configuration if specified
                if speakers_expected is not None:
                    config_params["speakers_expected"] = speakers_expected
                    if debug_mode:
                        st.info(f"🎤 Setting expected speakers: {speakers_expected}")
                elif speaker_options is not None:
                    config_params["speaker_options"] = speaker_options
                    if debug_mode:
                        st.info(f"🎤 Setting speaker range: {speaker_options['min_speakers_expected']}-{speaker_options['max_speakers_expected']}")
                
                config = aai.TranscriptionConfig(**config_params)
                if debug_mode:
                    st.success(f"✅ Configuration created for: {fallback_language}")
            except Exception as config_error:
                st.error("Talk to maty :)")
                # Build fallback config with speaker parameters
                config_params = {
                    "language_detection": True,
                    "speech_model": aai.SpeechModel.universal,
                    "speaker_labels": True,  # Enable speaker detection for better utterances
                    "auto_chapters": False,  # Disable chapters to focus on utterances
                    "word_boost": [],  # No word boosting
                    "boost_param": "default"
                }
                
                # Add speaker configuration if specified
                if speakers_expected is not None:
                    config_params["speakers_expected"] = speakers_expected
                elif speaker_options is not None:
                    config_params["speaker_options"] = speaker_options
                
                config = aai.TranscriptionConfig(**config_params)
                fallback_language = None
        else:
            if debug_mode:
                st.info("✨ Configuring transcription with automatic detection...")
            
            # Build config with speaker parameters for auto-detection
            config_params = {
                "language_detection": True,
                "speech_model": aai.SpeechModel.universal,
                "speaker_labels": True,  # Enable speaker detection for better utterances
                "auto_chapters": False,  # Disable chapters to focus on utterances
                "word_boost": [],  # No word boosting
                "boost_param": "default"
            }
            
            # Add speaker configuration if specified
            if speakers_expected is not None:
                config_params["speakers_expected"] = speakers_expected
                if debug_mode:
                    st.info(f"🎤 Setting expected speakers: {speakers_expected}")
            elif speaker_options is not None:
                config_params["speaker_options"] = speaker_options
                if debug_mode:
                    st.info(f"🎤 Setting speaker range: {speaker_options['min_speakers_expected']}-{speaker_options['max_speakers_expected']}")
            
            config = aai.TranscriptionConfig(**config_params)
        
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
    
    # Centered header
    st.markdown("""
    <div class="main-header">
        <h1>Leans Translate Tool</h1>
        <h3>Transcribe and translate videos for the project.</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Instructions button positioned separately
    col_spacer1, col_button, col_spacer2 = st.columns([3, 2, 3])
    with col_button:
        if st.button("📝 Instructions", type="secondary", use_container_width=True):
            st.session_state.show_instructions = not st.session_state.get('show_instructions', False)
    
    # Show instructions if button was clicked
    if st.session_state.get('show_instructions', False):
        with st.expander("📖 User Instructions - How to Use This Tool", expanded=True):
            st.markdown("""
            ## 🎯 What does this tool do?
            
            The **Leans Translate Tool** converts video audio to text and translates it automatically. It's perfect for:
            - Transcribing project videos
            - Translating content between multiple languages
            - Getting clean text that you can copy and use
            - Processing **two videos simultaneously** with dual tabs
            
            ---
            
            ## 🚀 How to use the tool (Step by step)
            
            ### Step 1: Choose your video tab
            - **📹 Video 1** - Process your first video here
            - **📹 Video 2** - Process your second video here
            - You can work on **two videos at the same time**!
            - Use **🔄 Process New Videos** button (top right) to clear both tabs and start fresh
            
            ### Step 2: Upload your video
            1. **Copy the video URL** you need to transcribe
               - Right click on the video to translate
               - Select the option "Open in a new tab"
               - Copy the URL that appears in the tab that opened
               - The URL must start with: `https://featherstorageprod-dveschgjgvehgbh3.z01.azurefd.net/assets`
            2. **Paste the URL** in the "Video URL" field
            
            ### Step 3: Choose translation language
            **Select the language** you want to translate to:
            - 🇺🇸 **English**
            - 🇪🇸 **Spanish**
            - And many other languages available in the dropdown
            
            The video language will be **detected automatically** - you don't need to touch anything else in this part.
            
            ### Step 4: Process the video
            1. **Click "🚀 Process Video"**
            2. **Wait** while the tool:
               - 📅 Downloads the video
               - 🎤 Transcribes with both AssemblyAI and Deepgram
               - 🔄 Translates the text
            3. This process can take **1-2 minutes** depending on the video.
            4. **You can switch tabs** during processing - the work continues in the background!
            
            ### Step 5: Get the results
            You'll see **Double Check Results** with:
            - **🟠 AssemblyAI Transcription** - First transcription service
            - **🔵 Deepgram Transcription** - Second transcription service  
            - **📊 Language Detection Comparison** - Shows which language was detected
            - **🔄 Translations** - Both transcriptions translated to your chosen language
            
            **To copy the text:**
            - Use the **📋 Copy Options** in each section
            - Choose **with timestamps** or **text only** (without timestamps)
            
            ---
            
            ### 🌍 Languages that work best
            - **English** (all variants)
            - **Spanish**
            - **French, German, Italian**
            - **Japanese, Chinese, Korean**
            - **And many other languages**
            
            ---
            
            ## ❌ Common problems and solutions
            
            ### "Talk to maty :)"
            **Problem**: Internal technical error  
            **Solution**: Contact Matias (mr00@expert.micro1.ai)
            
            ### Translation doesn't appear
            **Problem**: Translation module is missing  
            **Solution**: Contact technical support - This is a system problem, not something you can fix
            
            ### Video processing stuck
            **Problem**: Processing seems frozen  
            **Solution**: Use **🔄 Process New Videos** button to reset and try again
            
            ### Can't process second video
            **Problem**: Button is disabled  
            **Solution**: Wait until the first video finishes processing (only one video can process at a time)
            
            ---
            
            ## ✨ Typical workflow
            
            1. **Receive video** → Get the project video URL
            2. **Process video** → Paste URL and select translation language  
            3. **Get results** → Copy transcription and/or translation
            4. **Use the text** → Paste in my work document or deliverable
            5. **Process another video** → Switch to Video 2 tab or use 🔄 Process New Videos
            
            ---
            
            **Ready to start? Just follow the steps and you'll have your transcription in minutes!** 🚀
            """)
    
    st.markdown("---")  # Separator
    
    # Show welcome message
    show_welcome_message()
    
    # Go directly to the app without authentication
    process_video_app()

def process_video_app():
    # Sidebar with system information
    with st.sidebar:
        
        st.markdown("### 📊 System Status")
        
        # Check AssemblyAI
        try:
            import assemblyai as aai
            st.success("✅ AssemblyAI available")
            st.markdown(f"<p style='color: #b0b0b0; font-size: 0.9rem;'>Version: {aai.__version__}</p>", unsafe_allow_html=True)
        except ImportError:
            st.error("❌ AssemblyAI not available")
        
        # Check Deepgram
        if DEEPGRAM_AVAILABLE:
            st.success(f"✅ Deepgram available")
            st.markdown(f"<p style='color: #b0b0b0; font-size: 0.9rem;'>Version: {DEEPGRAM_VERSION}</p>", unsafe_allow_html=True)
        else:
            st.error("❌ Deepgram not available")
        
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
        
        # Test API Connections
        st.markdown("---")
        st.markdown("### 🔧 Test API Connections")
        
        if st.button("🟠 Test AssemblyAI", use_container_width=True):
            with st.spinner("Testing AssemblyAI..."):
                try:
                    transcriber = setup_assemblyai()
                    st.success("✅ AssemblyAI connection successful!")
                except Exception as e:
                    st.error(f"❌ AssemblyAI test failed: {str(e)}")
        
        if st.button("🔵 Test Deepgram", use_container_width=True):
            with st.spinner("Testing Deepgram..."):
                try:
                    deepgram_client = setup_deepgram()
                    if deepgram_client:
                        st.success("✅ Deepgram connection successful!")
                    else:
                        st.error("❌ Deepgram test failed - check configuration")
                except Exception as e:
                    st.error(f"❌ Deepgram test failed: {str(e)}")
    
    # Initialize session state for persistent data
    if 'video_states' not in st.session_state:
        st.session_state.video_states = {}
    
    # Initialize global processing state
    if 'global_processing' not in st.session_state:
        st.session_state.global_processing = False
    if 'processing_video' not in st.session_state:
        st.session_state.processing_video = None
    
    # Global controls
    col_title, col_clear = st.columns([3, 1])
    with col_title:
        st.markdown("## 🎬 **Video Processing**")
    with col_clear:
        if st.button("🔄 Process New Videos", key="clear_all_videos", type="secondary", use_container_width=True):
            # Clear all video states
            keys_to_remove = [key for key in st.session_state.keys() if 'video1' in key or 'video2' in key]
            for key in keys_to_remove:
                del st.session_state[key]
            # Clear global processing state
            st.session_state.global_processing = False
            st.session_state.processing_video = None
            st.success("✅ Ready for new videos!")
            st.rerun()
    
    # Video processing tabs
    tab1, tab2 = st.tabs(["📹 Video 1", "📹 Video 2"])
    
    with tab1:
        process_single_video("video1")
    
    with tab2:
        process_single_video("video2")

def process_single_video(video_key):
    """Process a single video with its own state"""
    
    # Check if we have existing results to show
    has_results = (st.session_state.get(f'transcript_aai_{video_key}') or 
                   st.session_state.get(f'transcript_dg_{video_key}') or
                   st.session_state.get(f'merged_utterances_{video_key}'))
    
    # Check processing status
    is_other_processing = st.session_state.global_processing and st.session_state.processing_video != video_key
    is_this_processing = st.session_state.global_processing and st.session_state.processing_video == video_key
    
    # If we have results, show them
    if has_results:
        show_existing_results(video_key)
        return  # Don't show the input form if we have results
    
    # If this video is currently processing, continue the processing
    if is_this_processing:
        continue_video_processing(video_key)
        return  # Don't show the input form while processing
    
    # If another video is processing, show warning but don't interfere with that video's state
    if is_other_processing:
        processing_video = st.session_state.processing_video
        st.warning(f"⚠️ {processing_video.title()} is currently being processed. Please wait until it completes.")
    
    # Main input (only shown if no results exist)
    st.markdown("### 🔗 Video URL")
    video_url = st.text_input(
        "Video URL",
        placeholder="https://featherstorageprod-dveschgjgvehgbh3.z01.azurefd.net/assets/...",
        label_visibility="collapsed",
        key=f"video_url_{video_key}"
    )
    
    # Validate video URL
    if video_url and not video_url.startswith("https://featherstorageprod-dveschgjgvehgbh3.z01.azurefd.net/assets"):
        st.error("❌ Incorrect URL. Video must be from authorized server.")
        st.stop()
    
    # Language mode selection
    st.markdown("### 🌍 Transcription Mode")
    language_mode = st.selectbox(
        "Choose transcription mode:",
        [
            "🎯 Single Language (standard)",
            "🌍 Multiple Languages (2-pass transcription)"
        ],
        help="Single Language: Standard transcription. Multiple Languages: Better for videos with mixed languages (Italian + Nepali)",
        key=f"language_mode_{video_key}"
    )
    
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
            manual_selected = st.selectbox("Video language", manual_names, label_visibility="collapsed", key=f"manual_lang_{video_key}")
            manual_language = manual_options[manual_names.index(manual_selected)]
            
            st.success(f"✅ Selected language: {manual_language}")
    
    # Use Sentences method automatically for both modes
    if language_mode == "🎯 Single Language (standard)":
        timestamp_method = "📝 Sentences (recommended - natural breaks)"
    else:
        # For 2-pass mode, use utterances by default
        timestamp_method = "🗣️ Utterances (speaker turns)"
        
        # Language selection for 2-pass mode
        st.markdown("### 🌍 Select Languages for 2-Pass Transcription")
        col_lang1, col_lang2 = st.columns(2)
        
        # Available languages for AssemblyAI transcription
        transcription_languages = {
            'de': '🇩🇪 German', 'en': '🇺🇸 English', 'es': '🇪🇸 Spanish', 
            'fr': '🇫🇷 French', 'hi': '🇮🇳 Hindi', 'it': '🇮🇹 Italian', 
            'ja': '🇯🇵 Japanese', 'ko': '🇰🇷 Korean', 'ne': '🇳🇵 Nepali',
            'nl': '🇳🇱 Dutch', 'pl': '🇵🇱 Polish', 'pt': '🇵🇹 Portuguese', 
            'ru': '🇷🇺 Russian', 'tr': '🇹🇷 Turkish', 'uk': '🇺🇦 Ukrainian', 
            'vi': '🇻🇳 Vietnamese', 'zh': '🇨🇳 Chinese'
        }
        
        lang_options = list(transcription_languages.keys())
        lang_names = list(transcription_languages.values())
        
        with col_lang1:
            st.markdown("**🎤 Pass 1 Language:**")
            lang1_selected = st.selectbox("First language", lang_names, 
                                        index=lang_names.index('🇮🇹 Italian'), 
                                        key=f"pass1_lang_{video_key}", label_visibility="collapsed")
            primary_lang = lang_options[lang_names.index(lang1_selected)]
        
        with col_lang2:
            st.markdown("**🎤 Pass 2 Language:**")
            lang2_selected = st.selectbox("Second language", lang_names, 
                                        index=lang_names.index('🇳🇵 Nepali') if '🇳🇵 Nepali' in lang_names else 0, 
                                        key=f"pass2_lang_{video_key}", label_visibility="collapsed")
            secondary_lang = lang_options[lang_names.index(lang2_selected)]
        
        st.info(f"🔄 **2-Pass Mode:** {lang1_selected} → {lang2_selected}")
        
        if primary_lang == secondary_lang:
            st.warning("⚠️ **Warning:** Both languages are the same. Consider using Single Language mode instead.")

    # Translation configuration (always visible but simplified)
    target_options = list(TRANSLATE_LANGUAGES.keys())
    target_names = [TRANSLATE_LANGUAGES[k]["name"] for k in target_options]
    target_selected = st.selectbox("Translate to:", target_names, key=f"target_lang_{video_key}")
    target_lang = target_options[target_names.index(target_selected)]
    
    
    # If this video is marked as processing but has results, clear the processing state
    if is_this_processing and has_results:
        st.session_state.global_processing = False
        st.session_state.processing_video = None
    
    # Processing button
    process_disabled = is_other_processing
    button_text = "🚀 Process Video" if not process_disabled else f"⏳ Wait for {st.session_state.processing_video.title()}"
    
    if st.button(button_text, type="primary", use_container_width=True, key=f"process_btn_{video_key}", disabled=process_disabled):
        if not video_url:
            st.error("❌ Enter a video URL")
            return
        
        # Mark this video as processing globally
        st.session_state.global_processing = True
        st.session_state.processing_video = video_key
        st.session_state[f'{video_key}_processing'] = True
        st.session_state[f'{video_key}_processing_step'] = "download"
        st.session_state[f'{video_key}_video_url'] = video_url
        st.session_state[f'{video_key}_language_mode'] = language_mode
        st.session_state[f'{video_key}_target_lang'] = target_lang
        
        # Initialize processing log
        st.session_state[f'{video_key}_processing_log'] = []
        
        # Start processing immediately
        st.rerun()
        
        # Transcription process
        with st.spinner("Processing..."):
            # Download
            progress = st.progress(0)
            add_to_log("📅 Downloading video...")
            st.info("📅 Downloading video...")
            progress.progress(25)
            
            temp_file = download_video(video_url)
            if not temp_file:
                return
            try:
                # Check if 2-pass mode is selected
                if language_mode == "🌍 Multiple Languages (2-pass transcription)":
                    # 2-PASS TRANSCRIPTION MODE
                    add_to_log("🎤 Starting 2-pass transcription...")
                    st.info("🎤 Starting 2-pass transcription...")
                    progress.progress(30)
                    
                    # First pass: Selected primary language
                    st.info(f"🎤 Pass 1: Transcribing as {lang1_selected}...")
                    primary_transcript = transcribe_video(temp_file, primary_lang, debug_mode, speakers_expected=None, speaker_options=None)
                    
                    if not primary_transcript:
                        st.error("❌ Primary transcription failed")
                        return
                    
                    progress.progress(60)
                    
                    # Second pass: Selected secondary language
                    st.info(f"🎤 Pass 2: Transcribing as {lang2_selected}...")
                    fallback_transcript = transcribe_video(temp_file, secondary_lang, debug_mode, speakers_expected=None, speaker_options=None)
                    
                    if not fallback_transcript:
                        st.warning("⚠️ Fallback transcription failed, using primary only")
                        transcript = primary_transcript
                        merged_utterances = None
                    else:
                        # Merge transcripts
                        st.info("🔄 Merging transcripts...")
                        merged_utterances = merge_multilingual_transcripts(primary_transcript, fallback_transcript, debug_mode)
                        transcript = primary_transcript  # Keep primary for basic info
                        
                        # Store merged data in session state
                        st.session_state[f'merged_utterances_{video_key}'] = merged_utterances
                        st.session_state[f'is_merged_transcript_{video_key}'] = True
                    
                    progress.progress(90)
                    
                else:
                    # SINGLE LANGUAGE MODE - DOUBLE CHECK (AssemblyAI + Deepgram)
                    add_to_log("🎤 Double Check Mode: Transcribing with both AssemblyAI and Deepgram...")
                    st.info("🎤 **Double Check Mode:** Transcribing with both AssemblyAI and Deepgram...")
                    
                    # Create columns for parallel processing display
                    col_aai, col_dg = st.columns(2)
                    
                    with col_aai:
                        add_to_log("🟠 AssemblyAI: Processing...")
                        st.info("🟠 **AssemblyAI:** Processing...")
                    with col_dg:
                        add_to_log("🔵 Deepgram: Processing...")
                        st.info("🔵 **Deepgram:** Processing...")
                    
                    # Execute both transcriptions
                    progress.progress(40)
                    
                    # AssemblyAI transcription
                    transcript_aai = transcribe_video(temp_file, manual_language, debug_mode, speakers_expected=None, speaker_options=None)
                    
                    progress.progress(60)
                    
                    # Deepgram transcription
                    transcript_dg = transcribe_with_deepgram(temp_file, manual_language, debug_mode)
                    
                    progress.progress(80)
                    
                    # Check if at least one succeeded
                    if not transcript_aai and not transcript_dg:
                        st.error("❌ Both transcription services failed")
                        return
                    
                    # Store both results in session state
                    st.session_state[f'transcript_aai_{video_key}'] = transcript_aai
                    st.session_state[f'transcript_dg_{video_key}'] = transcript_dg
                    st.session_state[f'merged_utterances_{video_key}'] = None
                    st.session_state[f'is_merged_transcript_{video_key}'] = False
                    
                    # Use AssemblyAI as primary for compatibility
                    transcript = transcript_aai if transcript_aai else transcript_dg
                
                progress.progress(100)
                add_to_log("✅ Completed!")
                st.success("✅ Completed!")
                
                # Mark processing as complete (both local and global)
                st.session_state[f'{video_key}_processing'] = False
                st.session_state.global_processing = False
                st.session_state.processing_video = None
                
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
                
                # Results display - different for 2-pass vs single mode
                if language_mode == "🌍 Multiple Languages (2-pass transcription)" and st.session_state.get(f'is_merged_transcript_{video_key}', False):
                    # 2-PASS MODE RESULTS
                    merged_utterances = st.session_state.get(f'merged_utterances_{video_key}')
                    
                    if merged_utterances:
                        # Show merged transcription
                        col1 = st.columns(1)[0]
                        with col1:
                            st.markdown("""
                            <div class="result-card">
                                <h4>📝 Merged Transcription (2-pass)</h4>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            merged_text = create_merged_timestamped_text(merged_utterances, include_speakers=False, primary_lang=primary_lang, secondary_lang=secondary_lang)
                            st.text_area("Merged transcription", value=merged_text, height=300, key="merged_original", label_visibility="collapsed")
                            
                            # Copy options using expanders (no rerun issues)
                            with st.expander("📋 Copy Merged Options"):
                                st.info("💡 **With Timestamps:** Select all text from the main merged area above and copy with Ctrl+C")
                                
                                st.markdown("**📝 Text Only (without timestamps and language labels):**")
                                # Extract just text without timestamps and labels
                                plain_text = '\n'.join([
                                    line.split('] ', 1)[1] if '] ' in line else line 
                                    for line in merged_text.split('\n')
                                ])
                                st.text_area("Select all and copy:", value=plain_text, height=150, key="plain_merged_copy")
                        
                        # SEPARATE TRANSLATION COLUMNS FOR EACH LANGUAGE
                        if TRANSLATE_AVAILABLE:
                            st.markdown("### 🔄 Separate Translations by Language")
                            col_it, col_ne = st.columns(2)
                            
                            # Separate utterances by language
                            primary_utterances = [u for u in merged_utterances if u.get('source') == 'primary']
                            secondary_utterances = [u for u in merged_utterances if u.get('source') == 'fallback']
                            
                            # PRIMARY LANGUAGE TRANSLATION COLUMN
                            with col_it:
                                if primary_utterances:
                                    st.markdown(f"""
                                    <div class="result-card">
                                        <h4>{lang1_selected} Translation to {TRANSLATE_LANGUAGES[target_lang]['name']}</h4>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    with st.spinner(f"🔄 Translating {lang1_selected}..."):
                                        # Create primary language-only text for translation
                                        primary_text_lines = []
                                        for utt in primary_utterances:
                                            timestamp = format_time(utt['start'])
                                            primary_text_lines.append(f"{timestamp} {utt['text']}")
                                        
                                        primary_only_text = '\n'.join(primary_text_lines)
                                        primary_translated = translate_timestamped_text(primary_only_text, target_lang, primary_lang, debug_mode)
                                    
                                    st.text_area(f"{lang1_selected} translation", value=primary_translated, height=300, key="primary_translation", label_visibility="collapsed")
                                    
                                    # Copy options using expanders (no rerun issues)
                                    with st.expander(f"📋 Copy {lang1_selected} Options"):
                                        st.info(f"💡 **With Timestamps:** Select all text from the {lang1_selected} translation area above and copy with Ctrl+C")
                                        
                                        st.markdown(f"**📝 {lang1_selected} Text Only (without timestamps):**")
                                        plain_primary = '\n'.join([line.split('] ', 1)[1] if '] ' in line else line for line in primary_translated.split('\n')])
                                        st.text_area("Select all and copy:", value=plain_primary, height=150, key="plain_primary_copy")
                                else:
                                    st.info(f"{lang1_selected} No content found")
                            
                            # SECONDARY LANGUAGE TRANSLATION COLUMN  
                            with col_ne:
                                if secondary_utterances:
                                    st.markdown(f"""
                                    <div class="result-card">
                                        <h4>{lang2_selected} Translation to {TRANSLATE_LANGUAGES[target_lang]['name']}</h4>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    with st.spinner(f"🔄 Translating {lang2_selected}..."):
                                        # Create secondary language-only text for translation
                                        secondary_text_lines = []
                                        for utt in secondary_utterances:
                                            timestamp = format_time(utt['start'])
                                            secondary_text_lines.append(f"{timestamp} {utt['text']}")
                                        
                                        secondary_only_text = '\n'.join(secondary_text_lines)
                                        secondary_translated = translate_timestamped_text(secondary_only_text, target_lang, secondary_lang, debug_mode)
                                    
                                    st.text_area(f"{lang2_selected} translation", value=secondary_translated, height=300, key="secondary_translation", label_visibility="collapsed")
                                    
                                    # Copy options using expanders (no rerun issues)
                                    with st.expander(f"📋 Copy {lang2_selected} Options"):
                                        st.info(f"💡 **With Timestamps:** Select all text from the {lang2_selected} translation area above and copy with Ctrl+C")
                                        
                                        st.markdown(f"**📝 {lang2_selected} Text Only (without timestamps):**")
                                        plain_secondary = '\n'.join([line.split('] ', 1)[1] if '] ' in line else line for line in secondary_translated.split('\n')])
                                        st.text_area("Select all and copy:", value=plain_secondary, height=150, key="plain_secondary_copy")
                                else:
                                    st.info(f"{lang2_selected} No content found")
                        else:
                            st.error("❌ Translation not available - install deep-translator")
                    else:
                        st.error("❌ No merged utterances available")
                
                else:
                    # SINGLE LANGUAGE MODE - DOUBLE CHECK RESULTS
                    st.markdown("## 🔍 **Double Check Results: AssemblyAI vs Deepgram**")
                    
                    # TOP ROW: Transcriptions side by side
                    col_aai, col_dg = st.columns(2)
                    
                    # AssemblyAI Results
                    with col_aai:
                        st.markdown("""
                        <div class="result-card">
                            <h4>🟠 AssemblyAI Transcription</h4>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if st.session_state.get(f'transcript_aai_{video_key}'):
                            # Show language detection info
                            aai_lang_info = get_assemblyai_language_info(st.session_state[f'transcript_aai_{video_key}'])
                            if aai_lang_info['language'] and aai_lang_info['confidence']:
                                lang_name = ALL_LANGUAGE_NAMES.get(aai_lang_info['language'], aai_lang_info['language'])
                                confidence_pct = aai_lang_info['confidence'] * 100
                                confidence_color = "🟢" if confidence_pct >= 90 else "🟡" if confidence_pct >= 70 else "🔴"
                                st.info(f"**Language:** {lang_name} {confidence_color} **{confidence_pct:.1f}% confidence**")
                            
                            # Create timestamped text using selected method (without speakers)
                            aai_timestamped = create_timestamped_text_by_method(st.session_state[f'transcript_aai_{video_key}'], include_speakers=False, method=timestamp_method)
                            st.text_area("AssemblyAI Result", value=aai_timestamped, height=300, key=f"aai_transcription_{video_key}", label_visibility="collapsed")
                            
                            # Copy options using expanders
                            with st.expander("📋 Copy AssemblyAI Options"):
                                st.info("💡 **With Timestamps:** Select all text from the AssemblyAI area above and copy with Ctrl+C")
                                
                                st.markdown("**📝 Text Only (without timestamps):**")
                                plain_aai = '\n'.join([
                                    line.split('] ', 1)[1] if '] ' in line else line 
                                    for line in aai_timestamped.split('\n')
                                ])
                                st.text_area("Select all and copy:", value=plain_aai, height=150, key=f"plain_aai_copy_{video_key}")
                        else:
                            st.error("❌ AssemblyAI transcription failed")
                    
                    # Deepgram Results
                    with col_dg:
                        st.markdown("""
                        <div class="result-card">
                            <h4>🔵 Deepgram Transcription</h4>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if st.session_state.get(f'transcript_dg_{video_key}'):
                            # Show language detection info
                            dg_lang_info = get_deepgram_language_info(st.session_state[f'transcript_dg_{video_key}'])
                            if dg_lang_info['language'] and dg_lang_info['confidence']:
                                lang_name = ALL_LANGUAGE_NAMES.get(dg_lang_info['language'], dg_lang_info['language'])
                                confidence_pct = dg_lang_info['confidence'] * 100
                                confidence_color = "🟢" if confidence_pct >= 90 else "🟡" if confidence_pct >= 70 else "🔴"
                                st.info(f"**Language:** {lang_name} {confidence_color} **{confidence_pct:.1f}% confidence**")
                            
                            # Create timestamped text from Deepgram response
                            dg_timestamped = create_deepgram_timestamped_text(st.session_state[f'transcript_dg_{video_key}'])
                            st.text_area("Deepgram Result", value=dg_timestamped, height=300, key=f"dg_transcription_{video_key}", label_visibility="collapsed")
                            
                            # Copy options using expanders
                            with st.expander("📋 Copy Deepgram Options"):
                                st.info("💡 **With Timestamps:** Select all text from the Deepgram area above and copy with Ctrl+C")
                                
                                st.markdown("**📝 Text Only (without timestamps):**")
                                plain_dg = '\n'.join([
                                    line.split('] ', 1)[1] if '] ' in line else line 
                                    for line in dg_timestamped.split('\n')
                                ])
                                st.text_area("Select all and copy:", value=plain_dg, height=150, key=f"plain_dg_copy_{video_key}")
                        else:
                            st.error("❌ Deepgram transcription failed")
                    
                    # LANGUAGE CONFIDENCE COMPARISONs
                    st.markdown("---")
                    st.markdown("## 📊 **Language Detection Comparison**")
                    
                    if st.session_state.get(f'transcript_aai_{video_key}') and st.session_state.get(f'transcript_dg_{video_key}'):
                        col_comp1, col_comp2 = st.columns(2)
                        
                        with col_comp1:
                            aai_lang_info = get_assemblyai_language_info(st.session_state[f'transcript_aai_{video_key}'])
                            if aai_lang_info['language'] and aai_lang_info['confidence']:
                                lang_name = ALL_LANGUAGE_NAMES.get(aai_lang_info['language'], aai_lang_info['language'])
                                confidence_pct = aai_lang_info['confidence'] * 100
                                st.metric(
                                    label="🟠 AssemblyAI Detection",
                                    value=f"{lang_name}",
                                    delta=f"{confidence_pct:.1f}% confidence"
                                )
                        
                        with col_comp2:
                            dg_lang_info = get_deepgram_language_info(st.session_state[f'transcript_dg_{video_key}'])
                            if dg_lang_info['language'] and dg_lang_info['confidence']:
                                lang_name = ALL_LANGUAGE_NAMES.get(dg_lang_info['language'], dg_lang_info['language'])
                                confidence_pct = dg_lang_info['confidence'] * 100
                                st.metric(
                                    label="🔵 Deepgram Detection",
                                    value=f"{lang_name}",
                                    delta=f"{confidence_pct:.1f}% confidence"
                                )
                        
                        # Agreement analysis
                        if (aai_lang_info['language'] and dg_lang_info['language'] and 
                            aai_lang_info['confidence'] and dg_lang_info['confidence']):
                            
                            if aai_lang_info['language'] == dg_lang_info['language']:
                                avg_confidence = (aai_lang_info['confidence'] + dg_lang_info['confidence']) / 2 * 100
                                st.success(f"✅ **Agreement:** Both services detected the same language with {avg_confidence:.1f}% average confidence")
                            else:
                                st.warning(f"⚠️ **Disagreement:** Services detected different languages")
                                aai_conf = aai_lang_info['confidence'] * 100
                                dg_conf = dg_lang_info['confidence'] * 100
                                if aai_conf > dg_conf:
                                    st.info(f"🟠 AssemblyAI has higher confidence ({aai_conf:.1f}% vs {dg_conf:.1f}%)")
                                else:
                                    st.info(f"🔵 Deepgram has higher confidence ({dg_conf:.1f}% vs {aai_conf:.1f}%)")
                    
                    # BOTTOM ROW: Translations side by side
                    st.markdown("---")
                    st.markdown(f"## 🔄 **Translations to {TRANSLATE_LANGUAGES[target_lang]['name']}**")
                    
                    col_trans_aai, col_trans_dg = st.columns(2)
                    
                    # AssemblyAI Translation
                    with col_trans_aai:
                        st.markdown("""
                        <div class="result-card">
                            <h4>🟠 AssemblyAI Translation</h4>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if TRANSLATE_AVAILABLE and st.session_state.get(f'transcript_aai_{video_key}'):
                            with st.spinner("🔄 Translating AssemblyAI..."):
                                aai_translation = translate_timestamped_text(aai_timestamped, target_lang, detected_language, debug_mode)
                            
                            st.text_area("AssemblyAI Translation", value=aai_translation, height=300, key=f"aai_translation_{video_key}", label_visibility="collapsed")
                            
                            # Copy options using expanders
                            with st.expander("📋 Copy AssemblyAI Translation"):
                                st.info("💡 **With Timestamps:** Select all text from the translation area above and copy with Ctrl+C")
                                
                                st.markdown("**📝 Translation Only (without timestamps):**")
                                plain_aai_trans = '\n'.join([
                                    line.split('] ', 1)[1] if '] ' in line else line 
                                    for line in aai_translation.split('\n')
                                ])
                                st.text_area("Select all and copy:", value=plain_aai_trans, height=150, key=f"plain_aai_trans_copy_{video_key}")
                        elif not TRANSLATE_AVAILABLE:
                            st.error("❌ Translation not available")
                        else:
                            st.error("❌ No AssemblyAI transcription to translate")
                    
                    # Deepgram Translation
                    with col_trans_dg:
                        st.markdown("""
                        <div class="result-card">
                            <h4>🔵 Deepgram Translation</h4>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if TRANSLATE_AVAILABLE and st.session_state.get(f'transcript_dg_{video_key}'):
                            with st.spinner("🔄 Translating Deepgram..."):
                                dg_translation = translate_timestamped_text(dg_timestamped, target_lang, detected_language, debug_mode)
                            
                            st.text_area("Deepgram Translation", value=dg_translation, height=300, key=f"dg_translation_{video_key}", label_visibility="collapsed")
                            
                            # Copy options using expanders
                            with st.expander("📋 Copy Deepgram Translation"):
                                st.info("💡 **With Timestamps:** Select all text from the translation area above and copy with Ctrl+C")
                                
                                st.markdown("**📝 Translation Only (without timestamps):**")
                                plain_dg_trans = '\n'.join([
                                    line.split('] ', 1)[1] if '] ' in line else line 
                                    for line in dg_translation.split('\n')
                                ])
                                st.text_area("Select all and copy:", value=plain_dg_trans, height=150, key=f"plain_dg_trans_copy_{video_key}")
                        elif not TRANSLATE_AVAILABLE:
                            st.error("❌ Translation not available")
                        else:
                            st.error("❌ No Deepgram transcription to translate")
            except Exception as e:
                st.error("Talk to maty :)")
                # Mark processing as complete even on error (both local and global)
                st.session_state[f'{video_key}_processing'] = False
                st.session_state.global_processing = False
                st.session_state.processing_video = None
            finally: 
                # Clean up temporary file
                if 'temp_file' in locals() and temp_file and os.path.exists(temp_file):
                    os.unlink(temp_file)

# =====================================
# ENHANCED FUNCTIONS FOR CLEAN VERSION
# =====================================

def format_time(milliseconds):
    """Convert milliseconds to MM:SS format"""
    if milliseconds is None:
        return "[00:00]"
    
    seconds = milliseconds / 1000
    minutes = int(seconds // 60)
    seconds = int(seconds % 60)
    return f"[{minutes:02d}:{seconds:02d}]"

def create_timestamped_text_by_method(transcript, include_speakers=True, method="🗣️ Utterances (speaker turns)"):
    """Create timestamped text using the selected method"""
    if method == "📝 Sentences (recommended - natural breaks)":
        return create_sentences_timestamped_text(transcript, include_speakers)
    elif method == "🔤 Words (detailed timing)":
        if hasattr(transcript, 'words') and transcript.words:
            return create_words_timestamped_text(transcript.words, include_speakers)
        else:
            # Fallback to utterances if words not available
            return create_timestamped_text_enhanced(transcript, include_speakers)
    else:
        # Default: Utterances (speaker turns)
        return create_timestamped_text_enhanced(transcript, include_speakers)

def create_sentences_timestamped_text(transcript, include_speakers=True):
    """Create timestamped text using sentences"""
    try:
        sentences = transcript.get_sentences()
        if not sentences:
            # Fallback to utterances if sentences not available
            return create_timestamped_text_enhanced(transcript, include_speakers)
        
        timestamped_segments = []
        
        for sentence in sentences:
            timestamp = format_time(sentence.start)
            
            # Get speaker info if available and requested
            speaker_label = ""
            if include_speakers and hasattr(sentence, 'speaker'):
                speaker_label = f"(Speaker {sentence.speaker}) "
            
            line = f"{timestamp} {speaker_label}{sentence.text}".strip()
            timestamped_segments.append(line)
        
        return '\n'.join(timestamped_segments)
        
    except Exception as e:
        # Fallback to original method if sentences fail
        return create_timestamped_text_enhanced(transcript, include_speakers)

def create_timestamped_text_enhanced(transcript, include_speakers=True):
    """Create timestamped text from transcript using the best available method"""
    
    # Strategy 1: Use utterances if available (best for speaker diarization)
    if hasattr(transcript, 'utterances') and transcript.utterances:
        return create_utterances_timestamped_text(transcript, include_speakers)
    
    # Strategy 2: Use words array (more granular)
    if hasattr(transcript, 'words') and transcript.words:
        return create_words_timestamped_text(transcript.words, include_speakers)
    
    # Strategy 3: Fallback to estimated timestamps
    if transcript.text:
        return create_estimated_timestamps(transcript)
    
    return ""

def create_utterances_timestamped_text(transcript, include_speakers=True):
    """Create timestamped text using utterances"""
    timestamped_segments = []
    
    try:
        utterances = transcript.utterances
        
        for utterance in utterances:
            timestamp = format_time(utterance.start)
            
            # Get speaker info if available and requested
            speaker_label = ""
            if include_speakers and hasattr(utterance, 'speaker'):
                speaker_label = f"(Speaker {utterance.speaker}) "
            
            line = f"{timestamp} {speaker_label}{utterance.text}".strip()
            timestamped_segments.append(line)
    
    except Exception as e:
        # Fallback to basic method
        return f"[00:00] {transcript.text}"
    
    return '\n'.join(timestamped_segments)

def create_words_timestamped_text(words, include_speakers=True):
    """Create timestamps using words array"""
    timestamped_segments = []
    current_segment = []
    segment_start_time = None
    last_speaker = None
    
    for word in words:
        if not hasattr(word, 'start') or not hasattr(word, 'text'):
            continue
        
        current_speaker = getattr(word, 'speaker', 'A') if hasattr(word, 'speaker') else 'A'
        
        # Start new segment if speaker changes or if this is the first word
        if segment_start_time is None or (include_speakers and current_speaker != last_speaker):
            # Save previous segment if it exists
            if current_segment:
                timestamp = format_time(segment_start_time)
                speaker_label = f"(Speaker {last_speaker}) " if include_speakers and last_speaker else ""
                segment_text = ' '.join(current_segment).strip()
                line = f"{timestamp} {speaker_label}{segment_text}".strip()
                timestamped_segments.append(line)
            
            # Start new segment
            current_segment = [word.text]
            segment_start_time = word.start
            last_speaker = current_speaker
        else:
            current_segment.append(word.text)
    
    # Add final segment
    if current_segment:
        timestamp = format_time(segment_start_time)
        speaker_label = f"(Speaker {last_speaker}) " if include_speakers and last_speaker else ""
        segment_text = ' '.join(current_segment).strip()
        line = f"{timestamp} {speaker_label}{segment_text}".strip()
        timestamped_segments.append(line)
    
    return '\n'.join(timestamped_segments)

def create_estimated_timestamps(transcript):
    """Create estimated timestamps by splitting text into sentences"""
    text = transcript.text
    if not text:
        return ""
    
    import re
    
    # Split by sentence endings
    sentences = re.split(r'([.!?]+)', text)
    
    # Recombine sentences with their punctuation
    combined_sentences = []
    for i in range(0, len(sentences) - 1, 2):
        if i + 1 < len(sentences):
            sentence = (sentences[i] + sentences[i + 1]).strip()
            if sentence:
                combined_sentences.append(sentence)
        elif sentences[i].strip():
            combined_sentences.append(sentences[i].strip())
    
    if not combined_sentences:
        return f"[00:00] {text}"
    
    # Estimate timestamps (assume 3 seconds per sentence)
    timestamped_segments = []
    current_time = 0
    
    for sentence in combined_sentences:
        timestamp = format_time(current_time * 1000)
        timestamped_segments.append(f"{timestamp} {sentence}")
        current_time += 3
    
    return '\n'.join(timestamped_segments)

def translate_timestamped_text(timestamped_text, target_lang, source_lang="auto", debug_mode=False):
    """Translate text while preserving timestamps"""
    if not timestamped_text or not timestamped_text.strip():
        return "[No text to translate]"
    
    lines = timestamped_text.split('\n')
    translated_lines = []
    
    for line in lines:
        if not line.strip():
            translated_lines.append(line)
            continue
        
        # Extract timestamp and text
        if line.startswith('[') and ']' in line:
            timestamp_end = line.find(']') + 1
            timestamp_part = line[:timestamp_end]
            text_part = line[timestamp_end:].strip()
            
            if text_part:
                translated_text = translate_text(text_part, target_lang, source_lang, debug_mode)
                translated_lines.append(f"{timestamp_part} {translated_text}")
            else:
                translated_lines.append(line)
        else:
            translated_text = translate_text(line, target_lang, source_lang, debug_mode)
            translated_lines.append(translated_text)
    
    return '\n'.join(translated_lines)

def merge_multilingual_transcripts(primary_transcript, fallback_transcript, debug_mode=False):
    """Merge two transcripts from different languages by timestamp"""
    if not primary_transcript or not fallback_transcript:
        return primary_transcript or fallback_transcript
    
    try:
        # Get utterances from both transcripts
        primary_utterances = getattr(primary_transcript, 'utterances', [])
        fallback_utterances = getattr(fallback_transcript, 'utterances', [])
        
        if not primary_utterances or not fallback_utterances:
            if debug_mode:
                st.warning("⚠️ One or both transcripts have no utterances. Using primary transcript.")
            return primary_transcript
        
        merged_utterances = []
        
        # Add primary utterances
        for utterance in primary_utterances:
            merged_utterances.append({
                'start': utterance.start,
                'end': utterance.end,
                'text': utterance.text,
                'speaker': getattr(utterance, 'speaker', 'A'),
                'source': 'primary'
            })
        
        # Add fallback utterances
        for utterance in fallback_utterances:
            merged_utterances.append({
                'start': utterance.start,
                'end': utterance.end,
                'text': utterance.text,
                'speaker': getattr(utterance, 'speaker', 'A'),
                'source': 'fallback'
            })
        
        # Sort by timestamp
        merged_utterances.sort(key=lambda x: x['start'])
        
        if debug_mode:
            st.success(f"✅ Merged {len(primary_utterances)} primary + {len(fallback_utterances)} fallback utterances")
        
        return merged_utterances
        
    except Exception as e:
        if debug_mode:
            st.error(f"❌ Merge failed: {str(e)}")
        return primary_transcript

def create_merged_timestamped_text(merged_utterances, include_speakers=True, primary_lang="it", secondary_lang="ne"):
    """Create timestamped text from merged utterances (2-pass transcription)"""
    if not merged_utterances:
        return "[No merged utterances found]"
    
    timestamped_segments = []
    
    for utterance in merged_utterances:
        timestamp = format_time(utterance['start'])
        
        # Create speaker and language labels
        speaker_label = f"Speaker {utterance['speaker']}" if include_speakers else ""
        source_label = utterance.get('source', 'unknown')
        
        # Determine language label using dynamic languages
        if source_label == 'primary':
            lang_label = primary_lang
        elif source_label == 'fallback':
            lang_label = secondary_lang
        else:
            lang_label = source_label
        
        # Combine labels
        labels = []
        if speaker_label:
            labels.append(speaker_label)
        labels.append(lang_label)
        
        combined_label = f"({' - '.join(labels)})" if labels else ""
        
        line = f"{timestamp} {combined_label} {utterance['text']}".strip()
        timestamped_segments.append(line)
    
    return '\n'.join(timestamped_segments)

def show_existing_results(video_key):
    """Show existing results for a video that was already processed"""
    
    # Show processing log if available
    processing_log = st.session_state.get(f'{video_key}_processing_log', [])
    if processing_log:
        st.markdown("### 📋 Processing Log")
        for log_entry in processing_log:
            st.info(log_entry)
        st.markdown("---")
    
    # Use default configuration (since we're just showing results)
    language_mode = "🎯 Single Language (standard)"  # Default to single language mode
    target_lang = 'en'  # Default to English
    timestamp_method = "📝 Sentences (recommended - natural breaks)"
    debug_mode = False
    
    # Get the primary transcript for detection info
    transcript = None
    detected_language = 'N/A'
    language_full_name = 'Unknown'
    
    if st.session_state.get(f'transcript_aai_{video_key}'):
        transcript = st.session_state[f'transcript_aai_{video_key}']
        if hasattr(transcript, 'json_response'):
            detected_language = transcript.json_response.get('language_code', 'N/A')
            language_full_name = ALL_LANGUAGE_NAMES.get(detected_language, detected_language)
    
    # Show detection info
    if language_full_name != 'Unknown':
        st.info(f"**Detected language:** {language_full_name}")
    
    # Results display - different for 2-pass vs single mode
    if language_mode == "🌍 Multiple Languages (2-pass transcription)" and st.session_state.get(f'is_merged_transcript_{video_key}', False):
        # 2-PASS MODE RESULTS
        merged_utterances = st.session_state.get(f'merged_utterances_{video_key}')
        
        if merged_utterances:
            st.markdown("## 📝 **Merged Transcription Results (2-pass)**")
            # Show merged results (simplified version)
            st.text_area("Merged Results", value="[Merged transcription results available]", height=200, key=f"merged_display_{video_key}")
        else:
            st.error("❌ No merged utterances available")
    
    else:
        # SINGLE LANGUAGE MODE - DOUBLE CHECK RESULTS
        st.markdown("## 🔍 **Double Check Results: AssemblyAI vs Deepgram**")
        
        # TOP ROW: Transcriptions side by side
        col_aai, col_dg = st.columns(2)
        
        # AssemblyAI Results
        with col_aai:
            st.markdown("""
            <div class="result-card">
                <h4>🟠 AssemblyAI Transcription</h4>
            </div>
            """, unsafe_allow_html=True)
            
            if st.session_state.get(f'transcript_aai_{video_key}'):
                # Show language detection info
                aai_lang_info = get_assemblyai_language_info(st.session_state[f'transcript_aai_{video_key}'])
                if aai_lang_info['language'] and aai_lang_info['confidence']:
                    lang_name = ALL_LANGUAGE_NAMES.get(aai_lang_info['language'], aai_lang_info['language'])
                    confidence_pct = aai_lang_info['confidence'] * 100
                    confidence_color = "🟢" if confidence_pct >= 90 else "🟡" if confidence_pct >= 70 else "🔴"
                    st.info(f"**Language:** {lang_name} {confidence_color} **{confidence_pct:.1f}% confidence**")
                
                # Create timestamped text using selected method (without speakers)
                aai_timestamped = create_timestamped_text_by_method(st.session_state[f'transcript_aai_{video_key}'], include_speakers=False, method=timestamp_method)
                st.text_area("AssemblyAI Result", value=aai_timestamped, height=300, key=f"aai_display_{video_key}", label_visibility="collapsed")
                
                # Copy options using expanders
                with st.expander("📋 Copy AssemblyAI Options"):
                    st.info("💡 **With Timestamps:** Select all text from the AssemblyAI area above and copy with Ctrl+C")
                    
                    st.markdown("**📝 Text Only (without timestamps):**")
                    plain_aai = '\n'.join([
                        line.split('] ', 1)[1] if '] ' in line else line 
                        for line in aai_timestamped.split('\n')
                    ])
                    st.text_area("Select all and copy:", value=plain_aai, height=150, key=f"plain_aai_display_{video_key}")
            else:
                st.error("❌ AssemblyAI transcription not available")
        
        # Deepgram Results
        with col_dg:
            st.markdown("""
            <div class="result-card">
                <h4>🔵 Deepgram Transcription</h4>
            </div>
            """, unsafe_allow_html=True)
            
            if st.session_state.get(f'transcript_dg_{video_key}'):
                # Show language detection info
                dg_lang_info = get_deepgram_language_info(st.session_state[f'transcript_dg_{video_key}'])
                if dg_lang_info['language'] and dg_lang_info['confidence']:
                    lang_name = ALL_LANGUAGE_NAMES.get(dg_lang_info['language'], dg_lang_info['language'])
                    confidence_pct = dg_lang_info['confidence'] * 100
                    confidence_color = "🟢" if confidence_pct >= 90 else "🟡" if confidence_pct >= 70 else "🔴"
                    st.info(f"**Language:** {lang_name} {confidence_color} **{confidence_pct:.1f}% confidence**")
                
                # Create timestamped text from Deepgram response
                dg_timestamped = create_deepgram_timestamped_text(st.session_state[f'transcript_dg_{video_key}'])
                st.text_area("Deepgram Result", value=dg_timestamped, height=300, key=f"dg_display_{video_key}", label_visibility="collapsed")
                
                # Copy options using expanders
                with st.expander("📋 Copy Deepgram Options"):
                    st.info("💡 **With Timestamps:** Select all text from the Deepgram area above and copy with Ctrl+C")
                    
                    st.markdown("**📝 Text Only (without timestamps):**")
                    plain_dg = '\n'.join([
                        line.split('] ', 1)[1] if '] ' in line else line 
                        for line in dg_timestamped.split('\n')
                    ])
                    st.text_area("Select all and copy:", value=plain_dg, height=150, key=f"plain_dg_display_{video_key}")
            else:
                st.error("❌ Deepgram transcription not available")
        
        # Language Detection Comparison
        if st.session_state.get(f'transcript_aai_{video_key}') and st.session_state.get(f'transcript_dg_{video_key}'):
            st.markdown("---")
            st.markdown("## 📊 **Language Detection Comparison**")
            
            col_comp1, col_comp2 = st.columns(2)
            
            with col_comp1:
                aai_lang_info = get_assemblyai_language_info(st.session_state[f'transcript_aai_{video_key}'])
                if aai_lang_info['language'] and aai_lang_info['confidence']:
                    lang_name = ALL_LANGUAGE_NAMES.get(aai_lang_info['language'], aai_lang_info['language'])
                    confidence_pct = aai_lang_info['confidence'] * 100
                    st.metric(
                        label="🟠 AssemblyAI Detection",
                        value=f"{lang_name}",
                        delta=f"{confidence_pct:.1f}% confidence"
                    )
            
            with col_comp2:
                dg_lang_info = get_deepgram_language_info(st.session_state[f'transcript_dg_{video_key}'])
                if dg_lang_info['language'] and dg_lang_info['confidence']:
                    lang_name = ALL_LANGUAGE_NAMES.get(dg_lang_info['language'], dg_lang_info['language'])
                    confidence_pct = dg_lang_info['confidence'] * 100
                    st.metric(
                        label="🔵 Deepgram Detection",
                        value=f"{lang_name}",
                        delta=f"{confidence_pct:.1f}% confidence"
                    )
        
        # Translations section
        if TRANSLATE_AVAILABLE and (st.session_state.get(f'transcript_aai_{video_key}') or st.session_state.get(f'transcript_dg_{video_key}')):
            st.markdown("---")
            st.markdown(f"## 🔄 **Translations to {TRANSLATE_LANGUAGES[target_lang]['name']}**")
            
            col_trans_aai, col_trans_dg = st.columns(2)
            
            # AssemblyAI Translation
            with col_trans_aai:
                st.markdown("""
                <div class="result-card">
                    <h4>🟠 AssemblyAI Translation</h4>
                </div>
                """, unsafe_allow_html=True)
                
                if st.session_state.get(f'transcript_aai_{video_key}'):
                    aai_timestamped = create_timestamped_text_by_method(st.session_state[f'transcript_aai_{video_key}'], include_speakers=False, method=timestamp_method)
                    with st.spinner("🔄 Translating AssemblyAI..."):
                        aai_translation = translate_timestamped_text(aai_timestamped, target_lang, detected_language, debug_mode)
                    
                    st.text_area("AssemblyAI Translation", value=aai_translation, height=300, key=f"aai_trans_display_{video_key}", label_visibility="collapsed")
                else:
                    st.error("❌ No AssemblyAI transcription to translate")
            
            # Deepgram Translation
            with col_trans_dg:
                st.markdown("""
                <div class="result-card">
                    <h4>🔵 Deepgram Translation</h4>
                </div>
                """, unsafe_allow_html=True)
                
                if st.session_state.get(f'transcript_dg_{video_key}'):
                    dg_timestamped = create_deepgram_timestamped_text(st.session_state[f'transcript_dg_{video_key}'])
                    with st.spinner("🔄 Translating Deepgram..."):
                        dg_translation = translate_timestamped_text(dg_timestamped, target_lang, detected_language, debug_mode)
                    
                    st.text_area("Deepgram Translation", value=dg_translation, height=300, key=f"dg_trans_display_{video_key}", label_visibility="collapsed")
                else:
                    st.error("❌ No Deepgram transcription to translate")

def continue_video_processing(video_key):
    """Continue processing a video step by step"""
    
    # Show processing message
    st.info("🔄 Processing in progress...")
    
    # Get stored data
    video_url = st.session_state.get(f'{video_key}_video_url')
    language_mode = st.session_state.get(f'{video_key}_language_mode')
    target_lang = st.session_state.get(f'{video_key}_target_lang')
    
    # Check if processing is already complete
    if (st.session_state.get(f'transcript_aai_{video_key}') or 
        st.session_state.get(f'transcript_dg_{video_key}')):
        # Processing is done, clear flags and show results
        st.session_state.global_processing = False
        st.session_state.processing_video = None
        st.rerun()
        return
    
    # If we get here, we need to start processing
    # This should only happen once when the process button is clicked
    if not st.session_state.get(f'{video_key}_processing_started', False):
        st.session_state[f'{video_key}_processing_started'] = True
        
        # Process with spinner like in app_simple.py
        with st.spinner("Processing..."):
            # Download
            progress = st.progress(0)
            st.info("📅 Downloading video...")
            progress.progress(25)
            
            temp_file = download_video(video_url)
            if not temp_file:
                st.session_state.global_processing = False
                st.session_state.processing_video = None
                st.session_state[f'{video_key}_processing_started'] = False
                return
            
            try:
                # Transcribe
                st.info("🎤 Double Check Mode: Transcribing with both AssemblyAI and Deepgram...")
                progress.progress(40)
                
                # Create columns for parallel processing display
                col_aai, col_dg = st.columns(2)
                
                with col_aai:
                    st.info("🟠 **AssemblyAI:** Processing...")
                with col_dg:
                    st.info("🔵 **Deepgram:** Processing...")
                
                progress.progress(50)
                
                # Process transcriptions
                transcript_aai = transcribe_video(temp_file, None, False, speakers_expected=None, speaker_options=None)
                if not transcript_aai:
                    st.error("❌ AssemblyAI transcription failed")
                    st.session_state.global_processing = False
                    st.session_state.processing_video = None
                    st.session_state[f'{video_key}_processing_started'] = False
                    return
                    
                progress.progress(70)
                
                transcript_dg = transcribe_with_deepgram(temp_file, None, False)
                if not transcript_dg:
                    st.warning("⚠️ Deepgram transcription failed, continuing with AssemblyAI only")
                    
                progress.progress(90)
                
                # Store results
                st.session_state[f'transcript_aai_{video_key}'] = transcript_aai
                st.session_state[f'transcript_dg_{video_key}'] = transcript_dg
                st.session_state[f'merged_utterances_{video_key}'] = None
                st.session_state[f'is_merged_transcript_{video_key}'] = False
                
                progress.progress(100)
                st.success("✅ Completed!")
                
                # Complete processing
                st.session_state.global_processing = False
                st.session_state.processing_video = None
                st.session_state[f'{video_key}_processing_started'] = False
                
                # Auto-refresh to show results
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Processing failed: {str(e)}")
                st.session_state.global_processing = False
                st.session_state.processing_video = None
                st.session_state[f'{video_key}_processing_started'] = False
                st.rerun()
            finally:
                # Clean up temp file
                import os
                if 'temp_file' in locals() and temp_file and os.path.exists(temp_file):
                    os.unlink(temp_file)

if __name__ == "__main__":
    main()
