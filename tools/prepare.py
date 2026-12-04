#!/usr/bin/env python3
"""Builds app/src/main/assets/www from the website's english/ folder.
usage: prepare.py <site-root> <out-dir>"""
import sys, os, re, shutil
site, out = sys.argv[1], sys.argv[2]
src = os.path.join(site, 'english')
shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
for d in ('aud', 'audx'): shutil.copytree(os.path.join(src, d), os.path.join(out, d))
shutil.copytree(os.path.join(site, 'fonts'), os.path.join(out, 'fonts'))
h = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
FONTCSS = '<style>@font-face{font-family:Cairo;font-weight:400;src:url(fonts/cairo-arabic-400-normal.woff2);unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F}\n@font-face{font-family:Cairo;font-weight:700;src:url(fonts/cairo-arabic-700-normal.woff2);unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F}\n@font-face{font-family:Cairo;font-weight:800;src:url(fonts/cairo-arabic-800-normal.woff2);unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F}\n@font-face{font-family:Cairo;font-weight:400;src:url(fonts/cairo-latin-400-normal.woff2)}@font-face{font-family:Cairo;font-weight:700;src:url(fonts/cairo-latin-700-normal.woff2)}@font-face{font-family:Cairo;font-weight:800;src:url(fonts/cairo-latin-800-normal.woff2)}\n</style>'
POLY = "if(window.AndroidASR){window.SpeechRecognition=function(){const me=this;me.lang='en-US';me.start=function(){window.__asr=function(a){window.__asr=null;if(a===false){me.onerror&&me.onerror({error:'no-service'})}else if(!a||!a.length){me.onerror&&me.onerror({error:'no-speech'})}else{me.onresult&&me.onresult({results:[a.map(t=>({transcript:t}))]})}me.onend&&me.onend()};window.AndroidASR.listen()};me.abort=function(){window.__asr=null};me.stop=me.abort}}\n"
SHIM = "(function(){if(!window.AndroidApp)return;\ntry{navigator.canShare=function(){return false}}catch(e){}\ntry{Object.defineProperty(navigator,'share',{value:function(d){AndroidApp.shareText((d&&(d.text||d.url))||'',(d&&d.title)||'');return Promise.resolve()},configurable:true})}catch(e){}\ntry{Object.defineProperty(navigator,'clipboard',{value:{writeText:function(t){AndroidApp.copy(String(t));return Promise.resolve()},readText:function(){return Promise.reject(new Error('no'))}},configurable:true})}catch(e){}\nfunction save(url,name){var m=url.match(/^data:([^;,]+)?(;base64)?,([\\s\\S]*)$/);if(!m)return;var mime=m[1]||'application/octet-stream';var b=m[2]?m[3]:btoa(unescape(encodeURIComponent(decodeURIComponent(m[3]))));AndroidApp.saveFile(b,mime,name||'file')}\ndocument.addEventListener('click',function(e){var a=e.target&&e.target.closest&&e.target.closest('a[download]');if(!a)return;e.preventDefault();e.stopPropagation();var h=a.href,n=a.getAttribute('download')||'file';if(h.indexOf('data:')===0)save(h,n);else if(h.indexOf('blob:')===0){fetch(h).then(function(r){return r.blob()}).then(function(b){var fr=new FileReader();fr.onload=function(){save(fr.result,n)};fr.readAsDataURL(b)})}},true);\n})();"
def need(cond, what):
    if not cond: sys.exit('prepare: pattern not found: ' + what)
# 1) local fonts instead of Google Fonts
h = re.sub(r'<link rel="preconnect"[^>]*>\s*', '', h)
n0 = len(h); h = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>', lambda m: FONTCSS, h, count=1); need(len(h) != n0, 'google fonts link')
need('fonts.googleapis' not in h, 'leftover google fonts')
# 2) remove link back to the website home page
h, k = re.subn(r'<a href="\.\./"[^>]*>.*?</a>', '', h, count=1); need(k == 1, 'home link')
# 3) speech-recognition polyfill (Android SpeechRecognizer)
A = "const SR=window.SpeechRecognition||window.webkitSpeechRecognition;"
need(h.count(A) == 1, 'SR line'); h = h.replace(A, POLY + A)
B = "r.onerror=ev=>{got=true;box.innerHTML=ev.error==='not-allowed'"
if B in h: h = h.replace(B, "r.onerror=ev=>{got=true;box.innerHTML=ev.error==='no-service'?'خدمة التعرّف على الكلام مش موجودة. نزّل تطبيق Google من Play Store.':ev.error==='not-allowed'")
# 4) Android share / copy / save shim
i = h.find('<body>'); need(i > 0, '<body>'); h = h[:i+6] + '<script>' + SHIM + '</script>' + h[i+6:]
# 5) backup tips that are only for the web/iPhone version
h = re.sub(r'<div class="bkt">📱 نصيحة للآيفون:.*?</div>', '<div class="bkt">📱 التطبيق بيحفظ تقدمك تلقائي على الموبايل، وجوجل بترجّعه مع النسخة الاحتياطية لو غيّرت الموبايل. وتقدر كمان تاخد نسخة بإيدك من هنا.</div>', h, count=1, flags=re.S)
h = h.replace('على الآيفون: اضغط مطوّل على الصورة واختار «حفظ في الصور».', 'الشهادة بتتحفظ في «الصور» وتقدر تبعتها لأي حد.')
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(h)
print('www ready:', round(len(h)/1e6, 2), 'MB html')
