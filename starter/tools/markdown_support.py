"""Documented Markdown subset: ATX headings, fences, links, JSON sections."""
from dataclasses import dataclass
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from common import ContractError, strict_object

FENCE = re.compile(r'^ {0,3}(\x60{3,}|~{3,})(.*)$')
HEADING = re.compile(r'^ {0,3}(#{1,6})[ \t]+(.*?)[ \t]*$')
INLINE_CODE = re.compile(r'(\x60+).*?\1')
LINK = re.compile(r'(?<!!)\[[^\]\n]+\]\(\s*(<[^>\n]+>|[^\s()]+)(?:\s+[^\n)]*)?\s*\)')
REFERENCE = re.compile(r'^ {0,3}\[[^\]\n]+\]:\s*(<[^>\n]+>|\S+)')
COMMENT = re.compile(r'<!--.*?(?:-->|$)')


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
            # Ignore HTML comments (including multi-line comments).
            remainder = line
            if comment:
                if '-->' not in remainder:
                    continue
                remainder = remainder.split('-->', 1)[1]
                comment = False
            if '<!--' in remainder:
                prefix, suffix = remainder.split('<!--', 1)
                while '-->' in suffix:
                    prefix += suffix.split('-->', 1)[1]
                    if '<!--' not in prefix:
                        remainder = prefix
                        break
                    prefix, suffix = prefix.split('<!--', 1)
                else:
                    remainder = prefix
                    comment = True
            marker = FENCE.match(remainder)
            if marker and not (marker[1][0] == '\x60' and '\x60' in marker[2]):
                active = (line_no, marker[1], marker[2].strip(), [])
                continue
            heading = HEADING.match(remainder)
            if heading:
                title = re.sub(r'[ \t]+#+[ \t]*$', '', heading[2]).strip()
                self.headings.append(Heading(line_no, len(heading[1]), title))
            self.visible.append((line_no, INLINE_CODE.sub('', remainder)))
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
                or any(line.strip() for line in self.lines[:self.headings[0].line - 1])
                or any(line.strip() for line in self.lines[self.headings[0].line:
                                                           self.headings[1].line - 1])):
            raise ContractError('record must begin with H1 and ## Metadata')
        return self.json_section('Metadata')

    def destinations(self):
        for line, text in self.visible:
            for m in LINK.finditer(text):
                yield line, m[1]
            m = REFERENCE.match(text)
            if m:
                yield line, m[1]

    def anchors(self):
        used = set()
        for heading in self.headings:
            # This is a documented subset, not a GitHub renderer.
            title = LINK.sub(lambda m: m[0].split('](', 1)[0][1:], heading.title)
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
        return used


def visible_lines(content):
    yield from Markdown(content).visible


def local_link(root, source, raw):
    """Resolve ordinary local paths, including same-document fragments.

    Return (target, fragment); remote URLs are (None, ''). Root containment
    applies after percent decoding and symlink resolution.
    """
    url = raw.strip('<>')
    if re.match(r'^[A-Za-z]:[\\/]', url) or url.startswith(('\\\\', '/')) and not url.startswith('//'):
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
        target = (source.parent / path).resolve() if path else source.resolve()
        if not target.is_relative_to(root):
            raise ContractError('link escapes project root')
        if not target.exists():
            raise ContractError('missing target')
        if target.is_dir() and (target / 'README.md').is_file():
            target = (target / 'README.md').resolve()
            if not target.is_relative_to(root):
                raise ContractError('link escapes project root')
        return target, fragment
    except (UnicodeError, RuntimeError) as exc:
        raise ContractError(f'invalid local link: {exc}') from exc


def local_destination(root, source, raw):
    return local_link(root, source, raw)[0]


def supported_anchor(fragment):
    return bool(re.fullmatch(r'[\w-]+', fragment))
