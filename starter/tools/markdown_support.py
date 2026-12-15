"""Documented Markdown subset: ATX headings, fences, links, JSON sections."""
from dataclasses import dataclass
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from common import ContractError, strict_object

FENCE = re.compile(r'^ {0,3}(\x60{3,}|~{3,})(.*)$')
HEADING = re.compile(r'^ {0,3}(#{1,6})[ \t]+(.*?)[ \t]*$')
LABEL = r'(?:\\[^\n]|[^\[\]\\\n])+'
# A title is a delimited token. Arbitrary trailing prose can contain links.
TITLE = r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\((?:\\.|[^()\\])*\))"""
OPTIONAL_TITLE = r'(?:[ \t]+' + TITLE + r')?[ \t]*'
# Simple paths may contain paired parentheses, e.g. result(2).md.
DESTINATION = r'(<[^>\n]+>|(?:[^\s()<>]|\([^\s()<>]*\))+)'
LINK = re.compile(r'\[(' + LABEL + r'|)\]\([ \t]*' + DESTINATION + OPTIONAL_TITLE + r'\)')
REFERENCE = re.compile(r'^ {0,3}\[(' + LABEL + r')\]:[ \t]*(<[^>\n]+>|[^\s<>]+)' + OPTIONAL_TITLE)
REF_USE = re.compile(r'\[(' + LABEL + r'|)\](?:\[(' + LABEL + r')?\])?')


def escaped(text, start):
    index = start
    while index and text[index - 1] == '\\':
        index -= 1
    return (start - index) % 2 != 0


def code_spans(text, start=0):
    """Same-line, matching backtick runs. Opening escapes are literal."""
    runs = list(re.finditer(r'\x60+', text[start:]))
    next_same, last = {}, {}
    for i in range(len(runs) - 1, -1, -1):
        length = len(runs[i].group())
        next_same[i] = last.get(length)
        last[length] = i
    i = 0
    while i < len(runs):
        opening = runs[i].start() + start
        closing = next_same[i]
        if escaped(text, opening) or closing is None:
            i += 1
            continue
        yield opening, runs[closing].end() + start
        i = closing + 1


def code_mask(text):
    """Preserve positions and boundaries, unlike deleting code spans."""
    mask = list(text)
    for begin, end in code_spans(text):
        mask[begin:end] = '\x01' * (end - begin)
    return ''.join(mask)


def reference_key(label):
    return ' '.join(label.split()).casefold()


def link_uses(text, definitions):
    """Return (start, end, display label, destination) for actual uses."""
    masked = code_mask(text)
    position = 0
    while position < len(text):
        start = masked.find('[', position)
        if start < 0:
            break
        position = start + 1
        # A real image consumes its complete token but has no link edge.
        image = start > 0 and text[start - 1] == '!' and not escaped(text, start - 1)
        if escaped(text, start):
            continue
        match = LINK.match(masked, start)
        if match:
            position = match.end()
            if not image and '\x01' not in match[2]:
                yield start, position, text[match.start(1):match.end(1)], match[2]
            continue
        match = REF_USE.match(masked, start)
        if not match:
            continue
        label = text[match.start(1):match.end(1)]
        key = text[match.start(2):match.end(2)] if match[2] is not None else label
        raw = definitions.get(reference_key(key))
        # Undefined reference syntax remains text; do not consume a second
        # bracket that might itself start a valid inline link.
        if raw is not None:
            position = match.end()
            if not image and (match[2] is not None or text[position:position + 1] != '('):
                yield start, position, label, raw


def strip_comments(line, in_comment):
    """Remove HTML comments outside same-line code spans, retaining text."""
    chunks = []
    pos = 0
    while pos < len(line):
        if in_comment:
            end = line.find('-->', pos)
            if end < 0:
                break
            pos = end + 3
            in_comment = False
            continue
        start = line.find('<!--', pos)
        code = next(code_spans(line, pos), None)
        if code is not None and (start < 0 or code[0] < start):
            chunks.append(line[pos:code[1]])
            pos = code[1]
        elif start >= 0:
            chunks.append(line[pos:start])
            pos = start + 4
            in_comment = True
        else:
            chunks.append(line[pos:])
            break
    return ''.join(chunks), in_comment


@dataclass(frozen=True)
class Heading:
    line: int
    level: int
    title: str


@dataclass(frozen=True)
class Fence:
    start: int
    end: int
    info: str
    content: str


class Markdown:
    def __init__(self, content):
        self.lines = content.splitlines()
        self.headings = []
        self.fences = []
        self.visible = []
        self.prose = []  # outside fences/comments, retaining inline code
        self.unclosed_fence = None
        active = None
        comment = False
        for line_no, line in enumerate(self.lines, 1):
            marker = FENCE.match(line)
            if active:
                start, token, info, body = active
                if (marker and marker[1][0] == token[0]
                        and len(marker[1]) >= len(token) and not marker[2].strip()):
                    self.fences.append(Fence(start, line_no, info, '\n'.join(body)))
                    active = None
                else:
                    body.append(line)
                continue
            # Ignore HTML comments outside inline code, including multi-line comments.
            remainder, comment = strip_comments(line, comment)
            marker = FENCE.match(remainder)
            if marker and not (marker[1][0] == '\x60' and '\x60' in marker[2]):
                active = (line_no, marker[1], marker[2].strip(), [])
                continue
            heading = HEADING.match(remainder)
            if heading:
                title = re.sub(r'[ \t]+#+[ \t]*$', '', heading[2]).strip()
                self.headings.append(Heading(line_no, len(heading[1]), title))
            self.prose.append((line_no, remainder))
            self.visible.append((line_no, code_mask(remainder).replace('\x01', '')))
        if active:
            self.unclosed_fence = active[0]

    def section(self, title, level=2):
        matches = [h for h in self.headings if h.level == level and h.title == title]
        if len(matches) != 1:
            raise ContractError(f'expected exactly one section {"#" * level} {title}')
        head = matches[0]
        end = next((h.line for h in self.headings
                    if h.line > head.line and h.level <= level), len(self.lines) + 1)
        return head.line, end

    def json_section(self, title, level=2):
        start, end = self.section(title, level)
        if self.unclosed_fence is not None and start < self.unclosed_fence < end:
            raise ContractError(f'{title}: unclosed fence')
        blocks = [b for b in self.fences if start < b.start < end]
        if len(blocks) != 1 or blocks[0].info != 'json' or blocks[0].end >= end:
            raise ContractError(f'{title}: expected one fenced json object')
        try:
            return strict_object(blocks[0].content)
        except ContractError as exc:
            raise ContractError(f'{title}:{blocks[0].start}: {exc}') from exc

    def metadata(self):
        if (len(self.headings) < 2 or self.headings[0].level != 1
                or self.headings[1].level != 2 or self.headings[1].title != 'Metadata'
                or sum(h.level == 1 for h in self.headings) != 1
                or any(line.strip() for line in self.lines[:self.headings[0].line - 1])
                or any(line.strip() for line in self.lines[self.headings[0].line:
                                                           self.headings[1].line - 1])):
            raise ContractError('record must begin with H1 and ## Metadata')
        return self.json_section('Metadata')

    def reference_definitions(self):
        for line, text in self.prose:
            match = REFERENCE.fullmatch(text)
            if match:
                yield line, reference_key(match[1]), match[2]

    def link_uses(self):
        """Actual link usage lines, not the positions of their definitions."""
        definitions, definition_lines = {}, set()
        for line, key, raw in self.reference_definitions():
            definitions.setdefault(key, raw)
            definition_lines.add(line)
        for line, text in self.prose:
            if line not in definition_lines:
                for _, _, _, raw in link_uses(text, definitions):
                    yield line, raw

    def destinations(self):
        # Documentation checks also validate definitions, even unused ones.
        yield from self.link_uses()
        for line, _, raw in self.reference_definitions():
            yield line, raw

    def heading_anchors(self):
        used = set()
        definitions = {}
        for _, key, raw in self.reference_definitions():
            definitions.setdefault(key, raw)
        for heading in self.headings:
            # This is a documented subset, not a GitHub renderer.
            title = heading.title
            for begin, end, label, _ in sorted(link_uses(title, definitions), reverse=True):
                title = title[:begin] + label + title[end:]
            slug = re.sub(r'[^\w\s-]', '', title.lower())
            slug = re.sub(r'\s+', '-', slug.strip())
            if not slug:
                continue
            candidate = slug
            number = 1
            while candidate in used:
                candidate = f'{slug}-{number}'
                number += 1
            used.add(candidate)
            yield heading, candidate

    def anchors(self):
        return {slug for _, slug in self.heading_anchors()}


def visible_lines(content):
    yield from Markdown(content).visible


def local_link(root, source, raw, *, reject_symlinks=False, prospective=None):
    """Resolve ordinary local paths, including same-document fragments.

    Return (target, fragment); remote URLs are (None, ''). Root containment
    applies after percent decoding and symlink resolution.
    """
    url = raw.strip('<>')
    if re.match(r'^[A-Za-z]:', url) or url.startswith(('\\\\', '/')) and not url.startswith('//'):
        raise ContractError('absolute local path is not portable')
    try:
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc:
            return None, ''
        path = unquote(parsed.path, errors='strict')
        fragment = unquote(parsed.fragment, errors='strict')
        if '\x00' in path or '\\' in path or path.startswith('/') or re.match(r'^[A-Za-z]:', path):
            raise ContractError('absolute or nonportable local path')
        if not path and not fragment:
            return None, ''
        unresolved = source.parent / path if path else source
        if reject_symlinks:
            # Check before resolve erases symlink components, including aliases
            # inside root. Relative parent traversal is allowed within root.
            for component in (*reversed(unresolved.parents), unresolved):
                if component.is_symlink():
                    raise ContractError(f'{component}: symlink is not a managed path')
        target = unresolved.resolve()
        if not target.is_relative_to(root):
            raise ContractError('link escapes project root')
        if not target.exists() and target != prospective:
            raise ContractError('missing target')
        if target.is_dir() and (target / 'README.md').is_file():
            readme = target / 'README.md'
            if reject_symlinks and readme.is_symlink():
                raise ContractError(f'{readme}: symlink is not a managed path')
            target = readme.resolve()
            if not target.is_relative_to(root):
                raise ContractError('link escapes project root')
        return target, fragment
    except (UnicodeError, RuntimeError) as exc:
        raise ContractError(f'invalid local link: {exc}') from exc


def local_destination(root, source, raw):
    return local_link(root, source, raw)[0]


def supported_anchor(fragment):
    return bool(re.fullmatch(r'[\w-]+', fragment))
