import tkinter as tk
from tkinter import messagebox
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urlparse
import os
import time


# ============================================================
# COLORS
# ============================================================

BG = "#F5EBDD"
CARD = "#FFFDF9"
CARD_SOFT = "#FCF7F0"

TEXT_DARK = "#241F1B"
TEXT_SECONDARY = "#5F554C"
TEXT_MUTED = "#766A5E"

BROWN = "#80604C"
BROWN_DARK = "#5E4434"

BLUE = "#6685B6"
BLUE_HOVER = "#5675A7"

GREEN = "#78A47C"
GREEN_DARK = "#3F6845"
GREEN_SOFT = "#EAF3E7"

PEACH = "#EBCBAA"
PEACH_DARK = "#9B6948"
PEACH_SOFT = "#F7E8D6"

PURPLE = "#8177AA"
PURPLE_SOFT = "#EEEAF7"

BORDER = "#DDCFBF"
BORDER_DARK = "#CBB7A3"

ERROR = "#A84F48"
ERROR_SOFT = "#F7E9E7"

WHITE = "#FFFFFF"


# ============================================================
# FONTS
# ============================================================

FONT_TITLE = ("Georgia", 25, "bold")
FONT_SUBTITLE = ("Segoe UI", 10)
FONT_SECTION = ("Segoe UI", 12, "bold")
FONT_SMALL = ("Segoe UI", 8)
FONT_RESULT = ("Segoe UI", 19, "bold")


# ============================================================
# WINDOW
# ============================================================

root = tk.Tk()
root.title("WebPage Metadata Extractor")
root.geometry("1180x780")
root.minsize(950, 680)
root.configure(bg=BG)


# ============================================================
# APPLICATION DATA
# ============================================================

current_title = ""
current_description = ""
current_url = ""
current_status = ""
current_extracted = ""
current_response_time = ""
current_title_length = ""
current_score = ""


# ============================================================
# URL FUNCTIONS
# ============================================================

def normalize_url(value):

    value = value.strip()

    if not value:
        return ""

    if not value.startswith(("http://", "https://")):
        value = "https://" + value

    return value


def validate_url(value):

    try:

        parsed = urlparse(value)

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
            and "." in parsed.netloc
        )

    except Exception:
        return False


# ============================================================
# BROWSER HEADERS
# ============================================================

def get_headers():

    return {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),

        "Accept": (
            "text/html,application/xhtml+xml,"
            "application/xml;q=0.9,image/avif,"
            "image/webp,*/*;q=0.8"
        ),

        "Accept-Language": "en-US,en;q=0.9",

        "Cache-Control": "no-cache",

        "Pragma": "no-cache",

        "Upgrade-Insecure-Requests": "1",

        "Sec-Fetch-Dest": "document",

        "Sec-Fetch-Mode": "navigate",

        "Sec-Fetch-User": "?1"
    }


# ============================================================
# EXTRACT TITLE
# ============================================================

def extract_title_from_html(html):

    if not html:
        return ""

    try:

        soup = BeautifulSoup(
            html,
            "html.parser"
        )

        # 1. Standard title
        if soup.title:

            title = soup.title.get_text(
                " ",
                strip=True
            )

            if title:
                return title

        # 2. Open Graph
        og_title = soup.find(
            "meta",
            attrs={"property": "og:title"}
        )

        if og_title:

            title = og_title.get(
                "content",
                ""
            ).strip()

            if title:
                return title

        # 3. Twitter
        twitter_title = soup.find(
            "meta",
            attrs={"name": "twitter:title"}
        )

        if twitter_title:

            title = twitter_title.get(
                "content",
                ""
            ).strip()

            if title:
                return title

        # 4. Meta title
        meta_title = soup.find(
            "meta",
            attrs={"name": "title"}
        )

        if meta_title:

            title = meta_title.get(
                "content",
                ""
            ).strip()

            if title:
                return title

    except Exception:
        pass

    return ""


# ============================================================
# EXTRACT META DESCRIPTION
# ============================================================

def extract_meta_description(html):

    if not html:
        return ""

    try:

        soup = BeautifulSoup(
            html,
            "html.parser"
        )

        # Standard description
        description = soup.find(
            "meta",
            attrs={"name": "description"}
        )

        if description:

            content = description.get(
                "content",
                ""
            ).strip()

            if content:
                return content

        # Open Graph description
        og_description = soup.find(
            "meta",
            attrs={"property": "og:description"}
        )

        if og_description:

            content = og_description.get(
                "content",
                ""
            ).strip()

            if content:
                return content

        # Twitter description
        twitter_description = soup.find(
            "meta",
            attrs={"name": "twitter:description"}
        )

        if twitter_description:

            content = twitter_description.get(
                "content",
                ""
            ).strip()

            if content:
                return content

    except Exception:
        pass

    return ""


# ============================================================
# CALCULATE METADATA SCORE
# ============================================================

def calculate_metadata_score(html, title, description):

    score = 0

    if title:
        score += 30

        if 30 <= len(title) <= 70:
            score += 15

    if description:
        score += 25

        if 100 <= len(description) <= 170:
            score += 10

    try:

        soup = BeautifulSoup(
            html,
            "html.parser"
        )

        if soup.find(
            "meta",
            attrs={"property": "og:title"}
        ):
            score += 10

        if soup.find(
            "meta",
            attrs={"property": "og:description"}
        ):
            score += 10

    except Exception:
        pass

    return min(score, 100)


# ============================================================
# CREATE URL VARIATIONS
# ============================================================

def create_url_variations(url):

    variations = []

    def add_url(value):

        if value and value not in variations:
            variations.append(value)

    add_url(url)

    parsed = urlparse(url)

    # Add/remove trailing slash
    if url.endswith("/"):
        add_url(url.rstrip("/"))
    else:
        add_url(url + "/")

    # Add www/non-www variation
    if parsed.hostname:

        hostname = parsed.hostname

        if hostname.startswith("www."):
            alternate_host = hostname[4:]
        else:
            alternate_host = "www." + hostname

        alternate_url = (
            f"{parsed.scheme}://{alternate_host}"
        )

        if parsed.path and parsed.path != "/":
            alternate_url += parsed.path

        if parsed.query:
            alternate_url += "?" + parsed.query

        add_url(alternate_url)

        if not alternate_url.endswith("/"):
            add_url(alternate_url + "/")

    return variations


# ============================================================
# STATUS
# ============================================================

def set_status(message, status="ready"):

    if status == "ready":

        status_badge.config(
            text="●  READY",
            fg=GREEN_DARK,
            bg=GREEN_SOFT
        )

        status_message.config(
            text=message,
            fg=GREEN_DARK
        )

        status_icon.config(
            text="✓",
            bg=GREEN,
            fg=WHITE
        )

    elif status == "working":

        status_badge.config(
            text="●  WORKING",
            fg=BROWN_DARK,
            bg=PEACH_SOFT
        )

        status_message.config(
            text=message,
            fg=BROWN_DARK
        )

        status_icon.config(
            text="•",
            bg=PEACH_DARK,
            fg=WHITE
        )

    else:

        status_badge.config(
            text="●  ERROR",
            fg=ERROR,
            bg=ERROR_SOFT
        )

        status_message.config(
            text=message,
            fg=ERROR
        )

        status_icon.config(
            text="!",
            bg=ERROR,
            fg=WHITE
        )


# ============================================================
# EXTRACT METADATA
# ============================================================

def extract_title():

    global current_title
    global current_description
    global current_url
    global current_status
    global current_extracted
    global current_response_time
    global current_title_length
    global current_score

    raw_url = url_entry.get().strip()

    if not raw_url:

        page_title.config(
            text="No URL entered"
        )

        set_status(
            "Enter a webpage URL to begin.",
            "error"
        )

        return

    url = normalize_url(raw_url)

    if not validate_url(url):

        page_title.config(
            text="Invalid URL"
        )

        set_status(
            "Please enter a valid webpage URL.",
            "error"
        )

        return

    # Reset
    current_title = ""
    current_description = ""
    current_url = ""
    current_status = ""
    current_extracted = ""
    current_response_time = ""
    current_title_length = ""
    current_score = ""

    page_title.config(
        text="Extracting..."
    )

    page_description.config(
        text="Reading webpage metadata..."
    )

    metadata_score_label.config(
        text="METADATA HEALTH SCORE: CALCULATING..."
    )

    result_url.config(
        text=url
    )

    result_status.config(
        text="Connecting..."
    )

    result_time.config(
        text="—"
    )

    result_response.config(
        text="—"
    )

    result_length.config(
        text="—"
    )

    success_description.config(
        text="Connecting to webpage and reading metadata..."
    )

    set_status(
        "Fetching webpage metadata...",
        "working"
    )

    root.update_idletasks()

    start_time = time.perf_counter()

    try:

        headers = get_headers()

        session = requests.Session()

        selected_response = None
        selected_title = ""
        selected_description = ""

        last_response = None

        url_variations = create_url_variations(url)

        # Try the normal URL and safe alternatives
        for attempt_url in url_variations:

            try:

                response = session.get(
                    attempt_url,
                    headers=headers,
                    timeout=(5, 15),
                    allow_redirects=True
                )

                last_response = response

                title = extract_title_from_html(
                    response.text
                )

                description = extract_meta_description(
                    response.text
                )

                # Accept a valid title even if a website returns
                # an unusual HTTP status but provides real metadata.
                invalid_titles = (
                    "",
                    "error",
                    "bad request",
                    "400 bad request",
                    "http error",
                    "access denied",
                    "not found",
                    "404 not found"
                )

                if (
                    title
                    and title.strip().lower()
                    not in invalid_titles
                ):

                    if selected_response is None:

                        selected_response = response
                        selected_title = title.strip()
                        selected_description = description.strip()

                    # Prefer successful response
                    if response.status_code < 400:

                        selected_response = response
                        selected_title = title.strip()
                        selected_description = description.strip()

                        break

            except requests.exceptions.RequestException:
                continue

        elapsed = time.perf_counter() - start_time

        # No successful metadata extraction
        if selected_response is None:

            if last_response is not None:

                current_url = last_response.url
                current_status = (
                    f"{last_response.status_code} "
                    f"{last_response.reason}"
                )

                result_url.config(
                    text=current_url
                )

                result_status.config(
                    text=current_status
                )

                result_response.config(
                    text=f"{elapsed:.2f}s"
                )

                page_title.config(
                    text="Unable to extract webpage"
                )

                page_description.config(
                    text=(
                        "The webpage responded, but usable "
                        "metadata could not be extracted."
                    )
                )

                metadata_score_label.config(
                    text="METADATA HEALTH SCORE: — / 100"
                )

                set_status(
                    "Unable to extract webpage metadata.",
                    "error"
                )

            else:

                page_title.config(
                    text="Connection failed"
                )

                page_description.config(
                    text=(
                        "Unable to connect to the webpage."
                    )
                )

                metadata_score_label.config(
                    text="METADATA HEALTH SCORE: — / 100"
                )

                set_status(
                    "Unable to connect to the webpage.",
                    "error"
                )

            return

        # Use selected result
        response = selected_response
        title = selected_title
        description = selected_description

        score = calculate_metadata_score(
            response.text,
            title,
            description
        )

        extracted_time = datetime.now().strftime(
            "%d %b %Y  •  %I:%M %p"
        )

        current_title = title
        current_description = description
        current_url = response.url
        current_status = (
            f"{response.status_code} "
            f"{response.reason}"
        )
        current_extracted = extracted_time
        current_response_time = f"{elapsed:.2f}s"
        current_title_length = str(len(title))
        current_score = str(score)

        # Update UI
        page_title.config(
            text=title
        )

        if description:

            page_description.config(
                text=description
            )

        else:

            page_description.config(
                text="No description found"
            )

        metadata_score_label.config(
            text=(
                f"METADATA HEALTH SCORE: "
                f"{score} / 100"
            )
        )

        result_url.config(
            text=response.url
        )

        result_status.config(
            text=current_status
        )

        result_time.config(
            text=extracted_time
        )

        result_response.config(
            text=f"{elapsed:.2f}s"
        )

        result_length.config(
            text=f"{len(title)} chars"
        )

        success_description.config(
            text="The webpage metadata was extracted successfully."
        )

        set_status(
            "Extraction completed successfully.",
            "ready"
        )

    except requests.exceptions.Timeout:

        page_title.config(
            text="Request timed out"
        )

        page_description.config(
            text="The webpage took too long to respond."
        )

        metadata_score_label.config(
            text="METADATA HEALTH SCORE: — / 100"
        )

        result_status.config(
            text="TIMEOUT"
        )

        set_status(
            "Request timed out.",
            "error"
        )

    except requests.exceptions.SSLError:

        page_title.config(
            text="SSL connection failed"
        )

        page_description.config(
            text="A secure connection could not be established."
        )

        metadata_score_label.config(
            text="METADATA HEALTH SCORE: — / 100"
        )

        result_status.config(
            text="SSL ERROR"
        )

        set_status(
            "SSL connection failed.",
            "error"
        )

    except requests.exceptions.ConnectionError:

        page_title.config(
            text="Connection failed"
        )

        page_description.config(
            text="Unable to establish a connection."
        )

        metadata_score_label.config(
            text="METADATA HEALTH SCORE: — / 100"
        )

        result_status.config(
            text="CONNECTION FAILED"
        )

        set_status(
            "Unable to connect to the webpage.",
            "error"
        )

    except requests.exceptions.RequestException as error:

        page_title.config(
            text="Request failed"
        )

        page_description.config(
            text="The webpage could not be accessed."
        )

        metadata_score_label.config(
            text="METADATA HEALTH SCORE: — / 100"
        )

        result_status.config(
            text="REQUEST FAILED"
        )

        set_status(
            "Unable to access the webpage.",
            "error"
        )

        print("Request error:", error)

    except Exception as error:

        page_title.config(
            text="Extraction failed"
        )

        page_description.config(
            text="An unexpected error occurred."
        )

        metadata_score_label.config(
            text="METADATA HEALTH SCORE: — / 100"
        )

        result_status.config(
            text="ERROR"
        )

        set_status(
            "An unexpected error occurred.",
            "error"
        )

        print("Unexpected error:", error)


# ============================================================
# SAVE REPORT
# ============================================================

def save_report():

    if not current_title:

        messagebox.showwarning(
            "No Extraction Result",
            "Please extract webpage metadata before saving a report."
        )

        return

    try:

        reports_folder = os.path.join(
            os.path.dirname(
                os.path.abspath(__file__)
            ),
            "reports"
        )

        os.makedirs(
            reports_folder,
            exist_ok=True
        )

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = (
            f"webpage_metadata_{timestamp}.txt"
        )

        filepath = os.path.join(
            reports_folder,
            filename
        )

        report = (
            "WEBPAGE METADATA EXTRACTION REPORT\n"
            "===================================\n\n"

            f"URL:\n{current_url}\n\n"

            f"PAGE TITLE:\n{current_title}\n\n"

            f"META DESCRIPTION:\n"
            f"{current_description or 'No description found'}\n\n"

            f"HTTP STATUS:\n{current_status}\n\n"

            f"RESPONSE TIME:\n"
            f"{current_response_time}\n\n"

            f"TITLE LENGTH:\n"
            f"{current_title_length} characters\n\n"

            f"METADATA HEALTH SCORE:\n"
            f"{current_score} / 100\n\n"

            f"EXTRACTED ON:\n"
            f"{current_extracted}\n"
        )

        with open(
            filepath,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(report)

        set_status(
            "Report saved successfully.",
            "ready"
        )

        messagebox.showinfo(
            "Report Saved",
            (
                "Your metadata report has been saved.\n\n"
                f"Location:\n{filepath}"
            )
        )

    except Exception as error:

        set_status(
            "Unable to save the report.",
            "error"
        )

        messagebox.showerror(
            "Save Error",
            f"Unable to save the report.\n\n{error}"
        )


# ============================================================
# CLEAR
# ============================================================

def clear_all():

    global current_title
    global current_description
    global current_url
    global current_status
    global current_extracted
    global current_response_time
    global current_title_length
    global current_score

    current_title = ""
    current_description = ""
    current_url = ""
    current_status = ""
    current_extracted = ""
    current_response_time = ""
    current_title_length = ""
    current_score = ""

    url_entry.delete(
        0,
        tk.END
    )

    page_title.config(
        text="No extraction yet"
    )

    page_description.config(
        text="No description extracted"
    )

    metadata_score_label.config(
        text="METADATA HEALTH SCORE: — / 100"
    )

    result_url.config(
        text="—"
    )

    result_status.config(
        text="—"
    )

    result_time.config(
        text="—"
    )

    result_response.config(
        text="—"
    )

    result_length.config(
        text="—"
    )

    success_description.config(
        text="Enter a webpage URL and click Extract Title."
    )

    set_status(
        "Ready to extract webpage metadata.",
        "ready"
    )

    url_entry.focus()


# ============================================================
# HOVER EFFECT
# ============================================================

def add_hover(widget, normal, hover):

    widget.bind(
        "<Enter>",
        lambda event: widget.config(bg=hover)
    )

    widget.bind(
        "<Leave>",
        lambda event: widget.config(bg=normal)
    )


# ============================================================
# HEADER
# ============================================================

header = tk.Frame(
    root,
    bg=BG
)

header.pack(
    fill="x",
    padx=50,
    pady=(28, 18)
)


logo = tk.Frame(
    header,
    bg=PEACH_SOFT,
    width=64,
    height=64,
    highlightbackground=BORDER,
    highlightthickness=1
)

logo.pack(
    side="left"
)

logo.pack_propagate(False)


logo_icon = tk.Label(
    logo,
    text="◎",
    font=("Segoe UI", 31),
    bg=PEACH_SOFT,
    fg=BROWN_DARK
)

logo_icon.place(
    relx=0.5,
    rely=0.5,
    anchor="center"
)


header_text = tk.Frame(
    header,
    bg=BG
)

header_text.pack(
    side="left",
    padx=16
)


title_label = tk.Label(
    header_text,
    text="WebPage Metadata Extractor",
    font=FONT_TITLE,
    bg=BG,
    fg=TEXT_DARK
)

title_label.pack(
    anchor="w"
)


subtitle_label = tk.Label(
    header_text,
    text="Automated webpage title and metadata extraction",
    font=FONT_SUBTITLE,
    bg=BG,
    fg=TEXT_SECONDARY
)

subtitle_label.pack(
    anchor="w",
    pady=(4, 0)
)


status_card = tk.Frame(
    header,
    bg=CARD,
    width=116,
    height=66,
    highlightbackground=BORDER,
    highlightthickness=1
)

status_card.pack(
    side="right"
)

status_card.pack_propagate(False)


status_badge = tk.Label(
    status_card,
    text="●  READY",
    font=("Segoe UI", 9, "bold"),
    bg=GREEN_SOFT,
    fg=GREEN_DARK,
    padx=8,
    pady=4
)

status_badge.pack(
    pady=(10, 2)
)


status_caption = tk.Label(
    status_card,
    text="System Status",
    font=FONT_SMALL,
    bg=CARD,
    fg=TEXT_MUTED
)

status_caption.pack()


# ============================================================
# MAIN
# ============================================================

main = tk.Frame(
    root,
    bg=BG
)

main.pack(
    fill="both",
    expand=True,
    padx=50
)


# ============================================================
# URL CARD
# ============================================================

url_card = tk.Frame(
    main,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

url_card.pack(
    fill="x",
    pady=(0, 16)
)


url_content = tk.Frame(
    url_card,
    bg=CARD
)

url_content.pack(
    fill="x",
    padx=22,
    pady=19
)


url_heading_row = tk.Frame(
    url_content,
    bg=CARD
)

url_heading_row.pack(
    fill="x"
)


url_section_icon = tk.Label(
    url_heading_row,
    text="↗",
    font=("Segoe UI", 16, "bold"),
    bg=PEACH_SOFT,
    fg=BROWN_DARK,
    width=3,
    pady=3
)

url_section_icon.pack(
    side="left"
)


url_heading_text = tk.Frame(
    url_heading_row,
    bg=CARD
)

url_heading_text.pack(
    side="left",
    padx=12
)


url_section_title = tk.Label(
    url_heading_text,
    text="Target Webpage URL",
    font=FONT_SECTION,
    bg=CARD,
    fg=TEXT_DARK
)

url_section_title.pack(
    anchor="w"
)


url_section_description = tk.Label(
    url_heading_text,
    text="Enter a webpage URL to extract its metadata",
    font=FONT_SMALL,
    bg=CARD,
    fg=TEXT_SECONDARY
)

url_section_description.pack(
    anchor="w",
    pady=(2, 0)
)


url_container = tk.Frame(
    url_content,
    bg="#FCF9F5",
    highlightbackground=BORDER_DARK,
    highlightthickness=1
)

url_container.pack(
    fill="x",
    pady=(15, 15)
)


url_icon = tk.Label(
    url_container,
    text="◎",
    font=("Segoe UI", 15),
    bg="#FCF9F5",
    fg=BROWN
)

url_icon.pack(
    side="left",
    padx=(13, 7)
)


url_entry = tk.Entry(
    url_container,
    font=("Segoe UI", 11),
    bg="#FCF9F5",
    fg=TEXT_DARK,
    insertbackground=TEXT_DARK,
    selectbackground=BLUE,
    selectforeground=WHITE,
    relief="flat",
    bd=0
)

url_entry.pack(
    side="left",
    fill="x",
    expand=True,
    ipady=10,
    padx=(0, 13)
)


# ============================================================
# BUTTONS
# ============================================================

buttons_row = tk.Frame(
    url_content,
    bg=CARD
)

buttons_row.pack(
    fill="x"
)


extract_button = tk.Button(
    buttons_row,
    text="↗   EXTRACT TITLE",
    command=extract_title,
    font=("Segoe UI", 9, "bold"),
    bg=BLUE,
    fg=WHITE,
    activebackground=BLUE_HOVER,
    activeforeground=WHITE,
    relief="flat",
    bd=0,
    cursor="hand2",
    padx=18,
    pady=12
)

extract_button.pack(
    side="left",
    fill="x",
    expand=True,
    padx=4
)

add_hover(
    extract_button,
    BLUE,
    BLUE_HOVER
)


save_button = tk.Button(
    buttons_row,
    text="□   SAVE REPORT",
    command=save_report,
    font=("Segoe UI", 9, "bold"),
    bg=GREEN,
    fg=WHITE,
    activebackground=GREEN_DARK,
    activeforeground=WHITE,
    relief="flat",
    bd=0,
    cursor="hand2",
    padx=18,
    pady=12
)

save_button.pack(
    side="left",
    fill="x",
    expand=True,
    padx=4
)

add_hover(
    save_button,
    GREEN,
    GREEN_DARK
)


clear_button = tk.Button(
    buttons_row,
    text="⌫   CLEAR",
    command=clear_all,
    font=("Segoe UI", 9, "bold"),
    bg=PEACH,
    fg=TEXT_DARK,
    activebackground=PEACH_DARK,
    activeforeground=WHITE,
    relief="flat",
    bd=0,
    cursor="hand2",
    padx=18,
    pady=12
)

clear_button.pack(
    side="left",
    fill="x",
    expand=True,
    padx=4
)

add_hover(
    clear_button,
    PEACH,
    PEACH_DARK
)


# ============================================================
# RESULT CARD
# ============================================================

result_card = tk.Frame(
    main,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

result_card.pack(
    fill="both",
    expand=True
)


result_content = tk.Frame(
    result_card,
    bg=CARD
)

result_content.pack(
    fill="both",
    expand=True,
    padx=22,
    pady=19
)


result_heading_row = tk.Frame(
    result_content,
    bg=CARD
)

result_heading_row.pack(
    fill="x"
)


result_section_icon = tk.Label(
    result_heading_row,
    text="▮▮",
    font=("Segoe UI", 10, "bold"),
    bg=PEACH_SOFT,
    fg=BROWN_DARK,
    width=4,
    pady=3
)

result_section_icon.pack(
    side="left"
)


result_heading_text = tk.Frame(
    result_heading_row,
    bg=CARD
)

result_heading_text.pack(
    side="left",
    padx=12
)


result_section_title = tk.Label(
    result_heading_text,
    text="Extraction Result",
    font=FONT_SECTION,
    bg=CARD,
    fg=TEXT_DARK
)

result_section_title.pack(
    anchor="w"
)


result_section_description = tk.Label(
    result_heading_text,
    text="Here is the extracted metadata from the webpage",
    font=FONT_SMALL,
    bg=CARD,
    fg=TEXT_SECONDARY
)

result_section_description.pack(
    anchor="w",
    pady=(2, 0)
)


# ============================================================
# TITLE BOX
# ============================================================

title_box = tk.Frame(
    result_content,
    bg=GREEN_SOFT,
    highlightbackground="#D3E3D0",
    highlightthickness=1
)

title_box.pack(
    fill="x",
    pady=(15, 13)
)


title_inner = tk.Frame(
    title_box,
    bg=GREEN_SOFT
)

title_inner.pack(
    fill="x",
    padx=17,
    pady=14
)


page_title_label = tk.Label(
    title_inner,
    text="PAGE TITLE",
    font=("Segoe UI", 8, "bold"),
    bg=GREEN_SOFT,
    fg=GREEN_DARK
)

page_title_label.pack(
    anchor="w"
)


page_title = tk.Label(
    title_inner,
    text="No extraction yet",
    font=FONT_RESULT,
    bg=GREEN_SOFT,
    fg=TEXT_DARK,
    anchor="w",
    justify="left",
    wraplength=900
)

page_title.pack(
    anchor="w",
    pady=(4, 0)
)


metadata_score_label = tk.Label(
    title_inner,
    text="METADATA HEALTH SCORE: — / 100",
    font=("Segoe UI", 9, "bold"),
    bg=GREEN_SOFT,
    fg=GREEN_DARK
)

metadata_score_label.pack(
    anchor="w",
    pady=(10, 0)
)


description_label = tk.Label(
    title_inner,
    text="META DESCRIPTION",
    font=("Segoe UI", 8, "bold"),
    bg=GREEN_SOFT,
    fg=GREEN_DARK
)

description_label.pack(
    anchor="w",
    pady=(12, 0)
)


page_description = tk.Label(
    title_inner,
    text="No description extracted",
    font=("Segoe UI", 9),
    bg=GREEN_SOFT,
    fg=TEXT_SECONDARY,
    anchor="w",
    justify="left",
    wraplength=900
)

page_description.pack(
    anchor="w",
    pady=(3, 0)
)


# ============================================================
# METADATA CARDS
# ============================================================

metadata_row = tk.Frame(
    result_content,
    bg=CARD
)

metadata_row.pack(
    fill="x"
)


def metadata_card(
    parent,
    icon,
    heading,
    value,
    icon_bg,
    icon_fg
):

    card = tk.Frame(
        parent,
        bg=CARD_SOFT,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    card.pack(
        side="left",
        fill="both",
        expand=True,
        padx=3
    )

    icon_label = tk.Label(
        card,
        text=icon,
        font=("Segoe UI", 13, "bold"),
        bg=icon_bg,
        fg=icon_fg,
        width=3,
        pady=5
    )

    icon_label.pack(
        side="left",
        padx=(9, 7),
        pady=9
    )

    text_frame = tk.Frame(
        card,
        bg=CARD_SOFT
    )

    text_frame.pack(
        side="left",
        fill="x",
        expand=True,
        pady=9,
        padx=(0, 7)
    )

    heading_label = tk.Label(
        text_frame,
        text=heading,
        font=FONT_SMALL,
        bg=CARD_SOFT,
        fg=TEXT_MUTED
    )

    heading_label.pack(
        anchor="w"
    )

    value_label = tk.Label(
        text_frame,
        text=value,
        font=("Segoe UI", 8, "bold"),
        bg=CARD_SOFT,
        fg=TEXT_DARK,
        anchor="w",
        justify="left"
    )

    value_label.pack(
        anchor="w",
        pady=(3, 0)
    )

    return value_label


result_url = metadata_card(
    metadata_row,
    "↗",
    "URL",
    "—",
    PURPLE_SOFT,
    PURPLE
)


result_status = metadata_card(
    metadata_row,
    "✓",
    "HTTP STATUS",
    "—",
    GREEN_SOFT,
    GREEN_DARK
)


result_time = metadata_card(
    metadata_row,
    "◷",
    "EXTRACTED ON",
    "—",
    PEACH_SOFT,
    PEACH_DARK
)


result_response = metadata_card(
    metadata_row,
    "≈",
    "RESPONSE TIME",
    "—",
    "#94B6DF",
    BROWN
)


result_length = metadata_card(
    metadata_row,
    "Aa",
    "TITLE LENGTH",
    "—",
    PURPLE_SOFT,
    PURPLE
)


# ============================================================
# STATUS MESSAGE
# ============================================================

success_box = tk.Frame(
    result_content,
    bg="#F3F7EE",
    highlightbackground="#D6E3D0",
    highlightthickness=1
)

success_box.pack(
    fill="x",
    pady=(15, 0)
)


status_icon = tk.Label(
    success_box,
    text="✓",
    font=("Segoe UI", 12, "bold"),
    bg=GREEN,
    fg=WHITE,
    width=2
)

status_icon.pack(
    side="left",
    padx=(12, 9),
    pady=10
)


status_text_frame = tk.Frame(
    success_box,
    bg="#F3F7EE"
)

status_text_frame.pack(
    side="left",
    pady=9
)


status_message = tk.Label(
    status_text_frame,
    text="Ready to extract webpage metadata.",
    font=("Segoe UI", 8, "bold"),
    bg="#F3F7EE",
    fg=GREEN_DARK
)

status_message.pack(
    anchor="w"
)


success_description = tk.Label(
    status_text_frame,
    text="Enter a webpage URL and click Extract Title.",
    font=("Segoe UI", 8),
    bg="#F3F7EE",
    fg=TEXT_SECONDARY
)

success_description.pack(
    anchor="w",
    pady=(2, 0)
)


# ============================================================
# FOOTER
# ============================================================

footer = tk.Frame(
    root,
    bg=BG
)

footer.pack(
    fill="x",
    padx=50,
    pady=(12, 18)
)


footer_left = tk.Label(
    footer,
    text="Python   •   Requests   •   BeautifulSoup   •   Tkinter",
    font=FONT_SMALL,
    bg=BG,
    fg=TEXT_SECONDARY
)

footer_left.pack(
    side="left"
)


footer_right = tk.Label(
    footer,
    text="Web Metadata Utility",
    font=("Segoe UI", 8, "bold"),
    bg=BG,
    fg=BROWN
)

footer_right.pack(
    side="right"
)


# ============================================================
# KEYBOARD SHORTCUTS
# ============================================================

root.bind(
    "<Return>",
    lambda event: extract_title()
)

root.bind(
    "<Control-l>",
    lambda event: (
        url_entry.focus(),
        url_entry.selection_range(0, tk.END)
    )
)


# ============================================================
# START APPLICATION
# ============================================================

url_entry.focus()

set_status(
    "Ready to extract webpage metadata.",
    "ready"
)

root.mainloop()