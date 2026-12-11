package com.railhistory.app

import android.app.Activity
import android.content.Intent
import android.webkit.WebView
import org.json.JSONObject
import org.json.JSONTokener

/**
 * Article export. Markdown is produced from the rendered article DOM in the reader's WebView,
 * so every article (and anything added later) exports the same way it reads. Figures that are
 * inline SVG (charts, maps) cannot live in plain Markdown; they become an italic caption line
 * plus their alt text. Images with an http(s) source are kept as links.
 */
object Export {
    const val MD_MIME = "text/markdown"

    fun fileName(title: String, ext: String): String {
        val base = title.lowercase().replace(Regex("[^a-z0-9]+"), "-").trim('-').take(60).ifEmpty { "article" }
        return "$base.$ext"
    }

    /** Runs the converter on [web]; calls [done] on the UI thread with the Markdown, or null on failure. */
    fun markdown(web: WebView, done: (String?) -> Unit) {
        web.evaluateJavascript("(function(){try{return JSON.stringify({md:($MD_JS)(document)})}catch(e){return JSON.stringify({err:String(e)})}})()") { res ->
            val md = runCatching {
                val s = JSONTokener(res).nextValue() as String
                JSONObject(s).optString("md").ifEmpty { null }
            }.getOrNull()
            done(md)
        }
    }

    const val HTML_MIME = "text/html"

    /** Self-contained HTML: the article DOM with its stylesheets inlined and scripts removed. */
    fun html(web: WebView, done: (String?) -> Unit) {
        val css = runCatching { web.context.assets.open("wiki/wiki.css").bufferedReader().use { it.readText() } }.getOrDefault("")
        web.evaluateJavascript("(function(){try{return JSON.stringify({h:($HTML_JS)(document,${JSONObject.quote(css)})})}catch(e){return JSON.stringify({err:String(e)})}})()") { res ->
            val h = runCatching {
                JSONObject(JSONTokener(res).nextValue() as String).optString("h").ifEmpty { null }
            }.getOrNull()
            done(h)
        }
    }

    /** Opens the system print dialog, whose "Save as PDF" destination writes the PDF. */
    fun printPdf(act: Activity, web: WebView, title: String) {
        val pm = act.getSystemService(android.content.Context.PRINT_SERVICE) as android.print.PrintManager
        pm.print(title, web.createPrintDocumentAdapter(title), android.print.PrintAttributes.Builder().build())
    }

    fun share(act: Activity, title: String, md: String) {
        val send = Intent(Intent.ACTION_SEND).setType("text/plain")
            .putExtra(Intent.EXTRA_SUBJECT, title).putExtra(Intent.EXTRA_TEXT, md)
        act.startActivity(Intent.createChooser(send, "Share Markdown"))
    }

    fun createDocument(name: String, mime: String): Intent =
        Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(mime)
            .putExtra(Intent.EXTRA_TITLE, name)

    val HTML_JS = """function(doc,css){
  css=css||'';
  var root=doc.documentElement.cloneNode(true);
  root.querySelectorAll('script,link[rel=stylesheet],style').forEach(function(n){n.remove();});
  root.querySelectorAll('a[href]').forEach(function(a){
    var h=a.getAttribute('href')||'';
    if(!/^(https?:|#)/i.test(h)){a.removeAttribute('href');}
  });
  var head=root.querySelector('head');
  var st=doc.createElement('style');st.textContent=css+'\nbody{max-width:860px;margin:0 auto;padding:12px}';
  head.appendChild(st);
  var m=doc.createElement('meta');m.name='generator';m.content='Railway History app';head.appendChild(m);
  var b=root.querySelector('body');
  var f=doc.createElement('p');f.style.cssText='font-size:12px;opacity:.7';
  f.textContent='Exported from the Railway History app. Text and figures belong to their credited sources; check the references and image credits before reuse.';
  b.appendChild(f);
  return '<!doctype html>\n'+root.outerHTML;
}"""

    // DOM -> Markdown. Pure function of the document, no app hooks, so it also runs in the Node test.
    val MD_JS = """function(doc){
  var out=[];
  function txt(n){return (n.textContent||'').replace(/\s+/g,' ').trim();}
  function abs(u){try{return new URL(u,doc.baseURI||location.href).href}catch(e){return u}}
  function web(u){return /^https?:/i.test(u||'');}
  function inline(n){
    var s='';
    n.childNodes.forEach(function(c){
      if(c.nodeType===3){s+=c.nodeValue.replace(/\s+/g,' ');return;}
      if(c.nodeType!==1)return;
      var t=c.tagName.toLowerCase(), cl=c.className&&c.className.baseVal===undefined?c.className:'';
      if(t==='script'||t==='style'||t==='svg'||c.classList.contains('backrefs'))return;
      if(t==='br'){s+='  \n';return;}
      if(c.classList.contains('tag')){var k=txt(c);if(k)s+=' ['+k+']';return;}
      if(t==='sup'){s+=c.classList.contains('ref')?txt(c).replace(/\]\[/g,'], ['):'^'+txt(c)+'^';return;}
      var inner=inline(c);
      if(c.classList.contains('credit'))inner=' '+inner;
      if(t==='b'||t==='strong'){var nx=c.nextSibling;s+=inner.trim()?'**'+inner.trim()+'**'+(nx&&nx.nodeType===3&&/^[A-Za-z0-9]/.test(nx.nodeValue)?' ':''):'';}
      else if(t==='i'||t==='em'){s+=inner.trim()?'*'+inner.trim()+'*':'';}
      else if(t==='code'){s+='`'+inner+'`';}
      else if(t==='a'){var h=c.getAttribute('href')||'';
        if(web(h)&&inner.trim())s+='['+inner.trim()+']('+h+')'; else s+=inner;}
      else if(t==='img'){var src=c.getAttribute('src')||'';var alt=c.getAttribute('alt')||'';
        s+=web(src)?'!['+alt+']('+src+')':(alt?'*[Image: '+alt+']*':'');}
      else s+=inner;
    });
    return s;
  }
  function cell(n){return inline(n).replace(/\|/g,'\\|').replace(/\s+/g,' ').trim();}
  function table(t){
    var rows=[].slice.call(t.querySelectorAll('tr')).filter(function(r){return r.closest('table')===t;});
    if(!rows.length)return;
    var data=rows.map(function(r){return [].slice.call(r.children).map(cell);});
    var w=Math.max.apply(null,data.map(function(r){return r.length;}));
    var hasHead=rows[0].querySelector('th')&&!rows[0].querySelector('td');
    var head=hasHead?data.shift():new Array(w).fill('');
    function line(r){while(r.length<w)r.push('');return '| '+r.join(' | ')+' |';}
    var cap=t.querySelector('caption');if(cap)out.push('**'+txt(cap)+'**');
    out.push([line(head),'|'+new Array(w+1).join(' --- |')].concat(data.map(line)).join('\n'));
  }
  function list(l,depth){
    var ord=l.tagName==='OL',i=0,pad=new Array(depth+1).join('   ');
    [].slice.call(l.children).forEach(function(li){
      if(li.tagName!=='LI')return;i++;
      var s='',subs=[];
      li.childNodes.forEach(function(c){
        if(c.nodeType===1&&(c.tagName==='UL'||c.tagName==='OL'))subs.push(c);
        else if(c.nodeType===3)s+=c.nodeValue.replace(/\s+/g,' ');
        else if(c.nodeType===1){var d=document.createElement('div');d.appendChild(c.cloneNode(true));s+=inline(d);}
      });
      out.push(pad+(ord?(li.value||i)+'. ':'- ')+s.trim());
      subs.forEach(function(x){list(x,depth+1);});
    });
  }
  function figure(f){
    var cap=f.querySelector('figcaption'),src=f.querySelector('.fsrc'),im=f.querySelector('img'),sv=f.querySelector('svg');
    if(im){var u=im.getAttribute('src')||'';if(web(u))out.push('!['+(im.getAttribute('alt')||'')+']('+u+')');}
    var c=cap?inline(cap).replace(/\s+/g,' ').trim():'';
    var alt=sv&&sv.getAttribute('aria-label');
    var line='*'+(sv?'[Chart or map] ':'')+(c||alt||'')+'*';
    if(sv&&alt&&c)line+='  \n'+alt;
    if(src)line+='  \nSource: '+inline(src).trim();
    out.push(line);
  }
  function block(n){
    n.childNodes.forEach(function(c){
      if(c.nodeType===3){var s=c.nodeValue.trim();if(s)out.push(s);return;}
      if(c.nodeType!==1)return;
      var t=c.tagName.toLowerCase();
      if(t==='script'||t==='style'||t==='nav'||t==='footer'||t==='svg'||c.classList.contains('toc')||c.classList.contains('tagkey'))return;
      if(/^h[1-6]$/.test(t)){var s=txt(c);if(s)out.push(new Array(+t[1]+1).join('#')+' '+s);return;}
      if(t==='p'){var s=inline(c).trim();if(s)out.push(s);return;}
      if(t==='ul'||t==='ol'){var start=out.length;list(c,0);var items=out.splice(start);out.push(items.join('\n'));return;}
      if(t==='table'){table(c);return;}
      if(t==='figure'){figure(c);return;}
      if(t==='blockquote'){var s=inline(c).trim();if(s)out.push('> '+s);return;}
      if(c.classList.contains('infobox')){
        var ti=c.querySelector('.ib-title');if(ti)out.push('### '+txt(ti));
        var sub=c.querySelector('.ib-sub');if(sub)out.push('*'+txt(sub)+'*');
        var cp=c.querySelector('.ib-cap'),sv=c.querySelector('svg');
        if(cp||sv)out.push('*'+(sv?'[Chart or map] ':'')+(cp?txt(cp):(sv.getAttribute('aria-label')||''))+'*');
        c.querySelectorAll('table').forEach(table);return;}
      if(c.classList.contains('ambox')){var s=inline(c).trim();if(s)out.push('> '+s);return;}
      if(c.classList.contains('kicker')){var s=txt(c);if(s)out.push('*'+s+'*');return;}
      var hasBlock=c.querySelector('p,h1,h2,h3,h4,ul,ol,table,figure,blockquote');
      if(hasBlock)block(c);else{var s=inline(c).trim();if(s)out.push(s);}
    });
  }
  var root=doc.querySelector('.wrap')||doc.body;
  block(root);
  var md=out.join('\n\n').replace(/\n{3,}/g,'\n\n').trim();
  return md+'\n\n---\n\n*Exported from the Railway History app. Text and figures belong to their credited sources; check the references and image credits above before reuse.*\n';
}"""
}
