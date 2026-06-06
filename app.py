#!/usr/bin/env python
"""SnapDetail web demo (Flask).

    py app.py            # http://127.0.0.1:5000

Upload one product photo, type the name + price, click — AI writes the copy,
extracts the brand color, and the engine renders a full detail page set.
Without an OPENAI_API_KEY set, the "샘플 보기" button still renders offline.
"""
from __future__ import annotations
import os, uuid, traceback
from flask import Flask, request, redirect, url_for, send_from_directory

from snapdetail.spec import SAMPLE_SPEC
from snapdetail.render import render_all

BASE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(BASE, "static", "runs")
os.makedirs(RUNS, exist_ok=True)
app = Flask(__name__, static_folder="static")

PAGE = """<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SnapDetail — 사진 한 장으로 상세페이지</title>
<style>
:root{{--rose:#d06070;--ink:#2e282c;--soft:#88787c;--line:#f0dce0;--bg:#fff8f4}}
*{{box-sizing:border-box}}body{{margin:0;font-family:'Malgun Gothic',sans-serif;color:var(--ink);
background:linear-gradient(180deg,#fff8f4,#fbe8ea);min-height:100vh}}
.wrap{{max-width:720px;margin:0 auto;padding:48px 20px 80px}}
h1{{font-size:34px;margin:0 0 6px;letter-spacing:-1px}}
.sub{{color:var(--soft);margin:0 0 32px;font-size:15px;line-height:1.6}}
.card{{background:#fff;border:1px solid var(--line);border-radius:20px;padding:28px;
box-shadow:0 8px 30px rgba(208,96,112,.07)}}
label{{display:block;font-size:13px;font-weight:700;margin:16px 0 6px;color:var(--soft)}}
input,select{{width:100%;padding:13px 14px;border:1px solid var(--line);border-radius:12px;
font-size:15px;background:#fffdfd}}
.row{{display:flex;gap:12px}}.row>div{{flex:1}}
.drop{{border:2px dashed #eccdd3;border-radius:16px;padding:30px;text-align:center;color:var(--soft);
cursor:pointer;background:#fffafb;transition:.15s}}.drop:hover{{border-color:var(--rose);color:var(--rose)}}
.drop img{{max-height:180px;border-radius:10px;margin-top:8px}}
button{{margin-top:24px;width:100%;padding:15px;border:0;border-radius:12px;background:var(--rose);
color:#fff;font-size:16px;font-weight:700;cursor:pointer;letter-spacing:.5px}}
button:hover{{background:#c0556a}}.ghost{{background:#fff;color:var(--rose);border:1px solid var(--rose);margin-top:12px}}
.note{{font-size:12px;color:#b08a92;margin-top:14px;line-height:1.6}}
.err{{background:#fdeef0;border:1px solid #f3c9cf;color:#a04;padding:14px;border-radius:12px;
margin-bottom:20px;font-size:14px;white-space:pre-wrap}}
.pages img{{width:100%;border-radius:16px;border:1px solid var(--line);margin:14px 0;
box-shadow:0 6px 24px rgba(208,96,112,.10)}}
.badge{{display:inline-block;background:#fff0f3;color:var(--rose);font-size:12px;font-weight:700;
padding:5px 12px;border-radius:20px;margin-bottom:18px}}
</style></head><body><div class="wrap">
<div class="badge">AI DETAIL PAGE GENERATOR</div>
<h1>사진 한 장으로 상세페이지</h1>
<p class="sub">제품 사진을 올리고 이름·가격만 입력하면, AI가 색상을 추출하고
마케팅 카피를 작성해 완성된 상세페이지를 만들어 드립니다.</p>
{err}
<div class="card">
<form method="post" action="/generate" enctype="multipart/form-data" id="f">
<label>제품 사진</label>
<div class="drop" onclick="document.getElementById('ph').click()" id="drop">
<span id="dt">📷 클릭해서 사진 업로드</span><br><img id="pv" style="display:none">
</div>
<input type="file" id="ph" name="photo" accept="image/*" style="display:none"
onchange="var r=new FileReader();r.onload=e=>{{pv.src=e.target.result;pv.style.display='inline';dt.textContent='✓ 사진 선택됨'}};r.readAsDataURL(this.files[0])">
<div class="row"><div>
<label>제품명</label><input name="name" placeholder="예: 로즈 글로우 세럼" required>
</div><div>
<label>가격</label><input name="price" placeholder="예: 52,000원">
</div></div>
<label>카테고리</label>
<select name="category">
<option value="크림">크림</option><option value="세럼">세럼</option>
<option value="토너">토너</option><option value="클렌저">클렌저</option>
<option value="마스크">마스크</option><option value="에센스">에센스</option>
</select>
<button type="submit">✨ 상세페이지 생성하기</button>
</form>
<form method="post" action="/sample"><button class="ghost" type="submit">API 키 없이 샘플 보기</button></form>
<p class="note">※ AI 생성에는 OpenAI API 키가 필요합니다(.env). 키가 없으면 '샘플 보기'로
엔진 결과를 먼저 확인할 수 있습니다. 생성된 임상 수치·인증은 예시이며 실제 데이터로 교체하세요.</p>
</div>
{result}
</div></body></html>"""


def shell(err="", result=""):
    e = f'<div class="err">{err}</div>' if err else ""
    return PAGE.format(err=e, result=result)


def show(run_id, files):
    imgs = "".join(
        f'<img src="/static/runs/{run_id}/{os.path.basename(f)}" loading="lazy">'
        for f in files)
    return ('<div class="card pages" style="margin-top:24px">'
            f'<div class="badge">생성 완료 · {len(files)}페이지</div>{imgs}</div>')


@app.route("/")
def index():
    return shell()


@app.route("/sample", methods=["POST"])
def sample():
    run_id = uuid.uuid4().hex[:8]
    out = os.path.join(RUNS, run_id)
    files = render_all(SAMPLE_SPEC, out)
    return shell(result=show(run_id, files))


@app.route("/generate", methods=["POST"])
def generate():
    f = request.files.get("photo")
    name = (request.form.get("name") or "").strip()
    price = (request.form.get("price") or "").strip()
    category = request.form.get("category") or "화장품"
    if not f or not name:
        return shell(err="사진과 제품명을 입력하세요.")
    run_id = uuid.uuid4().hex[:8]
    out = os.path.join(RUNS, run_id); os.makedirs(out, exist_ok=True)
    photo_path = os.path.join(out, "photo_" + (f.filename or "input.jpg"))
    f.save(photo_path)
    try:
        from ai.pipeline import spec_from_photo
        spec = spec_from_photo(photo_path, name, price, category)
        spec.to_json(os.path.join(out, "spec.json"))
        files = render_all(spec, out)
        return shell(result=show(run_id, files))
    except Exception as e:
        return shell(err=f"생성 중 오류: {e}\n\n{traceback.format_exc()[-600:]}")


@app.route("/static/runs/<run_id>/<path:fn>")
def runfile(run_id, fn):
    return send_from_directory(os.path.join(RUNS, run_id), fn)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    print(f"SnapDetail demo  ->  http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port)
