import os
import re
import json
from urllib.parse import quote, urlparse

import requests
from flask import Flask, Response, jsonify, render_template_string, request, stream_with_context

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

API_BASE = "https://music-downoader-api.froxtdevil.workers.dev"
ALLOWED_AUDIO_HOSTS = {"aac.saavncdn.com"}
HTTP = requests.Session()
HTTP.headers.update({"User-Agent": "AuralisWebPlayer/1.0"})


PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#101114">
<title>AURALIS — Music</title>
<link rel="preconnect" href="https://c.saavncdn.com">
<style>
:root{color-scheme:dark;--bg:#101114;--panel:#191b20;--panel2:#202329;--line:#30333b;--text:#f5f6f8;--muted:#a0a5b0;--accent:#c8f169;--accentText:#15190c}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 50% -25%,#2a3035 0%,transparent 48%),var(--bg);color:var(--text);font:15px/1.45 Inter,ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;padding-bottom:120px}
button,input{font:inherit}button{cursor:pointer}.shell{max-width:1120px;margin:auto;padding:28px 24px 40px}.top{display:flex;align-items:center;justify-content:space-between;gap:20px;margin-bottom:42px}.brand{font-size:20px;font-weight:850;letter-spacing:.22em}.brand span{color:var(--accent)}.tag{color:var(--muted);font-size:12px;letter-spacing:.12em;text-transform:uppercase}
.hero{margin-bottom:28px}.hero h1{font-size:clamp(34px,6vw,58px);line-height:1.02;letter-spacing:-.055em;margin:0 0 12px}.hero p{color:var(--muted);margin:0;max-width:580px}
.search{display:flex;gap:10px;margin:26px 0 18px}.search input{min-width:0;flex:1;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:15px 17px;color:var(--text);outline:none}.search input:focus{border-color:#778b4d;box-shadow:0 0 0 3px #c8f16918}.primary{background:var(--accent);color:var(--accentText);border:0;border-radius:13px;padding:0 22px;font-weight:800}.primary:disabled{opacity:.5;cursor:wait}
.toolbar{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:25px 0 14px}.toolbar h2{font-size:18px;margin:0}.subtle{font-size:12px;color:var(--muted)}.quality{background:var(--panel);color:var(--text);border:1px solid var(--line);border-radius:9px;padding:8px 10px}
.status{min-height:22px;color:var(--muted);font-size:13px;margin:12px 0}.results{display:grid;grid-template-columns:repeat(auto-fill,minmax(245px,1fr));gap:14px}
.song{display:flex;gap:13px;align-items:center;background:linear-gradient(145deg,#202329,#181a1f);border:1px solid #2b2e36;border-radius:16px;padding:12px;min-width:0;transition:border-color .15s,transform .15s}.song:hover{border-color:#596348;transform:translateY(-1px)}.cover{width:68px;height:68px;border-radius:11px;object-fit:cover;background:#30333a;flex:none}.songinfo{min-width:0;flex:1}.songtitle{font-weight:750;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.artist{font-size:12px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:3px}.meta{font-size:11px;color:#858b96;margin-top:5px}.actions{display:flex;gap:6px;margin-top:8px}.small{border:1px solid var(--line);background:#282b32;color:var(--text);border-radius:8px;padding:6px 9px;font-size:11px}.small.play{background:var(--accent);color:var(--accentText);border-color:var(--accent);font-weight:800}.small.saved{border-color:#718b43;color:var(--accent)}
.empty{padding:38px 18px;border:1px dashed var(--line);border-radius:16px;text-align:center;color:var(--muted);grid-column:1/-1}
.offline{margin-top:38px}.offline h2{font-size:18px;margin:0 0 12px}.offline-list{display:grid;gap:9px}
.player{position:fixed;z-index:10;bottom:0;left:0;right:0;background:#17191eeb;backdrop-filter:blur(22px);border-top:1px solid #343740;padding:12px 22px calc(12px + env(safe-area-inset-bottom));}
.player-inner{max-width:1120px;margin:auto;display:grid;grid-template-columns:minmax(180px,1fr) minmax(250px,1.3fr) minmax(120px,1fr);align-items:center;gap:22px}
.now{display:flex;align-items:center;gap:11px;min-width:0}.now img{width:48px;height:48px;border-radius:9px;object-fit:cover;background:#30333a}.nowtext{min-width:0}.nowtitle{font-weight:750;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.nowartist{color:var(--muted);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.controls{display:flex;flex-direction:column;align-items:center;gap:7px}.buttons{display:flex;align-items:center;gap:17px}.iconbtn{border:0;background:transparent;color:var(--text);font-size:18px;padding:4px}.iconbtn.main{background:var(--accent);color:var(--accentText);border-radius:50%;width:36px;height:36px;font-size:15px;font-weight:900}
.timeline{width:100%;display:flex;align-items:center;gap:9px;color:var(--muted);font-size:10px}.timeline input{flex:1;accent-color:var(--accent);min-width:30px}
.rightcontrols{display:flex;align-items:center;justify-content:flex-end;gap:10px}.rightcontrols input{width:85px;accent-color:var(--accent)}.rightcontrols button{font-size:11px}
@media(max-width:700px){.shell{padding:22px 15px}.top{margin-bottom:30px}.tag{display:none}.player{padding-left:12px;padding-right:12px}.player-inner{grid-template-columns:1fr auto;gap:8px}.now{grid-column:1}.controls{grid-column:1/-1;grid-row:2}.rightcontrols{grid-column:2;grid-row:1}.rightcontrols input{display:none}.timeline{max-width:520px}.song{padding:10px}.cover{width:60px;height:60px}}
</style>
</head>
<body>
<main class="shell">
  <header class="top"><div class="brand">AURA<span>LIS</span></div><div class="tag">A focused music experience</div></header>
  <section class="hero"><h1>Find your<br>next favorite.</h1><p>Search songs, explore their details and keep your listening going with one persistent player.</p></section>
  <form class="search" id="searchForm"><input id="query" placeholder="Search songs, artists or albums…" value="Sari se" autocomplete="off"><button class="primary" id="searchBtn">Search</button></form>
  <div class="toolbar"><h2 id="resultHeading">Search results</h2><div><label class="subtle" for="quality">Audio quality&nbsp;</label><select id="quality" class="quality"><option value="320">320 kbps</option><option value="160">160 kbps</option><option value="96">96 kbps</option></select></div></div>
  <div class="status" id="status" role="status">Ready to search.</div>
  <section class="results" id="results"><div class="empty">Search for a song to get started.</div></section>
  <section class="offline"><h2>Saved for offline</h2><div class="subtle" style="margin-bottom:12px">Saved on this browser and device. Browser storage limits apply.</div><div class="offline-list" id="offlineList"><div class="subtle">No offline tracks yet.</div></div></section>
</main>
<footer class="player">
 <div class="player-inner">
  <div class="now"><img id="nowImage" alt="" src=""><div class="nowtext"><div class="nowtitle" id="nowTitle">Nothing playing</div><div class="nowartist" id="nowArtist">Choose a track to begin</div></div></div>
  <div class="controls">
   <div class="buttons"><button class="iconbtn" id="prevBtn" title="Previous">|◀</button><button class="iconbtn main" id="playBtn" title="Play">▶</button><button class="iconbtn" id="nextBtn" title="Next">▶|</button></div>
   <div class="timeline"><span id="currentTime">0:00</span><input id="seek" type="range" min="0" max="1000" value="0"><span id="duration">0:00</span></div>
  </div>
  <div class="rightcontrols"><button class="small" id="repeatBtn" title="Repeat">Repeat: off</button><label class="subtle" for="volume">VOL</label><input id="volume" type="range" min="0" max="1" step=".01" value=".85"></div>
 </div>
</footer>
<audio id="audio" preload="metadata"></audio>
<script>
const $ = id => document.getElementById(id);
const audio = $('audio');
let queue = [], currentIndex = -1, currentTrack = null, repeat = false, objectUrl = null;
const DB_NAME='auralis-offline-v1', STORE='tracks';
function fmt(sec){if(!Number.isFinite(sec))return '0:00';let m=Math.floor(sec/60),s=Math.floor(sec%60);return m+':'+String(s).padStart(2,'0')}
function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function openDB(){return new Promise((resolve,reject)=>{const r=indexedDB.open(DB_NAME,1);r.onupgradeneeded=()=>r.result.createObjectStore(STORE,{keyPath:'id'});r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)})}
async function dbPut(item){const db=await openDB();return new Promise((res,rej)=>{let tx=db.transaction(STORE,'readwrite');tx.objectStore(STORE).put(item);tx.oncomplete=()=>res();tx.onerror=()=>rej(tx.error)})}
async function dbGet(id){const db=await openDB();return new Promise((res,rej)=>{let r=db.transaction(STORE).objectStore(STORE).get(id);r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error)})}
async function dbAll(){const db=await openDB();return new Promise((res,rej)=>{let r=db.transaction(STORE).objectStore(STORE).getAll();r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error)})}
async function dbDelete(id){const db=await openDB();return new Promise((res,rej)=>{let tx=db.transaction(STORE,'readwrite');tx.objectStore(STORE).delete(id);tx.oncomplete=()=>res();tx.onerror=()=>rej(tx.error)})}
function normalize(s){return {...s,id:String(s.id||s.song_id||s.title),title:s.title||'Unknown title',artists:Array.isArray(s.artists)?s.artists.join(', '):(s.artist||s.subtitle||'Unknown artist'),album:s.album||'',image:s.image||'',duration:s.duration||'',language:s.language||'',year:s.year||'',play_count:s.play_count||'',perma_url:s.perma_url||'',download_url:s.download_url||'',download_urls:s.download_urls||{}}}
function audioUrl(track){const q=$('quality').value;const url=track.download_urls?.[q]||track.download_url||track.url;if(!url)throw Error('No playable audio URL was supplied for this track.');return '/api/stream?url='+encodeURIComponent(url)}
function renderResults(items){const root=$('results');if(!items.length){root.innerHTML='<div class="empty">No songs found. Try another search.</div>';return}
root.innerHTML=items.map((t,i)=>`<article class="song"><img class="cover" src="${esc(t.image)}" loading="lazy" onerror="this.style.opacity=.2" alt=""><div class="songinfo"><div class="songtitle" title="${esc(t.title)}">${esc(t.title)}</div><div class="artist">${esc(t.artists)}</div><div class="meta">${esc(t.album)}${t.duration?' · '+esc(t.duration):''}${t.year?' · '+esc(t.year):''}</div><div class="actions"><button class="small play" data-play="${i}">Play</button><button class="small" data-save="${i}">Save offline</button></div></div></article>`).join('');
root.querySelectorAll('[data-play]').forEach(b=>b.onclick=()=>playIndex(Number(b.dataset.play)));
root.querySelectorAll('[data-save]').forEach(b=>b.onclick=()=>saveOffline(queue[Number(b.dataset.save)]));
}
async function search(q){if(!q.trim())return;$('status').textContent='Searching…';$('searchBtn').disabled=true;try{const r=await fetch('/api/search?q='+encodeURIComponent(q));const data=await r.json();if(!r.ok)throw Error(data.error||'Search failed');const rows=Array.isArray(data)?data:(data.results||data.data?.results||[]);queue=rows.map(normalize).filter(x=>x.download_url||x.download_urls);$('resultHeading').textContent=`Results for “${q}”`;$('status').textContent=`Found ${queue.length} tracks.`;renderResults(queue)}catch(e){$('status').textContent=e.message;$('results').innerHTML='<div class="empty">Could not load results. Please try again.</div>'}finally{$('searchBtn').disabled=false}}
$('searchForm').addEventListener('submit',e=>{e.preventDefault();search($('query').value)});
async function playTrack(track,idx=-1,blob=null){currentTrack=track;currentIndex=idx;try{if(objectUrl){URL.revokeObjectURL(objectUrl);objectUrl=null}if(blob){objectUrl=URL.createObjectURL(blob);audio.src=objectUrl}else{audio.src=audioUrl(track)}$('nowTitle').textContent=track.title;$('nowArtist').textContent=track.artists;$('nowImage').src=track.image||'';audio.play().then(()=>{$('playBtn').textContent='Ⅱ'}).catch(()=>{$('playBtn').textContent='▶';$('status').textContent='Playback could not start. Tap play to retry.'});localStorage.setItem('auralis-last-track',JSON.stringify(track));}catch(e){$('status').textContent=e.message}}
async function playIndex(i){if(i<0||i>=queue.length)return;await playTrack(queue[i],i)}
$('playBtn').onclick=()=>{if(!audio.src&&currentTrack){playTrack(currentTrack,currentIndex);return}if(audio.paused){audio.play().then(()=>$('playBtn').textContent='Ⅱ').catch(()=>{})}else{audio.pause();$('playBtn').textContent='▶'}};
$('prevBtn').onclick=()=>{if(audio.currentTime>3){audio.currentTime=0}else if(currentIndex>0)playIndex(currentIndex-1)};
$('nextBtn').onclick=()=>{if(currentIndex>=0&&currentIndex<queue.length-1)playIndex(currentIndex+1);else if(repeat&&currentTrack)playTrack(currentTrack,currentIndex)};
$('repeatBtn').onclick=()=>{repeat=!repeat;$('repeatBtn').textContent='Repeat: '+(repeat?'on':'off')};
audio.addEventListener('ended',()=>{if(repeat){audio.currentTime=0;audio.play()}else if(currentIndex>=0&&currentIndex<queue.length-1)playIndex(currentIndex+1);else $('playBtn').textContent='▶'});
audio.addEventListener('play',()=>$('playBtn').textContent='Ⅱ');audio.addEventListener('pause',()=>$('playBtn').textContent='▶');
audio.addEventListener('timeupdate',()=>{if(audio.duration){$('seek').value=audio.currentTime/audio.duration*1000;$('currentTime').textContent=fmt(audio.currentTime);$('duration').textContent=fmt(audio.duration)}});
audio.addEventListener('loadedmetadata',()=>{$('duration').textContent=fmt(audio.duration)});
$('seek').oninput=()=>{if(audio.duration)audio.currentTime=Number($('seek').value)/1000*audio.duration};
$('volume').oninput=()=>audio.volume=Number($('volume').value);audio.volume=.85;
async function saveOffline(track){if(!track)return;const b=[...document.querySelectorAll('[data-save]')].find(x=>Number(x.dataset.save)===queue.indexOf(track));if(b){b.disabled=true;b.textContent='Saving…'}$('status').textContent='Downloading track for offline playback…';try{const res=await fetch(audioUrl(track));if(!res.ok)throw Error('Audio download failed ('+res.status+').');const blob=await res.blob();if(!blob.size)throw Error('The audio file was empty.');await dbPut({id:track.id,track,blob,savedAt:Date.now()});$('status').textContent='Saved offline: '+track.title;await renderOffline()}catch(e){$('status').textContent='Offline save failed: '+e.message+' (check storage space or source availability).'}finally{if(b){b.disabled=false;b.textContent='Save offline'}}}
async function renderOffline(){const list=$('offlineList');try{const items=await dbAll();if(!items.length){list.innerHTML='<div class="subtle">No offline tracks yet.</div>';return}list.innerHTML=items.map(x=>`<div class="song"><img class="cover" src="${esc(x.track.image)}" alt=""><div class="songinfo"><div class="songtitle">${esc(x.track.title)}</div><div class="artist">${esc(x.track.artists)}</div><div class="meta">Available on this device</div><div class="actions"><button class="small play" data-offplay="${esc(x.id)}">Play offline</button><button class="small" data-offdel="${esc(x.id)}">Remove</button></div></div></div>`).join('');list.querySelectorAll('[data-offplay]').forEach(b=>b.onclick=async()=>{const x=await dbGet(b.dataset.offplay);if(x)await playTrack(x.track,-1,x.blob)});list.querySelectorAll('[data-offdel]').forEach(b=>b.onclick=async()=>{await dbDelete(b.dataset.offdel);await renderOffline()})}catch(e){list.innerHTML='<div class="subtle">Offline storage is unavailable in this browser.</div>'}}
(async()=>{await renderOffline();try{const last=JSON.parse(localStorage.getItem('auralis-last-track')||'null');if(last){currentTrack=normalize(last);$('nowTitle').textContent=currentTrack.title;$('nowArtist').textContent=currentTrack.artists;$('nowImage').src=currentTrack.image||''}}catch(e){};if('serviceWorker'in navigator){navigator.serviceWorker.register('/sw.js').catch(()=>{})}})();
</script>
</body></html>"""


@app.get("/")
def home():
    return render_template_string(PAGE)


@app.get("/api/search")
def search():
    query = (request.args.get("q") or "").strip()
    if not query:
        return jsonify({"error": "Enter a song or artist to search."}), 400
    if len(query) > 160:
        return jsonify({"error": "Search query is too long."}), 400
    try:
        response = HTTP.get(
            f"{API_BASE}/search",
            params={"song": query},
            timeout=(5, 18),
        )
        response.raise_for_status()
        data = response.json()
        return jsonify(data)
    except requests.RequestException as exc:
        app.logger.warning("Music API request failed: %s", exc)
        return jsonify({"error": "The music search service is temporarily unavailable."}), 502
    except ValueError:
        return jsonify({"error": "The music API returned invalid JSON."}), 502


def valid_audio_url(url):
    try:
        parsed = urlparse(url)
        return (
            parsed.scheme == "https"
            and parsed.hostname in ALLOWED_AUDIO_HOSTS
            and not parsed.username
            and not parsed.password
        )
    except Exception:
        return False


@app.get("/api/stream")
def stream_audio():
    """Same-origin audio proxy. Supports HTTP Range requests for seeking."""
    audio_url = request.args.get("url", "")
    if not audio_url or len(audio_url) > 2048 or not valid_audio_url(audio_url):
        return jsonify({"error": "Invalid or unsupported audio URL."}), 400

    headers = {"User-Agent": "Mozilla/5.0 Auralis/1.0"}
    if request.headers.get("Range"):
        headers["Range"] = request.headers["Range"]

    try:
        upstream = HTTP.get(
            audio_url,
            headers=headers,
            stream=True,
            allow_redirects=False,
            timeout=(8, 30),
        )
        if upstream.status_code not in (200, 206):
            upstream.close()
            return jsonify({"error": "Audio source returned an error."}), 502

        response_headers = {}
        for key in ("Content-Type", "Content-Length", "Content-Range", "Accept-Ranges"):
            if key in upstream.headers:
                response_headers[key] = upstream.headers[key]
        response_headers.setdefault("Content-Type", "audio/mp4")
        response_headers["Cache-Control"] = "private, max-age=3600"
        response_headers["X-Content-Type-Options"] = "nosniff"

        def generate():
            try:
                for chunk in upstream.iter_content(chunk_size=64 * 1024):
                    if chunk:
                        yield chunk
            finally:
                upstream.close()

        return Response(
            stream_with_context(generate()),
            status=upstream.status_code,
            headers=response_headers,
            direct_passthrough=True,
        )
    except requests.RequestException as exc:
        app.logger.warning("Audio proxy failed: %s", exc)
        return jsonify({"error": "Unable to reach the audio source."}), 502


@app.get("/sw.js")
def service_worker():
    # Cache only the app shell. Audio is saved explicitly in IndexedDB by the user.
    js = """
const CACHE='auralis-shell-v1';
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.add('/'))));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k!==CACHE).map(k=>caches.delete(k))))));
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method==='GET' && u.origin===location.origin && u.pathname==='/'){
    e.respondWith(caches.match('/').then(c=>c||fetch(e.request)));
  }
});
"""
    return Response(js, mimetype="application/javascript", headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"})


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "auralis-python-player"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
