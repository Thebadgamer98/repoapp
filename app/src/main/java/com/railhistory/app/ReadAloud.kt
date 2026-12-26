package com.railhistory.app

import android.app.AlertDialog
import android.content.BroadcastReceiver
import android.content.IntentFilter
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import androidx.core.content.ContextCompat
import android.content.Context
import android.content.Intent
import android.net.ConnectivityManager
import java.io.File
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
    /** Shown on the lock screen / shade media card. Set by the reader. */
    var articleId: String = ""
    var articleTitle: String = "Railway History"
    /** Paragraph to start from the next time the text is loaded (used when the background player takes over). */
    var startIndex = 0
    /** Called (on the main thread) when the last paragraph has been read. */
    var onArticleFinished: (() -> Unit)? = null
    /** Called when this player starts while another one owns the media card. */
    var onTakeOver: (() -> Unit)? = null
    /** Called after close(). */
    var onClosed: (() -> Unit)? = null
    /** Hand-over to the next player: leave the media card and service running when closing. */
    var keepCardOnClose = false
    val currentIndex get() = index
    val isPlaying get() = playing

    private val audio = ctx.getSystemService(Context.AUDIO_SERVICE) as AudioManager
    private var focusReq: AudioFocusRequest? = null
    private var resumeOnGain = false
    private var noisyRegistered = false
    private val noisy = object : BroadcastReceiver() {
        override fun onReceive(c: Context?, i: Intent?) { if (playing) runOnUi(Runnable { pause() }) } // headphones unplugged / Bluetooth lost
    }
    private val focusListener = AudioManager.OnAudioFocusChangeListener { change ->
        runOnUi(Runnable {
            when (change) {
                AudioManager.AUDIOFOCUS_GAIN -> if (resumeOnGain && !playing) { resumeOnGain = false; play() }
                AudioManager.AUDIOFOCUS_LOSS -> { resumeOnGain = false; if (playing) pause() }
                else -> if (playing) { resumeOnGain = true; pause() } // transient loss or "duck": pause, resume when it ends
            }
        })
    }
    // Card buttons, earbud clicks and the shade controls all arrive here (on the main thread).
    private val controls = object : PlaybackBridge.Controls {
        override fun onPlay() { if (isOpen && !playing) play() }
        override fun onPause() { if (playing) pause() }
        override fun onNext() { if (isOpen) jump(1) }
        override fun onPrev() { if (isOpen) jump(-1) }
        override fun onStop() { if (isOpen) close() }
    }

    // Optional on-device neural voice (Kokoro). The pack is downloaded once into filesDir/kokoro, never bundled.
    private val pack = KokoroDownloader(File(ctx.filesDir, "kokoro"), KokoroPack.files)
    private var kokoro: KokoroEngine? = null
    private var kplayer: KokoroPlayer? = null
    // Piper voices (British female first). Each voice is its own ~67 MB download; the pronunciation data is shared.
    private val piperStore = PiperStore(File(ctx.filesDir, "piper"))
    private var piper: PiperEngine? = null
    private var piperDl: KokoroDownloader? = null
    private fun piperVoice(): PiperVoice = PiperPack.byId(prefs.getString("pvoice", null) ?: "") ?: PiperPack.voices.first()
    private val engineName get() = prefs.getString("engine", "system")
    private var kMode = false
    @Volatile private var downloading = false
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

    private val mediaAttrs = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()

    val isOpen get() = bar.visibility == View.VISIBLE

    /** Shows or hides the player; starts reading from the top of the visible page when shown. */
    fun toggle() { if (isOpen) close() else open() }

    private fun open() {
        bar.visibility = View.VISIBLE
        PlaybackBridge.controls = controls
        if (engineName == "piper") {
            status.text = "Checking British voice…"
            Thread {
                val ok = piperStore.isInstalled(piperVoice())
                runOnUi(Runnable { if (ok) startPiper() else { prefs.edit().putString("engine", "system").apply(); openSystem() } })
            }.start()
        } else if (engineName == "kokoro") {
            status.text = "Checking neural voice…"
            Thread {
                val ok = pack.isReady()
                runOnUi(Runnable {
                    if (ok) startKokoro()
                    else { prefs.edit().putString("engine", "system").apply(); openSystem() }
                })
            }.start()
        } else openSystem()
    }

    private fun openSystem() {
        kMode = false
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
        stopSpeaking(); playing = false; resumeOnGain = false; updatePlay()
        // Only the player that owns the media card may remove it (a podcast episode may have taken over).
        if (!keepCardOnClose && PlaybackBridge.controls === controls) PlaybackService.quit(ctx)
        if (PlaybackBridge.controls === controls) PlaybackBridge.controls = null
        bar.visibility = View.GONE
        onClosed?.invoke()
        web.evaluateJavascript("(function(){var e=document.querySelector('.rh-speaking');if(e)e.classList.remove('rh-speaking');if(window.CSS&&CSS.highlights)CSS.highlights.clear();})()", null)
    }

    fun shutdown() {
        if (isOpen) close()
        tts?.stop(); tts?.shutdown(); tts = null
        kplayer?.stop(); kokoro?.let { e -> Thread { e.close() }.start() }; kokoro = null; kplayer = null
        piper?.let { e -> Thread { e.close() }.start() }; piper = null
        pack.cancel(); piperDl?.cancel()
    }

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
        t.setAudioAttributes(mediaAttrs)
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
            index = startIndex.coerceIn(0, maxOf(0, paras.size - 1)); startIndex = 0
            Log.i("RHListen", "paragraphs=${paras.size} first=${paras.firstOrNull()?.take(60)} voices=${englishVoices().size} engine=${tts?.defaultEngine}")
            if (paras.isEmpty()) { status.text = "Nothing to read here" } else then()
        }
    }

    private fun play() {
        if (paras.isEmpty() || (!kMode && !ready)) return
        if (PlaybackBridge.controls !== controls) { onTakeOver?.invoke(); PlaybackBridge.controls = controls }
        playing = true; updatePlay(); speakCurrent()
    }

    private fun pause() { playing = false; stopSpeaking(); updatePlay() }

    private fun jump(d: Int) {
        if (paras.isEmpty()) return
        index = (index + d).coerceIn(0, paras.size - 1)
        if (playing) { highlight(true); speakCurrent() } else highlight(true)
    }

    // A speed change keeps Kokoro on the same sentence; the system engine restarts the paragraph.
    private fun restartCurrent() { if (playing) { if (kMode) speakKokoro(kplayer?.takeIf { it.para == index }?.charPos ?: 0) else speakCurrent() } }

    private fun stopSpeaking() { tts?.stop(); kplayer?.stop() }

    private fun updatePlay() {
        btnPlay.text = if (playing) "⏸" else "▶"
        if (playing) {
            if (focusReq == null) {
                focusReq = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setAudioAttributes(mediaAttrs)
                    .setOnAudioFocusChangeListener(focusListener).build()
                audio.requestAudioFocus(focusReq!!)
            }
            if (!noisyRegistered) { ContextCompat.registerReceiver(ctx, noisy, IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY), ContextCompat.RECEIVER_NOT_EXPORTED); noisyRegistered = true }
        } else {
            if (!resumeOnGain) focusReq?.let { audio.abandonAudioFocusRequest(it); focusReq = null }
            if (noisyRegistered) { runCatching { ctx.unregisterReceiver(noisy) }; noisyRegistered = false }
        }
        publish()
    }

    private fun publish() {
        if (!isOpen || paras.isEmpty() || PlaybackBridge.controls !== controls) return
        PlaybackService.publish(ctx, PlaybackBridge.State(articleId, articleTitle, "Paragraph ${index + 1} of ${paras.size}", playing))
    }

    private fun speakCurrent() {
        if (kMode) { speakKokoro(0); return }
        val t = tts ?: return
        if (index >= paras.size) { playing = false; index = paras.size - 1; updatePlay(); status.text = "Finished"; onArticleFinished?.invoke(); return }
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
            })($n,$s,$e)""", null)
    }

    // Scrolls only when [scroll] is true (explicit prev/next/start); audio advancing never moves the page.
    private fun highlight(scroll: Boolean = false) {
        status.text = "Paragraph ${index + 1} of ${paras.size}"
        publish()
        web.evaluateJavascript(
            "(function(){var o=document.querySelector('.rh-speaking');if(o)o.classList.remove('rh-speaking');if(window.CSS&&CSS.highlights)CSS.highlights.clear();" +
                "var e=document.querySelector('[data-rh-tts=\"$index\"]');if(e){e.classList.add('rh-speaking');" +
                (if (scroll) "e.scrollIntoView({block:'center',behavior:'smooth'});" else "") + "}})()", null)
    }

    private fun pickVoice() {
        if (downloading) { askCancelDownload(); return }
        val present = pack.looksPresent()
        val onPiper = kMode && engineName == "piper"; val onKokoro = kMode && !onPiper
        val items = arrayOf(
            (if (!kMode) "✓ " else "") + "Phone voice (system speech engine)",
            (if (onPiper) "✓ " else "") + "British voices (Piper, runs on this phone)…",
            (if (onKokoro) "✓ " else "") + "Neural voice (Kokoro, runs on this phone)" + if (present) "" else " – one-time ${KokoroPack.totalBytes / 1_000_000} MB download",
            "Choose a voice…",
        ) + (if (present || piperStore.installedIds().isNotEmpty()) arrayOf("Remove downloaded neural voices") else emptyArray())
        AlertDialog.Builder(ctx).setTitle("Read-aloud voice").setItems(items) { _, i ->
            when (i) {
                0 -> if (kMode) switchEngine(false) else pickSystemVoice()
                1 -> pickPiper()
                2 -> if (onKokoro) pickKokoroVoice() else if (present) switchEngine(true) else confirmDownload()
                3 -> if (onPiper) pickPiper() else if (onKokoro) pickKokoroVoice() else pickSystemVoice()
                4 -> removePack()
            }
        }.setNegativeButton("Cancel", null).show()
    }

    private fun switchEngine(kok: Boolean) {
        stopSpeaking(); val was = playing; playing = false; updatePlay()
        prefs.edit().putString("engine", if (kok) "kokoro" else "system").apply()
        piper?.let { e -> Thread { e.close() }.start() }; piper = null
        if (kok) startKokoro() else {
            kMode = false
            if (tts == null) openSystem() else { status.text = "Phone voice"; if (was) play() }
        }
    }

    // ---- Kokoro neural voice ----------------------------------------------------------------

    private fun confirmDownload() {
        val mb = KokoroPack.totalBytes / 1_000_000
        val cm = ctx.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        val online = cm.activeNetwork != null
        val metered = cm.isActiveNetworkMetered
        if (!online) { Toast.makeText(ctx, "No internet connection. Connect and try again.", Toast.LENGTH_LONG).show(); return }
        AlertDialog.Builder(ctx).setTitle("Download neural voice?")
            .setMessage("Kokoro is a natural-sounding voice that runs entirely on your phone. It needs a one-time download of about $mb MB, kept in the app's private storage (it is not part of the app itself).\n\n" +
                (if (metered) "You are on mobile data (or a metered connection), so this will use $mb MB of it." else "You are on an unmetered connection.") +
                "\n\nIt resumes if interrupted. Keep the app open while it downloads.")
            .setPositiveButton(if (metered) "Download on mobile data" else "Download") { _, _ -> startDownload() }
            .setNegativeButton("Not now", null).show()
    }

    private fun startDownload() {
        downloading = true
        val total = KokoroPack.totalBytes
        var lastPct = -1
        status.text = "Downloading neural voice… 0%"
        Thread {
            val r = pack.download { done, _ ->
                val pct = (done * 100 / total).toInt()
                if (pct != lastPct) { lastPct = pct; runOnUi(Runnable { status.text = "Downloading neural voice… $pct% (${done / 1_000_000} of ${total / 1_000_000} MB)" }) }
            }
            runOnUi(Runnable {
                downloading = false
                when (r) {
                    is DownloadResult.Ready -> { Toast.makeText(ctx, "Neural voice downloaded and verified", Toast.LENGTH_SHORT).show(); switchEngine(true) }
                    is DownloadResult.Cancelled -> status.text = "Download paused. Tap the voice button to resume."
                    is DownloadResult.Failed -> {
                        status.text = "Neural voice download failed"
                        AlertDialog.Builder(ctx).setTitle("Download failed").setMessage(r.message)
                            .setPositiveButton(if (r.canRetry) "Retry" else "OK") { _, _ -> if (r.canRetry) confirmDownload() }
                            .setNegativeButton("Close", null).show()
                    }
                }
            })
        }.start()
    }

    private fun askCancelDownload() {
        AlertDialog.Builder(ctx).setTitle("Downloading voice").setMessage("Pause the download? What is already downloaded is kept and resumed next time.")
            .setPositiveButton("Pause") { _, _ -> pack.cancel(); piperDl?.cancel() }.setNegativeButton("Keep downloading", null).show()
    }

    private fun removePack() {
        AlertDialog.Builder(ctx).setTitle("Remove neural voices?").setMessage("Frees the Kokoro pack and every downloaded Piper voice. You can download them again later.")
            .setPositiveButton("Remove") { _, _ ->
                stopSpeaking(); playing = false; updatePlay()
                kokoro?.let { e -> Thread { e.close() }.start() }; kokoro = null; kplayer = null
                piper?.let { e -> Thread { e.close() }.start() }; piper = null
                piperStore.removeAll(); pack.remove(); prefs.edit().putString("engine", "system").apply()
                kMode = false; if (tts == null) openSystem() else status.text = "Phone voice"
            }.setNegativeButton("Cancel", null).show()
    }

    private fun startKokoro() {
        kMode = true
        status.text = "Loading neural voice…"
        loadParagraphs {
            val e = kokoro ?: KokoroEngine(File(ctx.filesDir, "kokoro"), ctx).also { kokoro = it }
            Thread {
                val err = runCatching { e.load() }.exceptionOrNull()
                runOnUi(Runnable {
                    if (err != null) {
                        Log.e("RHKokoro", "load failed", err)
                        status.text = "Neural voice failed to load; using phone voice"
                        prefs.edit().putString("engine", "system").apply(); kokoro = null
                        kMode = false; if (tts == null) openSystem() else Unit
                    } else { kplayer = KokoroPlayer(e, runOnUi); play() }
                })
            }.start()
        }
    }

    private fun kokoroVoice(e: KokoroEngine): String {
        val saved = prefs.getString("kvoice", "af_heart")!!
        return if (saved in e.voiceNames) saved else e.voiceNames.firstOrNull() ?: "af_heart"
    }

    private fun speakKokoro(fromChar: Int) {
        val pl = kplayer ?: return
        val vid = if (engineName == "piper") piperVoice().id else (kokoro ?: return).let { kokoroVoice(it) }
        if (index >= paras.size) { playing = false; updatePlay(); status.text = "Finished"; onArticleFinished?.invoke(); return }
        if (fromChar == 0) highlight(false)
        status.text = "Paragraph ${index + 1} of ${paras.size} · neural voice · preparing…"
        pl.start(paras, index, fromChar, vid, speeds[speedIx],
            onSentence = { p, s, en ->
                if (p != index || status.text.endsWith("preparing…")) { index = p; highlight(); status.text = "Paragraph ${index + 1} of ${paras.size} · neural voice" }
                markWord(p, s, en) // Kokoro gives no word timings, so this marks the whole sentence
            },
            onFinished = { playing = false; updatePlay(); status.text = "Finished"; onArticleFinished?.invoke() },
            onError = { m -> Log.e("RHKokoro", "playback error: $m"); playing = false; updatePlay(); status.text = "Neural voice error: $m" })
    }

    private fun pickKokoroVoice() {
        val e = kokoro ?: run { Toast.makeText(ctx, "Neural voice is still loading", Toast.LENGTH_SHORT).show(); return }
        val opts = KokoroEngine.featured.filter { it.first in e.voiceNames }
        val cur = kokoroVoice(e)
        AlertDialog.Builder(ctx).setTitle("Neural voice")
            .setSingleChoiceItems(opts.map { it.second }.toTypedArray(), opts.indexOfFirst { it.first == cur }) { d, i ->
                val v = opts[i].first; d.dismiss()
                if (v.startsWith("b") && !e.hasBritish) confirmBritish(e, v) else { prefs.edit().putString("kvoice", v).apply(); restartCurrent() }
            }.setNegativeButton("Cancel", null).show()
    }

    // British voices sound best with British pronunciation; offer the small extra download once.
    private fun confirmBritish(e: KokoroEngine, voice: String) {
        val mb = KokoroPack.britishBytes / 1_000_000
        fun use() { prefs.edit().putString("kvoice", voice).apply(); restartCurrent() }
        AlertDialog.Builder(ctx).setTitle("British pronunciation?")
            .setMessage("British voices use a small extra pronunciation dictionary (about $mb MB, one time). Without it they still work but pronounce words the American way.")
            .setPositiveButton("Download") { _, _ ->
                status.text = "Downloading British pronunciation…"
                Thread {
                    val r = KokoroDownloader(File(ctx.filesDir, "kokoro"), KokoroPack.britishFiles).download { _, _ -> }
                    if (r is DownloadResult.Ready) runCatching { e.loadBritish() }
                    runOnUi(Runnable {
                        if (r !is DownloadResult.Ready) Toast.makeText(ctx, "British dictionary download failed; using American pronunciation", Toast.LENGTH_LONG).show()
                        use()
                    })
                }.start()
            }
            .setNegativeButton("Not now") { _, _ -> use() }.show()
    }

    // ---- Piper voices -------------------------------------------------------------------------

    private fun pickPiper() {
        val cur = piperVoice().id; val onPiper = kMode && engineName == "piper"
        val labels = PiperPack.voices.map { v ->
            (if (onPiper && v.id == cur) "✓ " else "") + v.label + if (piperStore.isInstalled(v)) "" else " – ${v.archive.size / 1_000_000} MB download"
        }.toTypedArray()
        AlertDialog.Builder(ctx).setTitle("British voices (Piper)")
            .setItems(labels) { _, i ->
                val v = PiperPack.voices[i]
                if (piperStore.isInstalled(v)) switchPiper(v) else confirmPiperDownload(v)
            }.setNegativeButton("Cancel", null).show()
    }

    private fun switchPiper(v: PiperVoice) {
        stopSpeaking(); playing = false; updatePlay()
        prefs.edit().putString("engine", "piper").putString("pvoice", v.id).apply()
        piper?.let { e -> Thread { e.close() }.start() }; piper = null; kplayer = null
        startPiper()
    }

    private fun confirmPiperDownload(v: PiperVoice) {
        val mb = v.archive.size / 1_000_000
        val cm = ctx.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        if (cm.activeNetwork == null) { Toast.makeText(ctx, "No internet connection. Connect and try again.", Toast.LENGTH_LONG).show(); return }
        val metered = cm.isActiveNetworkMetered
        AlertDialog.Builder(ctx).setTitle("Download ${v.label.substringBefore(" (")}?")
            .setMessage("A natural-sounding British voice that runs on your phone. One-time download of about $mb MB (kept in the app's private storage, not part of the app). " +
                "Voice licence: ${v.license}.\n\n" + (if (metered) "You are on mobile data (or a metered connection)." else "You are on an unmetered connection.") + "\n\nIt resumes if interrupted. Keep the app open while it downloads.")
            .setPositiveButton(if (metered) "Download on mobile data" else "Download") { _, _ -> startPiperDownload(v) }
            .setNegativeButton("Not now", null).show()
    }

    private fun startPiperDownload(v: PiperVoice) {
        downloading = true
        val total = v.archive.size; var lastPct = -1
        status.text = "Downloading voice… 0%"
        Thread {
            val r = piperStore.install(v, { d, f -> KokoroDownloader(d, listOf(f)).also { piperDl = it } }) { done, _ ->
                val pct = (done * 100 / total).toInt()
                if (pct != lastPct) { lastPct = pct; runOnUi(Runnable { status.text = if (done >= total) "Unpacking voice… (about a minute)" else "Downloading voice… $pct% (${done / 1_000_000} of ${total / 1_000_000} MB)" }) }
            }
            runOnUi(Runnable {
                downloading = false; piperDl = null
                when (r) {
                    is DownloadResult.Ready -> { Toast.makeText(ctx, "Voice downloaded and verified", Toast.LENGTH_SHORT).show(); switchPiper(v) }
                    is DownloadResult.Cancelled -> status.text = "Download paused. Tap the voice button to resume."
                    is DownloadResult.Failed -> {
                        status.text = "Voice download failed"
                        AlertDialog.Builder(ctx).setTitle("Download failed").setMessage(r.message)
                            .setPositiveButton(if (r.canRetry) "Retry" else "OK") { _, _ -> if (r.canRetry) confirmPiperDownload(v) }
                            .setNegativeButton("Close", null).show()
                    }
                }
            })
        }.start()
    }

    private fun startPiper() {
        kMode = true
        status.text = "Loading British voice…"
        val v = piperVoice()
        loadParagraphs {
            val e = PiperEngine(piperStore, v).also { piper = it }
            Thread {
                val err = runCatching { e.load() }.exceptionOrNull()
                runOnUi(Runnable {
                    if (err != null) {
                        Log.e("RHPiper", "load failed", err)
                        status.text = "British voice failed to load; using phone voice"
                        prefs.edit().putString("engine", "system").apply(); piper = null
                        kMode = false; if (tts == null) openSystem() else Unit
                    } else { kplayer = KokoroPlayer(e, runOnUi); play() }
                })
            }.start()
        }
    }

    private fun pickSystemVoice() {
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
