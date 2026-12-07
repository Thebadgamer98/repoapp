package com.railhistory.app

import android.app.AlertDialog
import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.util.Log
import android.provider.Settings
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import android.speech.tts.Voice
import android.view.View
import android.webkit.WebView
import android.widget.TextView
import android.widget.Toast
import org.json.JSONArray
import org.json.JSONTokener
import java.util.Locale

/**
 * Read-aloud for the reader, using Android's own text-to-speech engine, so it is offline and
 * free and uses whichever voices the phone has (Google, Samsung, or a Microsoft/Azure-based engine
 * if one is installed). Reads the article body paragraph by paragraph and skips the infobox,
 * tables, figures, citation marks and the references onwards.
 */
class ReadAloud(
    private val ctx: Context,
    private val web: WebView,
    private val bar: View,
    private val btnPlay: TextView,
    private val btnPrev: TextView,
    private val btnNext: TextView,
    private val btnSpeed: TextView,
    private val btnVoice: TextView,
    private val status: TextView,
    private val runOnUi: (Runnable) -> Unit,
) {
    private var tts: TextToSpeech? = null
    private var ready = false
    private var paras: List<String> = emptyList()
    private var index = 0
    private var chunkStarts: List<Int> = emptyList()
    private var playing = false
    private val prefs = ctx.getSharedPreferences("readaloud", Context.MODE_PRIVATE)
    private val speeds = floatArrayOf(0.8f, 1f, 1.2f, 1.5f, 1.8f)
    private var speedIx = prefs.getInt("speed", 1).coerceIn(0, speeds.size - 1)

    init {
        btnPlay.setOnClickListener { if (playing) pause() else play() }
        btnPrev.setOnClickListener { jump(-1) }
        btnNext.setOnClickListener { jump(1) }
        btnSpeed.setOnClickListener {
            speedIx = (speedIx + 1) % speeds.size
            prefs.edit().putInt("speed", speedIx).apply()
            applySpeed(); restartCurrent()
        }
        btnVoice.setOnClickListener { pickVoice() }
        applySpeed()
    }

    val isOpen get() = bar.visibility == View.VISIBLE

    /** Shows or hides the player; starts reading from the top of the visible page when shown. */
    fun toggle() { if (isOpen) close() else open() }

    private fun open() {
        bar.visibility = View.VISIBLE
        status.text = "Preparing voice…"
        if (tts == null) {
            tts = TextToSpeech(ctx) { code ->
                runOnUi(Runnable {
                    if (code != TextToSpeech.SUCCESS) { status.text = "No speech engine on this phone"; return@Runnable }
                    ready = true
                    setup()
                    loadParagraphs { play() }
                })
            }
        } else loadParagraphs { play() }
    }

    fun close() {
        stopSpeaking(); playing = false
        bar.visibility = View.GONE
        web.evaluateJavascript("(function(){var e=document.querySelector('.rh-speaking');if(e)e.classList.remove('rh-speaking');if(window.CSS&&CSS.highlights)CSS.highlights.clear();})()", null)
    }

    fun shutdown() { tts?.stop(); tts?.shutdown(); tts = null }

    private fun setup() {
        val t = tts ?: return
        t.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(id: String) {}
            // Word-level progress (API 26+; only engines that report it, e.g. Google's, will drive this).
            override fun onRangeStart(id: String, start: Int, end: Int, frame: Int) {
                val parts = id.removePrefix("p").substringBefore("_last").split("_")
                val n = parts.getOrNull(0)?.toIntOrNull() ?: return
                val k = parts.getOrNull(1)?.toIntOrNull() ?: return
                val base = chunkStarts.getOrNull(k) ?: return
                runOnUi(Runnable { if (playing && n == index) markWord(n, base + start, base + end) })
            }
            override fun onDone(id: String) {
                val n = id.removePrefix("p").substringBefore("_").toIntOrNull() ?: return
                // Long paragraphs are queued as several chunks; only the last one advances.
                if (!id.endsWith("_last")) return
                runOnUi(Runnable { if (playing && n == index) { index++; speakCurrent() } })
            }
            @Deprecated("Deprecated in Java")
            override fun onError(id: String) { runOnUi(Runnable { status.text = "Speech error"; playing = false; updatePlay() }) }
        })
        // Prefer the saved voice, else the best English voice that works offline.
        val saved = prefs.getString("voice", null)
        val voices = englishVoices()
        val v = voices.firstOrNull { it.name == saved } ?: voices.firstOrNull { !it.isNetworkConnectionRequired } ?: voices.firstOrNull()
        if (v != null) runCatching { t.voice = v } else t.language = Locale.US
        applySpeed()
    }

    private fun englishVoices(): List<Voice> =
        (tts?.voices ?: emptySet()).filter { it.locale.language == "en" && !it.features.contains("notInstalled") }
            .sortedWith(compareBy<Voice> { it.isNetworkConnectionRequired }.thenByDescending { it.quality }.thenBy { it.name })

    private fun applySpeed() {
        tts?.setSpeechRate(speeds[speedIx])
        btnSpeed.text = (if (speeds[speedIx] % 1f == 0f) speeds[speedIx].toInt().toString() else speeds[speedIx].toString()) + "×"
    }

    // The article body, in reading order, without infobox/tables/figures/citation marks/references.
    private fun loadParagraphs(then: () -> Unit) {
        val js = """(function(){
            var skip='.infobox,.toc,figure,table,svg,.ambox,.ib-cap,.legend,.backrefs,script,style';
            var stop={references:1,'further-reading':1,'see-also':1,notes:1,sources:1};
            var out=[],n=0;var els=document.querySelectorAll('.wrap h1,.wrap h2,.wrap h3,.wrap p,.wrap li');
            for(var i=0;i<els.length;i++){var e=els[i];
              if(e.tagName=='H2'&&stop[e.id])break;
              if(e.closest(skip))continue;
              if(e.tagName=='LI'&&e.querySelector('p'))continue;
              var c=e.cloneNode(true);[].forEach.call(c.querySelectorAll('sup,'+skip),function(x){x.remove();});
              var t=c.textContent.replace(/\s+/g,' ').trim();
              if(t.length<2)continue;
              e.setAttribute('data-rh-tts',n++);out.push(t);}
            if(!document.getElementById('rh-tts-style')){var s=document.createElement('style');s.id='rh-tts-style';
              s.textContent='.rh-speaking{background:rgba(201,150,60,.28);box-shadow:-6px 0 0 rgba(201,150,60,.28),6px 0 0 rgba(201,150,60,.28);border-radius:3px}::highlight(rh-word){background-color:#e0902a;color:#000}';
              document.head.appendChild(s);}
            return JSON.stringify(out);})()"""
        web.evaluateJavascript(js) { res ->
            val arr = runCatching { JSONArray(JSONTokener(res).nextValue() as String) }.getOrNull()
            paras = if (arr == null) emptyList() else (0 until arr.length()).map { arr.getString(it) }
            index = 0
            Log.i("RHListen", "paragraphs=${paras.size} first=${paras.firstOrNull()?.take(60)} voices=${englishVoices().size} engine=${tts?.defaultEngine}")
            if (paras.isEmpty()) { status.text = "Nothing to read here" } else then()
        }
    }

    private fun play() {
        if (!ready || paras.isEmpty()) return
        playing = true; updatePlay(); speakCurrent()
    }

    private fun pause() { playing = false; stopSpeaking(); updatePlay() }

    private fun jump(d: Int) {
        if (paras.isEmpty()) return
        index = (index + d).coerceIn(0, paras.size - 1)
        if (playing) speakCurrent() else highlight()
    }

    private fun restartCurrent() { if (playing) speakCurrent() }

    private fun stopSpeaking() { tts?.stop() }

    private fun updatePlay() { btnPlay.text = if (playing) "⏸" else "▶" }

    private fun speakCurrent() {
        val t = tts ?: return
        if (index >= paras.size) { playing = false; index = paras.size - 1; updatePlay(); status.text = "Finished"; return }
        highlight()
        Log.i("RHListen", "speak #$index: ${paras[index].take(50)}")
        val chunks = split(paras[index])
        var pos = 0
        chunkStarts = chunks.map { c -> val i = paras[index].indexOf(c, pos).coerceAtLeast(pos); pos = i + c.length; i }
        t.stop()
        chunks.forEachIndexed { k, c ->
            val id = "p${index}_${k}" + if (k == chunks.size - 1) "_last" else ""
            t.speak(c, TextToSpeech.QUEUE_ADD, Bundle(), id)
        }
    }

    // Engines cap input length (about 4000 chars); split very long paragraphs at sentence ends.
    private fun split(s: String): List<String> {
        if (s.length <= 1500) return listOf(s)
        val out = ArrayList<String>(); val sb = StringBuilder()
        for (sentence in s.split(Regex("(?<=[.!?])\\s+"))) {
            if (sb.length + sentence.length > 1500 && sb.isNotEmpty()) { out.add(sb.toString()); sb.setLength(0) }
            sb.append(sentence).append(' ')
        }
        if (sb.isNotBlank()) out.add(sb.toString().trim())
        return out
    }

    // Highlights the spoken word (offsets into the normalised paragraph text) using the CSS Custom Highlight API.
    private fun markWord(n: Int, s: Int, e: Int) {
        web.evaluateJavascript(
            """(function(n,s,e){var el=document.querySelector('[data-rh-tts="'+n+'"]');if(!el||!window.CSS||!CSS.highlights)return;
            var skip='sup,.infobox,.toc,figure,table,svg,.ambox,.ib-cap,.legend,.backrefs,script,style';
            var w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT),m=[],prev=true,t;
            while(t=w.nextNode()){var p=t.parentElement;if(p&&p.closest(skip))continue;var d=t.data;
              for(var i=0;i<d.length;i++){if(/\s/.test(d[i])){if(!prev){m.push([t,i]);prev=true;}}else{m.push([t,i]);prev=false;}}}
            if(s>=m.length)return;e=Math.min(e,m.length);if(e<=s)return;
            var r=document.createRange();r.setStart(m[s][0],m[s][1]);r.setEnd(m[e-1][0],m[e-1][1]+1);
            CSS.highlights.set('rh-word',new Highlight(r));
            var b=r.getBoundingClientRect();if(b.top<90||b.bottom>innerHeight-90)window.scrollBy({top:b.top-innerHeight/2,behavior:'smooth'});
            })($n,$s,$e)""", null)
    }

    private fun highlight() {
        status.text = "Paragraph ${index + 1} of ${paras.size}"
        web.evaluateJavascript(
            "(function(){var o=document.querySelector('.rh-speaking');if(o)o.classList.remove('rh-speaking');if(window.CSS&&CSS.highlights)CSS.highlights.clear();" +
                "var e=document.querySelector('[data-rh-tts=\"$index\"]');if(e){e.classList.add('rh-speaking');" +
                "e.scrollIntoView({block:'center',behavior:'smooth'});}})()", null)
    }

    private fun pickVoice() {
        val t = tts
        if (t == null) { Toast.makeText(ctx, "Start read-aloud first", Toast.LENGTH_SHORT).show(); return }
        val vs = englishVoices()
        if (vs.isEmpty()) { openVoiceSettings(); return }
        val cur = t.voice?.name
        val labels = vs.map { v ->
            val q = when { v.quality >= Voice.QUALITY_VERY_HIGH -> "very high"; v.quality >= Voice.QUALITY_HIGH -> "high"; else -> "normal" }
            "${v.name}  ·  ${v.locale.displayCountry.ifEmpty { v.locale.language }}, $q, " + if (v.isNetworkConnectionRequired) "needs internet" else "offline"
        }.toTypedArray()
        AlertDialog.Builder(ctx).setTitle("Voice (best offline first)")
            .setSingleChoiceItems(labels, vs.indexOfFirst { it.name == cur }) { d, i ->
                runCatching { t.voice = vs[i] }
                prefs.edit().putString("voice", vs[i].name).apply()
                d.dismiss(); restartCurrent()
            }
            .setNeutralButton("Get more voices") { _, _ -> openVoiceSettings() }
            .setNegativeButton("Cancel", null).show()
    }

    private fun openVoiceSettings() {
        val i = Intent("com.android.settings.TTS_SETTINGS").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        try { ctx.startActivity(i) } catch (_: Exception) {
            try { ctx.startActivity(Intent(Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } catch (_: Exception) {}
        }
    }
}
