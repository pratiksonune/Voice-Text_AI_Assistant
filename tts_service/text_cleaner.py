import re
from aksharamukha import transliterate


IAST_DIACRITICS = re.compile(r'[āīūṛṝḷḹṅñṭḍṇśṣṃḥÂÎÛṚṜḶḸṄÑṬḌṆŚṢṂḤ]')

IAST_WORD_RE = re.compile(
    r'\b[a-zA-ZāīūṛṝḷḹṅñṭḍṇśṣṃḥÂÎÛṚṜḶḸṄÑṬḌṆŚṢṂḤ]'
    r'[a-zA-ZāīūṛṝḷḹṅñṭḍṇśṣṃḥÂÎÛṚṜḶḸṄÑṬḌṆŚṢṂḤ]*\b'
)

def iast_to_devanagari(word: str) -> str:
    try:
        return transliterate.process("IAST", "Devanagari", word)
    except Exception:
        return word

def convert_iast_words_in_text(text: str) -> str:
    def replacer(match):
        word = match.group(0)
        if IAST_DIACRITICS.search(word):
            return iast_to_devanagari(word)
        return word
    return IAST_WORD_RE.sub(replacer, text)

def clean_for_tts(text: str) -> str:
    text = re.sub(
        r'Transliteration \(IAST\):.*?(?=Translation:|$)',
        '',
        text,
        flags=re.DOTALL | re.IGNORECASE
    )
    
    text = re.sub(r'</?shloka\s*>', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\\\((.*?)\\\)', r'\1', text)
    text = re.sub(r'\\\[(.*?)\\\]', r'\1', text)
    text = re.sub(r'\$\$(.*?)\$\$', r'\1', text)
    text = re.sub(r'\$(.*?)\$', r'\1', text)

    for pattern in [
        r'\*\*(.*?)\*\*',
        r'__(.*?)__',
        r'\*(.*?)\*',
        r'_(.*?)_',
        r'~~(.*?)~~',
        r'~(.*?)~',
        r'\|\|(.*?)\|\|',
    ]:
        text = re.sub(pattern, r'\1', text, flags=re.DOTALL)

    text = re.sub(r'`{1,3}.*?`{1,3}', '', text, flags=re.DOTALL)
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'[#*_>`\\^{}]', '', text)

    emoji_re = re.compile(
        "["
        "\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF"
        "\U0001F1E0-\U0001F1FF"
        "\U00002700-\U000027BF"
        "\U0001F900-\U0001F9FF"
        "\U00002600-\U000026FF"
        "]+",
        flags=re.UNICODE
    )
    text = emoji_re.sub('', text)

    text = convert_iast_words_in_text(text)

    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = text.strip()
    return text