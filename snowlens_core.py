#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SnowLens Core
Front-end source-map & exposure analysis workbench for authorized testing.

Safety posture:
- Passive / same-origin by default.
- No brute force, no credential attacks, no exploitation payloads.
- Sensitive findings are masked in result evidence by default.
"""

from __future__ import annotations

import base64
import csv
import hashlib
import html
import json
import re
import time
from dataclasses import dataclass, asdict, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Iterable
from urllib.parse import urljoin, urlparse, unquote

try:
    import requests
except ImportError:
    requests = None


MAX_TEXT_BYTES = 2 * 1024 * 1024
MAX_MAP_BYTES = 8 * 1024 * 1024
PRODUCT_NAME = "SnowLens"
PRODUCT_VERSION = "1.1.0"


@dataclass
class ResourceRecord:
    kind: str
    location: str
    status: int = 0
    content_type: str = ""
    size: int = 0
    sha256: str = ""
    parent: str = ""
    notes: str = ""


@dataclass
class SourceFile:
    path: str
    content: str
    map_url: str
    original_index: int = -1


@dataclass
class Finding:
    severity: str
    category: str
    title: str
    source: str
    line: int
    evidence: str
    recommendation: str
    confidence: str = "medium"
    rule_id: str = ""
    cluster: int = 0


@dataclass
class ScanBundle:
    target: str
    started_at: str
    resources: List[ResourceRecord] = field(default_factory=list)
    findings: List[Finding] = field(default_factory=list)
    sources: List[SourceFile] = field(default_factory=list)
    stats: Dict[str, int] = field(default_factory=dict)


@dataclass
class Rule:
    rule_id: str
    name: str
    category: str
    severity: str
    regex: str
    recommendation: str
    flags: int = re.I
    mask: bool = False


class ScriptParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts: List[str] = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "script":
            return
        d = dict(attrs)
        src = d.get("src")
        if src:
            self.scripts.append(src)


def ensure_requests():
    if requests is None:
        raise RuntimeError("Missing dependency: requests. Run: pip install requests")


def same_origin(a: str, b: str) -> bool:
    pa, pb = urlparse(a), urlparse(b)

    def eff_port(p):
        if p.port:
            return p.port
        return 443 if p.scheme.lower() == "https" else 80

    return (
        pa.scheme.lower() == pb.scheme.lower()
        and (pa.hostname or "").lower() == (pb.hostname or "").lower()
        and eff_port(pa) == eff_port(pb)
    )


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def decode_text(data: bytes, encoding: Optional[str] = None) -> str:
    for enc in [encoding, "utf-8", "utf-8-sig", "gb18030", "latin-1"]:
        if not enc:
            continue
        try:
            return data.decode(enc)
        except Exception:
            pass
    return data.decode("utf-8", "replace")


def mask_value(value: str) -> str:
    value = value.strip()
    if len(value) <= 6:
        return "*" * len(value)
    if len(value) <= 12:
        return value[:2] + "*" * (len(value) - 4) + value[-2:]
    return value[:4] + "*" * min(20, len(value) - 8) + value[-4:]


def line_number(text: str, pos: int) -> int:
    return text.count("\n", 0, max(0, pos)) + 1


def compact_evidence(text: str, start: int, end: int, max_len=180) -> str:
    left = max(0, start - 55)
    right = min(len(text), end + 55)
    s = text[left:right].replace("\r", " ").replace("\n", " ").strip()
    s = re.sub(r"\s+", " ", s)
    if len(s) > max_len:
        s = s[:max_len] + "..."
    return s


def builtin_rules() -> List[Rule]:
    return [
        Rule(
            "secret.private_key",
            "Private key material",
            "secret",
            "high",
            r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
            "Remove private keys from client-side assets and rotate the exposed key.",
            mask=True,
        ),
        Rule(
            "secret.jwt",
            "JWT-like token",
            "secret",
            "high",
            r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{6,}\b",
            "Do not embed reusable tokens in front-end assets; revoke/rotate if real.",
            mask=True,
        ),
        Rule(
            "secret.aws_key",
            "AWS access-key-like value",
            "secret",
            "high",
            r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
            "Remove cloud credentials from front-end code and rotate the credential.",
            mask=True,
        ),
        Rule(
            "secret.generic_assignment",
            "Sensitive variable assignment",
            "secret",
            "medium",
            r"""(?ix)
            \b(?:api[_-]?key|client[_-]?secret|access[_-]?token|auth[_-]?token|
            secret|password|passwd|pwd)\b
            \s*[:=]\s*["']([^"']{6,160})["']
            """,
            "Review whether the value is a real secret; keep secrets server-side.",
            mask=True,
        ),
        Rule(
            "pii.email",
            "Email address",
            "pii",
            "low",
            r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
            "Confirm whether personal contact data is intentionally exposed.",
            mask=True,
        ),
        Rule(
            "pii.cn_mobile",
            "Mainland China mobile-number-like value",
            "pii",
            "medium",
            r"(?<!\d)1[3-9]\d{9}(?!\d)",
            "Mask personal phone numbers unless disclosure is required by the business.",
            mask=True,
        ),
        Rule(
            "pii.cn_id",
            "Mainland China ID-number-like value",
            "pii",
            "high",
            r"(?<!\d)\d{17}[0-9Xx](?!\d)",
            "Remove or mask personal identity numbers from front-end resources.",
            mask=True,
        ),
        Rule(
            "infra.private_ip",
            "Private/internal IPv4 address",
            "infrastructure",
            "medium",
            r"\b(?:10\.(?:\d{1,3}\.){2}\d{1,3}|192\.168\.(?:\d{1,3}\.)\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.(?:\d{1,3}\.)\d{1,3})\b",
            "Review whether internal addressing should be exposed to the client.",
        ),
        Rule(
            "infra.localhost",
            "Localhost/development endpoint",
            "infrastructure",
            "medium",
            r"(?i)\b(?:https?|wss?)://(?:localhost|127\.0\.0\.1|\[::1\])(?::\d{1,5})?[^\s\"']*",
            "Remove development-only endpoints from production front-end assets.",
        ),
        Rule(
            "infra.env_host",
            "Test/staging environment hostname",
            "infrastructure",
            "medium",
            r"(?i)\b(?:https?|wss?)://[A-Za-z0-9._-]*(?:stg|stage|staging|test|dev|uat|sit)[A-Za-z0-9._-]*(?::\d+)?[^\s\"']*",
            "Review environment endpoints exposed in production bundles.",
        ),
        Rule(
            "storage.object_url",
            "Object-storage endpoint",
            "infrastructure",
            "low",
            r"(?i)\bhttps?://[A-Za-z0-9._/-]+(?:amazonaws\.com|aliyuncs\.com|myqcloud\.com|qcloud\.com|windows\.net|cloudfront\.net)[^\s\"']*",
            "Review bucket/object permissions and whether the endpoint should be public.",
        ),
        Rule(
            "endpoint.absolute_url",
            "Absolute HTTP endpoint",
            "endpoint",
            "info",
            r"(?i)\bhttps?://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]{5,}",
            "Review exposed service endpoints and remove obsolete/internal references.",
        ),
        Rule(
            "endpoint.websocket",
            "WebSocket endpoint",
            "endpoint",
            "low",
            r"(?i)\bwss?://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]{4,}",
            "Review authentication and origin controls for exposed WebSocket endpoints.",
        ),
        Rule(
            "endpoint.api_path",
            "API-like relative path",
            "endpoint",
            "info",
            r"""(?x)
            ["'](
            /(?:api|apis|rest|graphql|gql|v[1-9]\d*|auth|oauth|login|admin|internal)/
            [A-Za-z0-9_./?=&%{}:\-]{1,220}
            )["']
            """,
            "Review exposed API routes and ensure server-side authorization is enforced.",
        ),
        Rule(
            "debug.console",
            "Console/debug statement",
            "debug",
            "low",
            r"(?m)\bconsole\.(?:log|debug|trace|warn)\s*\(",
            "Remove unnecessary debug output from production bundles.",
        ),
        Rule(
            "debug.sourcemap_comment",
            "Source map reference",
            "sourcemap",
            "medium",
            r"(?m)(?:\/\/[#@]\s*sourceMappingURL=|\/\*[#@]\s*sourceMappingURL=)",
            "Restrict production source-map exposure if source disclosure is not intended.",
        ),
    ]


SOURCE_MAP_RE = re.compile(
    r"(?m)(?://[#@]\s*sourceMappingURL=([^\s]+)|/\*[#@]\s*sourceMappingURL=([^\s*]+)\s*\*/)"
)


def find_source_map_reference(js_text: str) -> Optional[str]:
    matches = list(SOURCE_MAP_RE.finditer(js_text))
    if not matches:
        return None
    m = matches[-1]
    return (m.group(1) or m.group(2) or "").strip()


def parse_inline_source_map(ref: str) -> Optional[bytes]:
    if not ref.startswith("data:"):
        return None
    try:
        header, payload = ref.split(",", 1)
        if ";base64" in header:
            return base64.b64decode(payload)
        return unquote(payload).encode("utf-8")
    except Exception:
        return None


def normalize_source_path(source_root: str, source: str) -> str:
    if source.startswith(("webpack://", "file://", "http://", "https://")):
        return source
    if source_root:
        return str(Path(source_root) / source).replace("\\", "/")
    return source


def analyze_text(
    text: str,
    source: str,
    rules: Optional[List[Rule]] = None,
    max_per_rule: int = 80,
) -> List[Finding]:
    findings: List[Finding] = []
    for rule in rules or builtin_rules():
        try:
            rx = re.compile(rule.regex, rule.flags)
        except re.error:
            continue

        count = 0
        for m in rx.finditer(text):
            if count >= max_per_rule:
                break
            count += 1
            raw = m.group(1) if m.lastindex else m.group(0)
            evidence = mask_value(raw) if rule.mask else compact_evidence(text, m.start(), m.end())

            findings.append(
                Finding(
                    severity=rule.severity,
                    category=rule.category,
                    title=rule.name,
                    source=source,
                    line=line_number(text, m.start()),
                    evidence=evidence,
                    recommendation=rule.recommendation,
                    confidence="high" if rule.category in ("secret", "sourcemap") else "medium",
                    rule_id=rule.rule_id,
                )
            )
    return findings


def dedupe_findings(findings: List[Finding]) -> List[Finding]:
    out = []
    seen = set()
    for f in findings:
        key = (f.rule_id, f.source, f.line, f.evidence)
        if key in seen:
            continue
        seen.add(key)
        out.append(f)
    return out


def cluster_findings(findings: List[Finding]) -> List[Finding]:
    cluster_map: Dict[Tuple[str, str], int] = {}
    next_id = 1
    for f in findings:
        key = (f.category, f.title)
        if key not in cluster_map:
            cluster_map[key] = next_id
            next_id += 1
        f.cluster = cluster_map[key]
    return findings


class SnowLensScanner:
    def __init__(
        self,
        target: str,
        *,
        same_origin_only: bool = True,
        derive_map_name: bool = False,
        fetch_map_sources: bool = False,
        timeout: int = 15,
        max_scripts: int = 50,
        verify_tls: bool = True,
        proxy: Optional[str] = None,
        rules: Optional[List[Rule]] = None,
    ):
        ensure_requests()
        self.target = target
        self.same_origin_only = same_origin_only
        self.derive_map_name = derive_map_name
        self.fetch_map_sources = fetch_map_sources
        self.timeout = timeout
        self.max_scripts = max_scripts
        self.verify_tls = verify_tls
        self.proxy = proxy
        self.rules = rules or builtin_rules()
        self.session = requests.Session()
        if proxy:
            self.session.proxies.update({"http": proxy, "https": proxy})

    def _get(self, url: str, max_bytes: int) -> Tuple[bytes, object]:
        r = self.session.get(
            url,
            timeout=self.timeout,
            verify=self.verify_tls,
            allow_redirects=False,
            stream=True,
            headers={"User-Agent": f"{PRODUCT_NAME}/{PRODUCT_VERSION} authorized-security-analysis"},
        )
        chunks = []
        size = 0
        for chunk in r.iter_content(65536):
            if not chunk:
                continue
            size += len(chunk)
            if size > max_bytes:
                remain = max_bytes - (size - len(chunk))
                if remain > 0:
                    chunks.append(chunk[:remain])
                break
            chunks.append(chunk)
        return b"".join(chunks), r

    def _add_resource(self, bundle, kind, location, data=b"", response=None, parent="", notes=""):
        record = ResourceRecord(
            kind=kind,
            location=location,
            status=getattr(response, "status_code", 0) if response is not None else 0,
            content_type=(getattr(response, "headers", {}) or {}).get("Content-Type", "") if response is not None else "",
            size=len(data),
            sha256=sha256_bytes(data) if data else "",
            parent=parent,
            notes=notes,
        )
        bundle.resources.append(record)
        return record

    def scan(self, progress=None) -> ScanBundle:
        started = time.strftime("%Y-%m-%d %H:%M:%S")
        bundle = ScanBundle(target=self.target, started_at=started)

        target_url = self.target.strip()
        if not target_url.startswith(("http://", "https://")):
            raise ValueError("Target must start with http:// or https://")

        if progress:
            progress("page", f"请求页面 / Fetching page: {target_url}")

        html_bytes, page_resp = self._get(target_url, MAX_TEXT_BYTES)
        self._add_resource(bundle, "page", target_url, html_bytes, page_resp)
        page_text = decode_text(html_bytes, getattr(page_resp, "encoding", None))
        bundle.findings.extend(analyze_text(page_text, target_url, self.rules))

        parser = ScriptParser()
        try:
            parser.feed(page_text)
        except Exception:
            pass

        script_urls = []
        for src in parser.scripts:
            u = urljoin(target_url, src)
            if self.same_origin_only and not same_origin(target_url, u):
                self._add_resource(bundle, "script-skip", u, notes="cross-origin skipped")
                continue
            if u not in script_urls:
                script_urls.append(u)
            if len(script_urls) >= self.max_scripts:
                break

        seen_maps = set()

        for idx, script_url in enumerate(script_urls, 1):
            if progress:
                progress("script", f"[{idx}/{len(script_urls)}] JS: {script_url}")

            try:
                js_bytes, js_resp = self._get(script_url, MAX_TEXT_BYTES)
            except Exception as e:
                self._add_resource(bundle, "script-error", script_url, notes=str(e))
                continue

            self._add_resource(bundle, "script", script_url, js_bytes, js_resp, parent=target_url)
            js_text = decode_text(js_bytes, getattr(js_resp, "encoding", None))
            bundle.findings.extend(analyze_text(js_text, script_url, self.rules))

            map_ref = find_source_map_reference(js_text)
            candidates = []
            if map_ref:
                if map_ref.startswith("data:"):
                    candidates.append(map_ref)
                else:
                    candidates.append(urljoin(script_url, map_ref))
            elif self.derive_map_name:
                candidates.append(script_url + ".map")

            for map_url in candidates:
                map_key = map_url[:500]
                if map_key in seen_maps:
                    continue
                seen_maps.add(map_key)

                if map_url.startswith("data:"):
                    map_bytes = parse_inline_source_map(map_url)
                    if not map_bytes:
                        continue
                    map_display = script_url + " [inline source map]"
                    map_resp = None
                else:
                    if self.same_origin_only and not same_origin(target_url, map_url):
                        self._add_resource(bundle, "map-skip", map_url, parent=script_url, notes="cross-origin skipped")
                        continue
                    if progress:
                        progress("map", f"Source Map: {map_url}")
                    try:
                        map_bytes, map_resp = self._get(map_url, MAX_MAP_BYTES)
                    except Exception as e:
                        self._add_resource(bundle, "map-error", map_url, parent=script_url, notes=str(e))
                        continue
                    map_display = map_url

                self._add_resource(bundle, "source-map", map_display, map_bytes or b"", map_resp, parent=script_url)
                map_text = decode_text(map_bytes or b"")
                bundle.findings.extend(analyze_text(map_text, map_display, self.rules))

                try:
                    sm = json.loads(map_text)
                except Exception:
                    continue

                sources = sm.get("sources") or []
                contents = sm.get("sourcesContent") or []
                source_root = sm.get("sourceRoot") or ""

                if sources:
                    bundle.findings.append(
                        Finding(
                            severity="medium",
                            category="sourcemap",
                            title="Source map exposes source paths",
                            source=map_display,
                            line=1,
                            evidence=f"{len(sources)} source path(s)",
                            recommendation="Review whether production source maps should be publicly accessible.",
                            confidence="high",
                            rule_id="sourcemap.paths",
                        )
                    )

                if contents:
                    nonempty = sum(1 for c in contents if isinstance(c, str) and c.strip())
                    if nonempty:
                        bundle.findings.append(
                            Finding(
                                severity="medium",
                                category="sourcemap",
                                title="Source map embeds original source content",
                                source=map_display,
                                line=1,
                                evidence=f"{nonempty} embedded source file(s)",
                                recommendation="Disable public production source maps or restrict their distribution if source disclosure is not intended.",
                                confidence="high",
                                rule_id="sourcemap.sources_content",
                            )
                        )

                for sidx, source_name in enumerate(sources):
                    normalized = normalize_source_path(source_root, str(source_name))
                    content = contents[sidx] if sidx < len(contents) else None

                    if isinstance(content, str):
                        bundle.sources.append(
                            SourceFile(
                                path=normalized,
                                content=content,
                                map_url=map_display,
                                original_index=sidx,
                            )
                        )
                        bundle.findings.extend(analyze_text(content, normalized, self.rules))

                    elif self.fetch_map_sources and not map_url.startswith("data:"):
                        resolved = urljoin(map_url, normalized)
                        if self.same_origin_only and not same_origin(target_url, resolved):
                            continue
                        try:
                            src_bytes, src_resp = self._get(resolved, MAX_TEXT_BYTES)
                            src_text = decode_text(src_bytes, getattr(src_resp, "encoding", None))
                            self._add_resource(bundle, "source", resolved, src_bytes, src_resp, parent=map_display)
                            bundle.sources.append(
                                SourceFile(path=normalized, content=src_text, map_url=map_display, original_index=sidx)
                            )
                            bundle.findings.extend(analyze_text(src_text, normalized, self.rules))
                        except Exception:
                            pass

        bundle.findings = cluster_findings(dedupe_findings(bundle.findings))
        bundle.stats = calculate_stats(bundle)
        return bundle


def scan_local_files(paths: List[str], rules: Optional[List[Rule]] = None) -> ScanBundle:
    started = time.strftime("%Y-%m-%d %H:%M:%S")
    bundle = ScanBundle(target="local-files", started_at=started)
    rules = rules or builtin_rules()

    for p in paths:
        path = Path(p)
        data = path.read_bytes()
        text = decode_text(data)
        bundle.resources.append(
            ResourceRecord(
                kind="local-file",
                location=str(path),
                status=0,
                content_type="",
                size=len(data),
                sha256=sha256_bytes(data),
            )
        )

        if path.suffix.lower() == ".map":
            try:
                sm = json.loads(text)
                sources = sm.get("sources") or []
                contents = sm.get("sourcesContent") or []
                source_root = sm.get("sourceRoot") or ""

                for idx, name in enumerate(sources):
                    normalized = normalize_source_path(source_root, str(name))
                    content = contents[idx] if idx < len(contents) else None
                    if isinstance(content, str):
                        bundle.sources.append(
                            SourceFile(path=normalized, content=content, map_url=str(path), original_index=idx)
                        )
                        bundle.findings.extend(analyze_text(content, normalized, rules))
            except Exception:
                pass

        bundle.findings.extend(analyze_text(text, str(path), rules))

    bundle.findings = cluster_findings(dedupe_findings(bundle.findings))
    bundle.stats = calculate_stats(bundle)
    return bundle


def calculate_stats(bundle: ScanBundle) -> Dict[str, int]:
    return {
        "resources": len(bundle.resources),
        "source_maps": sum(r.kind == "source-map" for r in bundle.resources),
        "sources": len(bundle.sources),
        "findings": len(bundle.findings),
        "high": sum(f.severity == "high" for f in bundle.findings),
        "medium": sum(f.severity == "medium" for f in bundle.findings),
        "low": sum(f.severity == "low" for f in bundle.findings),
        "info": sum(f.severity == "info" for f in bundle.findings),
        "endpoints": sum(f.category == "endpoint" for f in bundle.findings),
        "secrets": sum(f.category == "secret" for f in bundle.findings),
        "pii": sum(f.category == "pii" for f in bundle.findings),
    }


def export_json(bundle: ScanBundle, path: str):
    Path(path).write_text(
        json.dumps(asdict(bundle), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def export_csv(bundle: ScanBundle, path: str):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "severity", "category", "title", "source", "line",
            "evidence", "confidence", "cluster", "rule_id", "recommendation"
        ])
        for x in bundle.findings:
            w.writerow([
                x.severity, x.category, x.title, x.source, x.line,
                x.evidence, x.confidence, x.cluster, x.rule_id, x.recommendation
            ])


def export_html(bundle: ScanBundle, path: str):
    rows = []
    for f in bundle.findings:
        rows.append(
            "<tr>"
            f"<td><span class='risk {html.escape(f.severity)}'>{html.escape(f.severity.upper())}</span></td>"
            f"<td>{html.escape(f.category)}</td>"
            f"<td>{html.escape(f.title)}</td>"
            f"<td class='source'>{html.escape(f.source)}</td>"
            f"<td>{f.line}</td>"
            f"<td class='evidence'>{html.escape(f.evidence)}</td>"
            f"<td>{html.escape(f.confidence)}</td>"
            f"<td>{html.escape(f.recommendation)}</td>"
            "</tr>"
        )

    stats = calculate_stats(bundle)
    doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SnowLens Report</title>
<style>
:root{{--indigo:#4f46e5;--mint:#20b98b;--ink:#17213a;--muted:#667085;--line:#e3e8f2;--soft:#f5f7fb}}
*{{box-sizing:border-box}}
body{{font-family:"Microsoft YaHei UI","PingFang SC","Segoe UI",sans-serif;margin:0;background:#f5f7fb;color:var(--ink);font-size:15px;line-height:1.6}}
main{{max-width:1480px;margin:0 auto;padding:42px 34px 64px}}
header{{display:flex;justify-content:space-between;gap:28px;align-items:flex-start;padding:0 0 24px;border-bottom:2px solid var(--indigo)}}
h1{{font-size:30px;line-height:1.2;margin:0 0 8px}} h2{{font-size:20px;margin:30px 0 12px}}
.brand{{color:var(--indigo);font-weight:800;letter-spacing:.04em}} .meta{{color:var(--muted);overflow-wrap:anywhere}}
.notice{{margin:18px 0;padding:12px 14px;background:#eef0ff;border-left:4px solid var(--indigo);color:#3d4771}}
.metrics{{display:grid;grid-template-columns:repeat(6,minmax(110px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);margin:24px 0}}
.metric{{background:white;padding:16px}} .metric b{{display:block;font-size:24px;line-height:1.2}} .metric span{{color:var(--muted);font-size:13px}}
.table-wrap{{overflow:auto;border:1px solid var(--line);background:white}}
table{{border-collapse:collapse;width:100%;min-width:1180px}}
th,td{{border-bottom:1px solid var(--line);padding:11px 12px;text-align:left;vertical-align:top;font-size:13px}}
th{{background:var(--soft);color:#475467;font-weight:700;white-space:nowrap}}
tr:last-child td{{border-bottom:0}} .source{{max-width:290px;overflow-wrap:anywhere}} .evidence{{font-family:Consolas,"SFMono-Regular",monospace;max-width:320px;overflow-wrap:anywhere}}
.risk{{display:inline-block;padding:2px 8px;border-radius:999px;font-weight:800;font-size:11px}}
.risk.high{{background:#fff0f2;color:#b4233b}} .risk.medium{{background:#fff6e8;color:#9a5b00}} .risk.low{{background:#eafaf4;color:#137a5a}} .risk.info{{background:#eef2ff;color:#4338ca}}
@media(max-width:900px){{main{{padding:24px 16px}}.metrics{{grid-template-columns:repeat(2,1fr)}}header{{display:block}}}}
@media print{{body{{background:white}}main{{max-width:none;padding:12mm}}.table-wrap{{overflow:visible}}tr{{break-inside:avoid}}}}
</style>
</head><body>
<main><header><div><div class="brand">SNOWLENS</div><h1>前端源码与信息暴露分析报告</h1>
<div class="meta">目标：{html.escape(bundle.target)}<br>分析时间：{html.escape(bundle.started_at)}</div></div>
<div class="meta">版本 {PRODUCT_VERSION}<br>Snow Toolchain</div></header>
<div class="notice">报告内容为规则命中的候选信号，需结合授权范围、业务上下文和实际证据进行人工核验。</div>
<section class="metrics">
<div class="metric"><b>{stats['resources']}</b><span>资源</span></div>
<div class="metric"><b>{stats['source_maps']}</b><span>Source Map</span></div>
<div class="metric"><b>{stats['sources']}</b><span>恢复源码</span></div>
<div class="metric"><b>{stats['high']}</b><span>高风险候选</span></div>
<div class="metric"><b>{stats['medium']}</b><span>中风险候选</span></div>
<div class="metric"><b>{stats['findings']}</b><span>全部发现</span></div>
</section>
<h2>候选发现</h2><div class="table-wrap"><table><thead><tr>
<th>Severity</th><th>Category</th><th>Title</th><th>Source</th>
<th>Line</th><th>Evidence</th><th>Confidence</th><th>Recommendation</th>
</tr></thead><tbody>{''.join(rows)}</tbody></table></div></main>
</body></html>"""
    Path(path).write_text(doc, encoding="utf-8")


def export_sources(bundle: ScanBundle, directory: str):
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=True)

    index = []
    for i, src in enumerate(bundle.sources):
        safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", src.path)[-160:]
        if not safe_name:
            safe_name = f"source_{i}.txt"
        out = root / f"{i:04d}_{safe_name}"
        out.write_text(src.content, encoding="utf-8", errors="replace")
        index.append({
            "path": src.path,
            "file": out.name,
            "map_url": src.map_url,
        })

    (root / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def bundle_from_dict(value: Optional[dict]) -> ScanBundle:
    """Restore a scan bundle while tolerating older or partially populated projects."""
    value = value if isinstance(value, dict) else {}

    def rows(key, model):
        restored = []
        for item in value.get(key, []):
            if not isinstance(item, dict):
                continue
            try:
                restored.append(model(**item))
            except (TypeError, ValueError):
                continue
        return restored

    bundle = ScanBundle(
        target=str(value.get("target") or ""),
        started_at=str(value.get("started_at") or ""),
        resources=rows("resources", ResourceRecord),
        findings=rows("findings", Finding),
        sources=rows("sources", SourceFile),
        stats=value.get("stats") if isinstance(value.get("stats"), dict) else {},
    )
    bundle.stats = calculate_stats(bundle)
    return bundle


def save_project(
    path: str,
    config: dict,
    custom_rules: List[Rule],
    bundle: Optional[ScanBundle] = None,
):
    obj = {
        "schema": "snowlens-project/2",
        "version": PRODUCT_VERSION,
        "config": config,
        "custom_rules": [asdict(r) for r in custom_rules],
        "bundle": asdict(bundle) if bundle is not None else None,
    }
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def load_project(path: str):
    obj = json.loads(Path(path).read_text(encoding="utf-8"))
    rules = []
    for x in obj.get("custom_rules", []):
        try:
            rules.append(Rule(**x))
        except Exception:
            pass
    return obj.get("config", {}), rules, bundle_from_dict(obj.get("bundle"))


def snowedge_package(bundle: ScanBundle) -> dict:
    """Build SnowEdge's passive, password-free interchange package."""
    parsed_target = urlparse(bundle.target)
    asset = parsed_target.hostname or bundle.target or "local-files"
    port = parsed_target.port
    if port is None and parsed_target.scheme in {"http", "https"}:
        port = 443 if parsed_target.scheme == "https" else 80

    records = []
    for finding in bundle.findings:
        record = {
            "asset": asset,
            "port": str(port or ""),
            "protocol": "tcp" if port else "",
            "service": parsed_target.scheme or "",
            "severity": finding.severity,
            "title": finding.title,
            "description": (
                "SnowLens 在前端资源或恢复源码中发现了需要人工核验的信息暴露信号。"
            ),
            "evidence": finding.evidence,
            "recommendation": finding.recommendation,
            "risk_type": finding.category,
            "match_reason": f"rule={finding.rule_id}; confidence={finding.confidence}",
            "credential_status": "未执行凭据测试",
            "source": {
                "platform": PRODUCT_NAME,
                "file": finding.source,
                "sheet": "Finding",
                "row": str(finding.line),
            },
        }
        records.append(record)

    return {
        "schema": "snowedge-import/1",
        "producer": {"name": PRODUCT_NAME, "version": PRODUCT_VERSION},
        "record_count": len(records),
        "inputs": [
            {
                "name": resource.location,
                "sha256": resource.sha256,
                "size": resource.size,
            }
            for resource in bundle.resources[:100]
            if resource.sha256
        ],
        "sensitive_fields": {"password_included": False, "evidence_masked": True},
        "records": records,
    }


def export_snowedge(bundle: ScanBundle, path: str):
    Path(path).write_text(
        json.dumps(snowedge_package(bundle), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
