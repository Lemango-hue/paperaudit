"""Render a dossier / collection summary (the Markdown subset this system writes) as a standalone HTML page."""

from __future__ import annotations

import html
import re

CSS = """
body{font:16px/1.55 Georgia,'Times New Roman',serif;color:#1c1b19;background:#f7f4ec;margin:0}
main{max-width:980px;margin:0 auto;padding:40px 28px 80px}
h1{font:700 30px/1.2 'Segoe UI',Arial,sans-serif;margin:0 0 6px}
h2{font:700 21px 'Segoe UI',Arial,sans-serif;margin:34px 0 10px;padding-top:14px;border-top:2px solid #1c1b19}
h3{font:600 17px 'Segoe UI',Arial,sans-serif;margin:22px 0 6px}
li{margin:4px 0}
.cite{font:12.5px Consolas,monospace;color:#5b5750;background:#ece6d6;padding:1px 5px;border-radius:3px}
.v-supported{color:#16723b}.v-partially{color:#9a6500}.v-not{color:#b3261e}.v-cannot{color:#4d5b8c}
.tag{font:700 12px 'Segoe UI',Arial,sans-serif;text-transform:uppercase;letter-spacing:.04em}
code{font:13px Consolas,monospace}
table{border-collapse:collapse;width:100%;font:14px/1.4 'Segoe UI',Arial,sans-serif;margin:8px 0 18px}
th,td{text-align:left;vertical-align:top;padding:5px 8px;border-bottom:1px solid #d9d2c0}
th{font-weight:700;border-bottom:2px solid #1c1b19}
td:first-child,td:last-child{white-space:nowrap}
a.cite{cursor:pointer;text-decoration:none;border-bottom:2px solid #e0b100}
a.cite:hover{background:#fff1a8;color:#1c1b19}
details{margin:0}details>summary{list-style:none;cursor:pointer}
details>summary::-webkit-details-marker{display:none}
details>summary h2::after{content:" ▸";color:#9c8f76}details[open]>summary h2::after{content:" ▾"}
.front{background:#1c1b19;color:#f7f4ec;border-radius:12px;padding:22px 26px;margin:18px 0 8px}
.front b{color:#fff}.front p:first-child{font-size:20px}.front .cite{background:#3a3833;color:#d9d2c0}.front a.cite:hover{color:#1c1b19}
#ev{position:fixed;inset:0;background:rgba(20,19,17,.72);display:none;z-index:9;overflow:auto}
#ev .box{background:#fff;max-width:960px;margin:28px auto;border-radius:10px;padding:14px 16px 18px}
#ev .top{display:flex;justify-content:space-between;gap:12px;font:13px 'Segoe UI',Arial,sans-serif;color:#5b5750}
#ev .x{font:700 22px 'Segoe UI',Arial,sans-serif;cursor:pointer;border:0;background:none}
#ev .pg{position:relative;margin-top:8px}#ev .pg img{width:100%;display:block;border:1px solid #d9d2c0}
#ev .mks{position:absolute;inset:0;opacity:.42;mix-blend-mode:multiply;pointer-events:none}#ev .mk{position:absolute;background:#ffd400}
@media (max-width:700px){table{display:block;overflow-x:auto}body{padding:12px!important}pre,img{max-width:100%}}h1,h2,h3,p,li,code{overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere}table.ev{font:13px Consolas,monospace}table.ev .hl{background:#ffe066;font-weight:700}table.ev .hlrow td{background:#fff6cc}
"""

JS = """
const EV = JSON.parse(document.getElementById('evdata').textContent);
const box = document.getElementById('ev');
function show(n){const e=EV[n];if(!e)return;
 let h='<div class=box><div class=top><span>'+esc(e.where)+'</span><button class=x aria-label=Close>×</button></div>';
 if(e.kind==='page'){h+='<div class=pg><img src="'+e.img+'" alt=""><div class=mks>'+e.rects.map(r=>'<div class=mk style="left:'+(r[0]*100)+'%;top:'+(r[1]*100)+'%;width:'+((r[2]-r[0])*100)+'%;height:'+((r[3]-r[1])*100)+'%"></div>').join('')+'</div></div>';}
 else{h+=e.html;}
 box.innerHTML=h+'</div>';box.style.display='block';
 const m=box.querySelector('.mk,.hl');if(m)setTimeout(()=>m.scrollIntoView({block:'center'}),60);}
function esc(s){return String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));}
document.addEventListener('click',ev=>{const a=ev.target.closest('a.cite');if(a){ev.preventDefault();show(+a.dataset.ev);return;}
 if(ev.target===box||ev.target.classList.contains('x')){box.style.display='none';}});
document.addEventListener('keydown',ev=>{if(ev.key==='Escape')box.style.display='none';});
"""

# status words (the hackathon's) and verdict words
_TAGS = (("CONTRADICTED", "v-not"), ("CANNOT BE ASSESSED", "v-cannot"),
         ("VERIFIED", "v-supported"), ("Not supported", "v-not"), ("Partially supported", "v-partially"),
         ("Cannot be assessed", "v-cannot"), ("Supported", "v-supported"))


def _tag(word: str, cls: str) -> str:
    return f'<span class="tag {cls}">{html.escape(word)}</span>'


def _inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"(\[(?:[^\[\]]|\[[^\[\]]*\])*·(?:[^\[\]]|\[[^\[\]]*\])*\])(?:⟦ev:(\d+)⟧)?",
               lambda m: (f'<a class="cite" href="#" data-ev="{m.group(2)}">{m.group(1)}</a>' if m.group(2)
                          else f'<span class="cite">{m.group(1)}</span>'), s)
    for word, cls in _TAGS:  # after a heading dash: "### Claim 3 — CONTRADICTED"
        s = re.sub(rf"(— ){re.escape(word)}(?![\w(])",
                   lambda m, w=word, c=cls: m.group(1) + _tag(w, c), s)
    return s


def _cell(s: str) -> str:
    s = s.strip()
    for word, cls in _TAGS:
        if s == word:
            return _tag(word, cls)
    return _inline(s)


def _row(line: str) -> list[str]:
    return [c for c in line.strip().strip("|").split("|")]


def md_to_html(md: str, title: str = "", evidence: list | None = None, fold: tuple = ()) -> str:
    """fold: the titles of the ## sections shown open; every other ## section is folded (when fold is given).
    evidence: the targets of the citations marked ⟦ev:N⟧ (see evidence.py), opened on click."""
    out, lst, table = [], None, None
    for line in md.splitlines():
        if line.lstrip().startswith("|"):  # a Markdown table: header row, separator, body rows
            if lst:
                out.append(f"</{lst}>")
                lst = None
            if table is None:
                table = "head"
                out.append("<table><thead><tr>" + "".join(f"<th>{_inline(c.strip())}</th>" for c in _row(line))
                           + "</tr></thead><tbody>")
            elif re.fullmatch(r"\s*\|[\s|:-]+\|\s*", line):
                continue
            else:
                out.append("<tr>" + "".join(f"<td>{_cell(c)}</td>" for c in _row(line)) + "</tr>")
            continue
        if table is not None:
            out.append("</tbody></table>")
            table = None
        m = re.match(r"^(#{1,3}) (.*)", line)
        if m or not line.strip():
            if lst:
                out.append(f"</{lst}>")
                lst = None
        if m:
            n = len(m.group(1))
            out.append(f"<h{n}>{_inline(m.group(2))}</h{n}>")
            continue
        if not line.strip():
            continue
        if line.startswith(">"):  # the dossier's first screen (a block quote)
            body = line[1:].strip()
            if not (out and out[-1].startswith("<div class=front>")):
                out.append("<div class=front></div>")
            if body:
                n = re.match(r"(\d+)\. (.*)", body)
                piece = (f"<p style='margin:6px 0 6px 18px'><b>{n.group(1)}.</b> {_inline(n.group(2))}</p>" if n
                         else f"<p style='margin:6px 0'>{_inline(body)}</p>")
                out[-1] = out[-1][:-6] + piece + "</div>"
            continue
        b = re.match(r"^\s*[-*] (.*)", line)
        o = re.match(r"^\s*\d+\. (.*)", line)
        if b or o:
            kind = "ul" if b else "ol"
            if lst != kind:
                if lst:
                    out.append(f"</{lst}>")
                out.append(f"<{kind}>")
                lst = kind
            out.append(f"<li>{_inline((b or o).group(1))}</li>")
        elif lst and line.startswith("   "):
            out[-1] = out[-1][:-5] + "<br>" + _inline(line.strip()) + "</li>"
        else:
            if lst:
                out.append(f"</{lst}>")
                lst = None
            out.append(f"<p>{_inline(line)}</p>")
    if table is not None:
        out.append("</tbody></table>")
    if lst:
        out.append(f"</{lst}>")
    if fold:
        out = _fold(out, fold)
    tail = ""
    if evidence:
        import json

        data = json.dumps(evidence, ensure_ascii=False).replace("</", "<\\/")
        tail = f"<div id=ev></div><script id=evdata type=application/json>{data}</script><script>{JS}</script>"
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body><main>" + "\n".join(out) + "</main>" + tail + "</body></html>")


def _fold(out: list[str], open_titles: tuple) -> list[str]:
    """Each ## section in a <details>: open when its title is in open_titles, folded otherwise."""
    res, inside = [], False
    for x in out:
        m = re.match(r"<h2>(.*)</h2>$", x)
        if m:
            if inside:
                res.append("</details>")
            plain = re.sub(r"<[^>]+>", "", m.group(1))
            res.append(f"<details{' open' if plain in open_titles else ''}><summary>{x}</summary>")
            inside = True
        else:
            res.append(x)
    if inside:
        res.append("</details>")
    return res
