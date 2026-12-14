import copy
import json
import re
import unicodedata
from dataclasses import dataclass, field, asdict
from pathlib import Path

from . import APP_VERSION

PROJECT_FILE = "ThemeProject.json"
# Needs Menu Theme Framework 1.0.3 (logo.hidden). On since the MTF 1.0.3 release.
EMIT_HIDE_LOGO = True
# Needs Menu Theme Framework 1.0.3 (menu.textColor, menu.textColorInverted). On since the MTF 1.0.3 release.
EMIT_TEXT_COLOUR = True
# Needs Menu Theme Framework 1.0.3 (card outline colour, carouselBar, credits links). On since the MTF 1.0.3 release.
EMIT_MTF_103 = True
# Needs Menu Theme Framework 1.0.4 (cards.look.borderColor). On since the MTF 1.0.4 release.
EMIT_MTF_104 = True
BUTTON_IDS = ["LATESTSAVE", "SOLO", "COOP", "MULTIPLAYER", "OPTIONS", "MODS",
              "WORKSHOP", "TUTORIAL", "CREDITS", "EXIT", "LOAD"]
# id -> (display name, translation suffix)
LAYOUTS = {
    "rail": ("Zomboid (vanilla list)", "LayoutRail", "Zomboid"),
    **({"raised": ("Raised", "LayoutRaised", "Raised")} if EMIT_MTF_103 else {}),
    "left": ("Stacked", "LayoutLeft", "Stacked"),
    "strip": ("Strip", "LayoutStrip", "Strip"),
    "carousel": ("Carousel", "LayoutCarousel", "Carousel"),
    "cards_wide": ("Horizontal Cards", "LayoutCardsWide", "Horizontal Cards"),
    "cards_vertical": ("Vertical Cards", "LayoutCardsVertical", "Vertical Cards"),
}
TRANSITIONS = [("slide", "Horizontal Slide"), ("slidedown", "Vertical Slide"), ("fade", "Fade")]


@dataclass
class Track:
    path: str = ""
    title: str = ""
    length_ms: int = 0


@dataclass
class Clip:
    video: str = ""
    still: str = ""
    sound: str = ""
    width: int = 1920
    height: int = 1080
    length_ms: int = 0
    sound_volume: int = 100
    restart_video: bool = False
    restart_sound: bool = False


@dataclass
class Font:
    file: str = ""                    # .ttf/.otf converted to the game's bitmap font format when building
    name: str = ""                    # shown in the Button Font choice (empty = the file name)
    scale: int = 100                  # % - every font is drawn at a different visual size
    license: str = ""                 # licence text file shipped next to the font (optional)


@dataclass
class CreditLink:
    role: str = ""      # the credits heading the link sits under
    text: str = ""
    url: str = ""       # https:// only
    image: str = ""     # optional picture shown instead of a text link


@dataclass
class Theme:
    # identity
    name: str = "My Menu Theme"
    theme_id: str = "MyMenuTheme"
    prefix: str = "MMT"
    auto_ids: bool = True
    id_scheme: int = 1
    author: str = ""
    author_tag: str = ""
    description: str = "A main menu Theme for Menu Theme Framework."
    mod_version: str = "1.0.0"
    version_min: str = "42.19.0"
    poster: str = ""
    icon: str = ""
    # backgrounds
    backgrounds: list = field(default_factory=list)
    hold_ms: int = 8000
    transition_ms: int = 450
    transition_style: str = "slide"
    no_transition: bool = False       # True = images change instantly, no animation
    drift: bool = False
    drift_px: int = 30
    zoom: bool = False                # the picture slowly zooms in and back out while it is shown
    zoom_pct: int = 8                 # how far it zooms, in percent
    image_scale: int = 100            # the pictures are drawn this many percent of the screen fit (100 to 150), cropped
    seamless_slide: bool = True       # slide styles: the old picture leaves while the new one arrives (no black between)
    # logo / layout
    logo: str = ""
    logo_alt: str = ""
    logo_scale: int = 100             # % of the logo image's own size
    logo_slide: bool = False          # logo slides down a little while it fades in (off: a plain fade)
    logo_hidden: bool = False         # the Theme's default: no main menu logo (the player can still turn it on)
    logo_stroke: bool = False         # a stroke around the logo
    logo_stroke_color: str = "#000000"
    logo_stroke_width: int = 2        # pixels at 1080p, 1 to 10
    buttons_instant: bool = False     # True = menu buttons appear without fade-in
    logo_place: str = "default"       # default | custom
    logo_anchor: str = "left"         # left | centre | right: which part of the logo logo_x is (logo_y is always its top)
    logo_x: int = 60
    logo_y: int = 40
    options_icon: str = ""
    stacked_offset_x: int = 0         # Stacked Horizontal Button Offset, pixels at 1080p
    layouts: list = field(default_factory=lambda: ["rail", *(["raised"] if EMIT_MTF_103 else []), "left", "strip", "carousel", "cards_wide", "cards_vertical"])
    default_layout: str = "cards_wide"
    strip: str = ""
    arrow_h: str = ""
    arrow_v: str = ""
    list_highlight: str = "default"   # default | white | caption
    # cards
    caption: str = ""
    caption_tint_on: bool = False
    caption_tint: str = "#000000"
    highlight_tint_on: bool = False   # colour of the hover highlight (only with list_highlight = caption)
    highlight_tint: str = "#ffffff"
    text_tint_on: bool = False        # colour of the button text
    text_tint: str = "#ffffff"
    text_inverted_on: bool = False    # colour the text turns on the white box (only with list_highlight = white)
    text_inverted: str = "#000000"
    hover_box_on: bool = False        # colour and opacity of the hover box (Inverted Hover list, Strip, Carousel)
    hover_box: str = "#ffffff"
    hover_box_alpha: int = 100        # % opacity
    outline_tint_on: bool = False     # colour of the selected card's outline
    outline_tint: str = "#ffffff"
    border_tint_on: bool = False      # colour of the card's own border
    border_tint: str = "#000000"
    carousel_bar: bool = False        # the strip's bar behind the Carousel
    card_default: str = ""
    cards: dict = field(default_factory=dict)
    # menu button fonts (the first one is used until the player picks another in Menu Theme Settings)
    fonts: list = field(default_factory=list)
    # audio
    tracks: list = field(default_factory=list)
    repeat_one: bool = False
    music_sequential: str = ""         # "" not offered, "offer", "default" or "force"
    music_volume: int = 50
    video_volume: int = 50
    logo_fade_ms: int = 1000
    # video
    video_mode: str = "random"
    default_bg_mode: str = "images"
    clips: list = field(default_factory=list)
    # texts
    credits_text: str = ""            # manual credits, "# Role" lines followed by their rows
    credit_links: list = field(default_factory=list)   # CreditLink entries
    auto_credits: bool = True         # add the author's name automatically
    auto_music: bool = False          # add the track titles under Music automatically
    auto_fonts: bool = False          # add the font names under Fonts automatically
    about: str = ""

    @property
    def mod_id(self):
        return self.theme_id + ("_42" if self.id_scheme == 2 else "B42")

    # the first font, for the single-font editor of the desktop tool (a project may carry several)
    @property
    def font_file(self):
        return self.fonts[0].file if self.fonts else ""

    @font_file.setter
    def font_file(self, value):
        if value:
            if not self.fonts:
                self.fonts.append(Font())
            self.fonts[0].file = value
        elif self.fonts:
            self.fonts.pop(0)

    @property
    def font_name(self):
        return self.fonts[0].name if self.fonts else ""

    @font_name.setter
    def font_name(self, value):
        if self.fonts:
            self.fonts[0].name = value

    @property
    def font_scale(self):
        return self.fonts[0].scale if self.fonts else 100

    @font_scale.setter
    def font_scale(self, value):
        if self.fonts:
            self.fonts[0].scale = value

    @property
    def font_license(self):
        return self.fonts[0].license if self.fonts else ""

    @font_license.setter
    def font_license(self, value):
        if self.fonts:
            self.fonts[0].license = value


LOGO_ANCHORS = ("left", "centre", "right")


def logo_anchor(t):
    return t.logo_anchor if t.logo_anchor in LOGO_ANCHORS else "left"


def logo_anchor_offset(anchor, width):
    """How far left of the logo_x point the logo's left edge sits, in 1920-design pixels."""
    if anchor == "centre":
        return width / 2.0
    if anchor == "right":
        return width
    return 0.0


def set_logo_anchor(t, anchor, width):
    """Change the anchor without moving the logo on screen: logo_x is recalculated for the new point."""
    left = t.logo_x - logo_anchor_offset(logo_anchor(t), width)
    t.logo_anchor = anchor
    t.logo_x = int(round(left + logo_anchor_offset(anchor, width)))


def slug(text, default="Theme"):
    s = re.sub(r"[^A-Za-z0-9]+", " ", text).title().replace(" ", "")
    if not s:
        s = default
    if s[0].isdigit():
        s = "T" + s
    return s


def auto_prefix(name):
    words = re.findall(r"[A-Za-z0-9]+", name)
    p = "".join(w[0] for w in words).upper()[:4]
    if len(p) < 3:
        p = (slug(name)[:3] or "THM").upper()
    if p[0].isdigit():
        p = "T" + p
    return p


AUTHOR_PART_MAX = 12
NAME_PART_MAX = 24
AUTHOR_ID_RE = r"[a-z][a-z0-9]{0,11}_[a-z0-9]{1,24}"
AUTHOR_PREFIX_RE = r"(?=.{2,37}$)[a-z][a-z0-9]*(_[a-z0-9]+)*"


def id_part(text, limit):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", text).lower())[:limit]


def author_part(t):
    a = id_part(t.author_tag.strip() or t.author, AUTHOR_PART_MAX)
    if a and a[0].isdigit():
        a = ("a" + a)[:AUTHOR_PART_MAX]
    return a


def author_cut_note(t):
    if t.id_scheme != 2:
        return ""
    source = t.author_tag.strip() or t.author
    full = id_part(source, 1000)
    if len(full) <= AUTHOR_PART_MAX:
        return ""
    what = "Your tag is" if t.author_tag.strip() else "Your Author name is"
    return (f'{what} longer than {AUTHOR_PART_MAX} letters, so the Theme ID uses "{author_part(t)}". '
            "Type a shorter tag here to choose your own.")


def file_name(t, name):
    return name.lower() if t.id_scheme == 2 else name


def apply_auto_ids(t):
    if not t.auto_ids:
        return
    if t.id_scheme == 2:
        author, name = author_part(t), id_part(t.name, NAME_PART_MAX)
        t.theme_id = f"{author}_{name}" if author and name else ""
        t.prefix = t.theme_id
    else:
        t.theme_id = slug(t.name)
        t.prefix = auto_prefix(t.name)


def new_project():
    return Theme(id_scheme=2, theme_id="", prefix="")


def sanitize_stem(text):
    s = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return s or "File"


# ---- credits ------------------------------------------------------------------------

def parse_credits(text):
    """'# Role' lines start a group, every other non-empty line is a row of the current group."""
    groups, cur = [], None
    for line in (text or "").splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            cur = {"header": s.lstrip("#").strip(), "rows": []}
            groups.append(cur)
        else:
            if cur is None:
                cur = {"header": "", "rows": []}
                groups.append(cur)
            cur["rows"].append(s)
    return [g for g in groups if g["header"] or g["rows"]]


BUILDER_CREDIT = "JFlowersB & ObnoxiouslyNoxious"


def credit_header(text):
    """'music', 'Music:' -> 'music:'  (the game shows the header exactly as written)."""
    h = (text or "").strip().rstrip(":").strip()
    return h + ":" if h else ""


def final_credit_groups(t):
    """Credits exactly as they will be written into the mod: automatic part + manual part, merged by role."""
    groups = []

    def add(header, rows):
        header = credit_header(header)
        rows = [r.strip() for r in rows if r and r.strip()]
        if not rows:
            return
        for g in groups:
            if g["header"].lower() == header.lower():
                g["rows"].extend(r for r in rows if r not in g["rows"])
                return
        groups.append({"header": header, "rows": list(dict.fromkeys(rows))})

    if t.auto_credits:
        add("Theme", [t.author])
    if t.auto_music:
        add("Music", [tr.title or Path(tr.path).stem for tr in t.tracks])
    if t.auto_fonts:
        add("Fonts", [f.name for f in t.fonts if f.file])
    for g in parse_credits(t.credits_text):
        add(g["header"], g["rows"])
    if EMIT_MTF_103:
        for i, link in enumerate(t.credit_links):
            entry = {"index": i, "text": link.text.strip(), "url": link.url.strip(), "image": link.image}
            if not (entry["text"] or entry["url"] or entry["image"]):
                continue
            header = credit_header(link.role or "Links")
            group = next((g for g in groups if g["header"].lower() == header.lower()), None)
            if group is None:
                group = {"header": header, "rows": []}
                groups.append(group)
            group.setdefault("links", []).append(entry)
    add("Menu Theme Builder", [BUILDER_CREDIT])
    return groups


def stamp_text():
    return f"Built with Menu Theme Builder (Version {APP_VERSION})"


BUILDER_URL = "https://obnox.dev/MenuThemeBuilder"


def stamp_group():
    """The last credits entry: the stamp, as a link to the Builder once MTF 1.0.3 can draw one (older MTF ignores
    links, so until then it stays a plain heading)."""
    if EMIT_MTF_103:
        return {"header": "", "rows": [], "links": [{"index": -1, "text": stamp_text(), "url": BUILDER_URL, "image": ""}]}
    return {"header": stamp_text(), "rows": []}


def credit_screen_groups(t):
    """Everything the Credits tab will show in the game, top to bottom: the Theme's credits (ending with the
    Builder's), Menu Theme Framework's own line, then the About text and the stamp."""
    groups = final_credit_groups(t)
    groups.append({"header": "Menu Theme Framework:", "rows": ["ObnoxiouslyNoxious"]})
    if t.about.strip():
        groups.append({"header": "About this Mod:", "rows": [t.about.strip()]})
    groups.append(stamp_group())
    return groups


# ---- (de)serialisation -------------------------------------------------------------

def map_paths(theme, fn):
    """Return a deep copy of theme with fn applied to every asset path."""
    t = copy.deepcopy(theme)
    for a in ("poster", "icon", "logo", "logo_alt", "options_icon", "strip",
              "arrow_h", "arrow_v", "caption", "card_default"):
        v = getattr(t, a)
        setattr(t, a, fn(v) if v else "")
    for f in t.fonts:
        f.file = fn(f.file) if f.file else ""
        f.license = fn(f.license) if f.license else ""
    t.backgrounds = [fn(p) for p in t.backgrounds]
    t.cards = {k: fn(v) for k, v in t.cards.items() if v}
    for tr in t.tracks:
        tr.path = fn(tr.path) if tr.path else ""
    for link in t.credit_links:
        link.image = fn(link.image) if link.image else ""
    for c in t.clips:
        c.video = fn(c.video) if c.video else ""
        c.still = fn(c.still) if c.still else ""
        c.sound = fn(c.sound) if c.sound else ""
    return t


def save_project(theme, root: Path):
    root = Path(root)

    def rel(p):
        try:
            return Path(p).resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            return str(p)
    data = asdict(map_paths(theme, rel))
    data["builder_version"] = APP_VERSION
    (root / PROJECT_FILE).write_text(json.dumps(data, indent=2), encoding="utf-8")


def _coerce(value, default):
    """A value from a project file, forced to the type of the field's default (or the default itself)."""
    if isinstance(default, bool):
        return value if isinstance(value, bool) else default
    if isinstance(default, int):
        if isinstance(value, bool):
            return default
        try:
            return int(value)
        except (TypeError, ValueError, OverflowError):
            return default
    for kind in (str, list, dict):
        if isinstance(default, kind):
            return value if isinstance(value, kind) else default
    return value


def _build(cls, data):
    base = cls()
    return cls(**{k: _coerce(data[k], getattr(base, k)) for k in cls.__dataclass_fields__ if k in data})


def _dicts(value):
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


def load_project(root: Path):
    root = Path(root)
    data = json.loads((root / PROJECT_FILE).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{PROJECT_FILE} is not a valid project file.")
    tracks = [_build(Track, x) for x in _dicts(data.pop("tracks", []))]
    clips = [_build(Clip, x) for x in _dicts(data.pop("clips", []))]
    fonts = [_build(Font, x) for x in _dicts(data.pop("fonts", []))]
    links = [_build(CreditLink, x) for x in _dicts(data.pop("credit_links", []))]
    if not fonts and isinstance(data.get("font_file"), str) and data["font_file"]:     # a project from before several fonts
        fonts = [Font(file=data["font_file"], name=_coerce(data.get("font_name"), ""),
                      scale=_coerce(data.get("font_scale"), 100), license=_coerce(data.get("font_license"), ""))]
    t = _build(Theme, data)
    t.tracks, t.clips, t.fonts, t.credit_links = tracks, clips, fonts, links
    t.id_scheme = 2 if t.id_scheme == 2 else 1
    t.auto_ids = False
    t.backgrounds = [p for p in t.backgrounds if isinstance(p, str)]
    t.layouts = [i for i in t.layouts if i in LAYOUTS]
    t.cards = {k: v for k, v in t.cards.items() if k in BUTTON_IDS and isinstance(v, str)}

    def absol(p):
        pp = Path(p)
        return str(pp if pp.is_absolute() else (root / pp))
    return map_paths(t, absol)
