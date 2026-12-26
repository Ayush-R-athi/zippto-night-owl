"""Immutable public input allowlist, section ingestion and local LSA search."""
from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re

import numpy as np
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
DOCS = {
    'NIGHT_OWL_REPORT.pdf': 'report',
    'PUBLIC_ANALYSIS_REPORT.md': 'economics',
    'CFO_DECISION_MEMO.md': 'decision',
    'BONUS_ANALYSIS_REPORT.md': 'bonus',
    'BONUS_DAYTIME_COHORT.md': 'cohort',
    'BONUS_FOUR_WEEK_FORECAST.md': 'forecast',
    'BONUS_DATA_READINESS.md': 'quality',
    'COMPETITION_REQUIREMENT_MATRIX.md': 'competition',
    'AI_USAGE.md': 'disclosure',
}
TABLES = ('operations.csv', 'arms.csv', 'bonus_daytime_cohort.csv', 'bonus_night_forecast.csv')
FILES = ['docs/'+n for n in DOCS] + ['analysis/'+n for n in TABLES]
PAGES = ('decision', 'quality', 'economics', 'experiment', 'kpi', 'kpi', 'kpi')


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')
                          if path.suffix != '.pdf' else path.read_bytes()).hexdigest()


def verify():
    expected = json.loads((ROOT/'evidence_manifest.json').read_text('utf8'))
    if set(expected) != set(FILES):
        raise ValueError('Evidence inventory changed')
    for name in FILES:
        path = ROOT/name
        if path.resolve() != path or digest(path) != expected[name]:
            raise ValueError('Unreviewed evidence')
    return expected


@dataclass(frozen=True)
class Passage:
    name: str
    kind: str
    heading: str
    page: int | None
    path: str
    id: str
    topic: str
    version: str
    text: str

    @property
    def citation(self):
        return self.name+' — '+(f'Page {self.page}' if self.page else self.heading)


def blocks(text):
    title = 'Introduction'
    lines = []
    for line in text.splitlines():
        if re.match(r'^#{1,4} ', line):
            if lines and '\n'.join(lines).strip():
                yield title, '\n'.join(lines).strip()
            title, lines = line.lstrip('# '), []
        else:
            lines.append(line)
    if lines and '\n'.join(lines).strip():
        yield title, '\n'.join(lines).strip()


def ingest():
    manifest = verify()
    for name, topic in DOCS.items():
        path = 'docs/'+name
        file = ROOT/path
        if name.endswith('.pdf'):
            pages = PdfReader(file).pages
            if len(pages) != 7:
                raise ValueError('PDF version')
            for i, page in enumerate(pages, 1):
                lines = [' '.join(line.split()) for line in
                         page.extract_text(extraction_mode='layout').splitlines() if line.strip()]
                text = '\n'.join(lines[1:-1])
                if '\ufffd' in text or not text:
                    raise ValueError('Invalid extraction')
                yield Passage(name, 'PDF', lines[1], i, path, f'pdf-{i}', PAGES[i-1], manifest[path], text)
        else:
            for i, (heading, text) in enumerate(blocks(file.read_text('utf8'))):
                tag = {'Free delivery': 'experiment', 'Twelve KPI answers': 'kpi',
                       'Demand planning': 'forecast', 'Daytime behavior': 'cohort',
                       'Actions and limits': 'decision', 'Decision': 'decision'}.get(heading, topic)
                yield Passage(name, 'Markdown', heading, None, path, f'{file.stem}-{i}',
                              tag, manifest[path], text)


GROUPS = ('profit profitability contribution margin loss losses losing profitable economics',
          'orders deliveries volume demand purchases', 'forecast projection predict expected backtest',
          'cohort daytime day buyers users', 'experiment waiver free treatment conversion lift',
          'decision recommendation expansion expand pause cfo', 'duplicate copies deduplication cleaning',
          'risk limitations uncertainty caveats assumptions', 'expenses cost costs fixed expense',
          'confidence bootstrap interval significance uncertainty', 'hour closing close overnight midnight')
STOP = set('a is this was an by if there that of in the to for how with do and are our at from on it were i'.split())


def tokens(text):
    words = [w for w in re.findall('[a-z]+', text.lower()) if w not in STOP]
    return words + ['concept'+str(i) for i, group in enumerate(GROUPS)
                    for _ in range(2) if set(words).intersection(group.split())]


class Index:
    def __init__(self, passages):
        unique = {}
        for p in passages:
            unique.setdefault(' '.join(p.text.lower().split()), p)
        self.docs = tuple(unique.values())
        lists = [tokens((d.heading+' ')*2+d.text) for d in self.docs]
        self.vocab = {w: i for i, w in enumerate(sorted(set().union(*lists)))}
        self.df = np.ones(len(self.vocab))
        counts = np.stack([self.vector(t) for t in lists])
        self.df = np.log((1+len(lists))/(1+(counts > 0).sum(axis=0))) + 1
        self.lex = np.stack([self.vector(t) for t in lists])
        _, _, vt = np.linalg.svd(self.lex, full_matrices=False)
        self.basis = vt[:min(24, max(1, len(lists)*2//3))].T
        self.emb = self.lex @ self.basis
        self.emb /= np.maximum(1e-12, np.linalg.norm(self.emb, axis=1, keepdims=True))

    def vector(self, words):
        v = np.zeros(len(self.vocab))
        for word in words:
            if word in self.vocab:
                v[self.vocab[word]] += 1
        v = np.log1p(v)*self.df
        return v/max(1e-12, np.linalg.norm(v))


    def ranked(self, query, topic=None, section=None):
        """Hybrid scores before thresholding, with a small exact heading bonus."""
        v = self.vector(tokens(query))
        z = v @ self.basis
        scores = .6*(self.emb @ z)/max(1e-12,np.linalg.norm(z)) + .4*(self.lex @ v)
        out = []
        for d, score in zip(self.docs,scores):
            if topic and d.topic != topic or section and d.id != section:
                continue
            overlap = set(tokens(query)) & set(tokens(d.heading))
            out.append((float(score)+min(.06,.02*len(overlap)),d))
        return sorted(out,key=lambda item:item[0],reverse=True)

    def search(self, query, topics=(), k=4):
        v = self.vector(tokens(query))
        z = v @ self.basis
        scores = .6*(self.emb @ z)/max(1e-12, np.linalg.norm(z)) + .4*(self.lex @ v)
        found = []
        for i in np.argsort(-scores):
            p = self.docs[i]
            if scores[i] < .13 or (topics and p.topic not in topics):
                continue
            if any(p.text in d.text or d.text in p.text for d in found):
                continue
            found.append(p)
            if len(found) >= min(5, k):
                break
        return found


@lru_cache(maxsize=1)
def index():
    return Index(ingest())


if __name__ == '__main__':
    print('Verified passages and dimensions', index().emb.shape)
