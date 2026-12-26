package com.railhistory.app

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.media.MediaMetadata
import android.media.session.MediaSession
import android.media.session.PlaybackState
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.view.KeyEvent
import android.os.IBinder

/** What read-aloud tells the media card. [controls] is how card buttons, earbuds and the shade reach ReadAloud. */
object PlaybackBridge {
    interface Controls { fun onPlay(); fun onPause(); fun onNext(); fun onPrev(); fun onStop(); fun onSeek(ms: Long) {} }

    data class State(val articleId: String, val title: String, val detail: String, val playing: Boolean,
        /** Podcast episodes only: position and length, so the card gets a seek bar and skip buttons. */
        val posMs: Long = -1, val durMs: Long = -1) { val episode get() = durMs > 0 }

    @Volatile var state: State? = null
    @Volatile var controls: Controls? = null
}

/**
 * Foreground media service for read-aloud. It owns the MediaSession (lock screen card, shade / quick
 * settings media panel, headset and earbud buttons, Bluetooth transport controls) and the media-style
 * notification. The speech itself still runs in ReadAloud; this keeps the process alive and routes controls.
 */
class PlaybackService : Service() {
    private var session: MediaSession? = null
    private var foreground = false
    private val main = Handler(Looper.getMainLooper())
    private var taps = 0
    private val tapDone = Runnable {
        val n = taps; taps = 0
        val c = PlaybackBridge.controls ?: return@Runnable
        // Earbud taps: 1 or 2 = play/pause, 3 = next paragraph, 4+ = previous paragraph.
        when { n >= 4 -> c.onPrev(); n == 3 -> c.onNext(); else -> if (PlaybackBridge.state?.playing == true) c.onPause() else c.onPlay() }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        val nm = getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(NotificationChannel(CHANNEL, "Read-aloud", NotificationManager.IMPORTANCE_LOW).apply {
            description = "Controls for article read-aloud"; setShowBadge(false)
        })
        session = MediaSession(this, "RailwayHistoryReadAloud").apply {
            setCallback(object : MediaSession.Callback() {
                override fun onMediaButtonEvent(i: Intent): Boolean {
                    val e = if (Build.VERSION.SDK_INT >= 33) i.getParcelableExtra(Intent.EXTRA_KEY_EVENT, KeyEvent::class.java) else @Suppress("DEPRECATION") i.getParcelableExtra<KeyEvent>(Intent.EXTRA_KEY_EVENT)
                    if (e != null && (e.keyCode == KeyEvent.KEYCODE_HEADSETHOOK || e.keyCode == KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE)) {
                        if (e.action == KeyEvent.ACTION_DOWN && e.repeatCount == 0) {
                            taps++; main.removeCallbacks(tapDone); main.postDelayed(tapDone, 400)
                        }
                        return true
                    }
                    return super.onMediaButtonEvent(i)
                }
                override fun onPlay() { PlaybackBridge.controls?.onPlay() }
                override fun onPause() { PlaybackBridge.controls?.onPause() }
                override fun onSkipToNext() { PlaybackBridge.controls?.onNext() }
                override fun onSkipToPrevious() { PlaybackBridge.controls?.onPrev() }
                override fun onStop() { PlaybackBridge.controls?.onStop() }
                override fun onSeekTo(pos: Long) { PlaybackBridge.controls?.onSeek(pos) }
            })
            isActive = true
        }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACT_PLAY -> PlaybackBridge.controls?.onPlay()
            ACT_PAUSE -> PlaybackBridge.controls?.onPause()
            ACT_NEXT -> PlaybackBridge.controls?.onNext()
            ACT_PREV -> PlaybackBridge.controls?.onPrev()
            ACT_STOP -> PlaybackBridge.controls?.onStop()
            // Ignored when something new started playing in the meantime: stopping now would drop its foreground start.
            ACT_QUIT -> if (PlaybackBridge.state == null) { shutDown(); return START_NOT_STICKY }
        }
        val st = PlaybackBridge.state
        if (st == null) { shutDown(); return START_NOT_STICKY }
        render(st)
        return START_NOT_STICKY
    }

    private fun render(st: PlaybackBridge.State) {
        val s = session ?: return
        s.setMetadata(MediaMetadata.Builder()
            .putString(MediaMetadata.METADATA_KEY_TITLE, st.title)
            .putString(MediaMetadata.METADATA_KEY_ARTIST, st.detail)
            .putString(MediaMetadata.METADATA_KEY_ALBUM, "Railway History")
            .apply { if (st.episode) putLong(MediaMetadata.METADATA_KEY_DURATION, st.durMs) }
            .build())
        val actions = PlaybackState.ACTION_PLAY or PlaybackState.ACTION_PAUSE or PlaybackState.ACTION_PLAY_PAUSE or
            PlaybackState.ACTION_SKIP_TO_NEXT or PlaybackState.ACTION_SKIP_TO_PREVIOUS or PlaybackState.ACTION_STOP or
            (if (st.episode) PlaybackState.ACTION_SEEK_TO else 0L)
        s.setPlaybackState(PlaybackState.Builder().setActions(actions)
            .setState(if (st.playing) PlaybackState.STATE_PLAYING else PlaybackState.STATE_PAUSED, if (st.episode) st.posMs else PlaybackState.PLAYBACK_POSITION_UNKNOWN, if (st.playing) 1f else 0f)
            .build())
        val n = build(st, s)
        val nm = getSystemService(NotificationManager::class.java)
        if (st.playing) {
            if (Build.VERSION.SDK_INT >= 29) startForeground(ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK) else startForeground(ID, n)
            foreground = true
        } else {
            // Paused: keep the card (so earbuds / the card can resume) but let the system reclaim the service.
            if (foreground) { stopForeground(STOP_FOREGROUND_DETACH); foreground = false }
            nm.notify(ID, n)
        }
    }

    private fun act(action: String, code: Int): PendingIntent =
        PendingIntent.getService(this, code, Intent(this, PlaybackService::class.java).setAction(action), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)

    private fun build(st: PlaybackBridge.State, s: MediaSession): Notification {
        val open = PendingIntent.getActivity(this, 0,
            (if (st.episode) PodcastActivity.intent(this, st.articleId) else Intent(this, ReaderActivity::class.java).putExtra("id", st.articleId).putExtra("via", "media"))
                .addFlags(Intent.FLAG_ACTIVITY_REORDER_TO_FRONT or Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        fun a(icon: Int, label: String, pi: PendingIntent) = Notification.Action.Builder(android.graphics.drawable.Icon.createWithResource(this, icon), label, pi).build()
        return Notification.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_stat_listen)
            .setContentTitle(st.title).setContentText(st.detail)
            .setContentIntent(open).setDeleteIntent(act(ACT_STOP, 5))
            .setVisibility(Notification.VISIBILITY_PUBLIC)
            .setOnlyAlertOnce(true).setShowWhen(false).setOngoing(st.playing)
            .addAction(a(android.R.drawable.ic_media_previous, if (st.episode) "Back 15 seconds" else "Previous paragraph", act(ACT_PREV, 1)))
            .addAction(if (st.playing) a(android.R.drawable.ic_media_pause, "Pause", act(ACT_PAUSE, 2)) else a(android.R.drawable.ic_media_play, "Play", act(ACT_PLAY, 3)))
            .addAction(a(android.R.drawable.ic_media_next, if (st.episode) "Forward 30 seconds" else "Next paragraph", act(ACT_NEXT, 4)))
            .setStyle(Notification.MediaStyle().setMediaSession(s.sessionToken).setShowActionsInCompactView(0, 1, 2))
            .build()
    }

    private fun shutDown() {
        stopForeground(STOP_FOREGROUND_REMOVE); foreground = false
        getSystemService(NotificationManager::class.java).cancel(ID)
        stopSelf()
    }

    override fun onDestroy() {
        main.removeCallbacks(tapDone)
        session?.run { isActive = false; release() }; session = null
        super.onDestroy()
    }

    companion object {
        private const val CHANNEL = "readaloud"
        private const val ID = 4107
        const val ACT_PLAY = "rh.media.play"; const val ACT_PAUSE = "rh.media.pause"; const val ACT_NEXT = "rh.media.next"
        const val ACT_PREV = "rh.media.prev"; const val ACT_STOP = "rh.media.stop"; const val ACT_QUIT = "rh.media.quit"

        /** Pushes the latest state to the card. Starts the service as a foreground one while playing. */
        fun publish(ctx: Context, st: PlaybackBridge.State) {
            PlaybackBridge.state = st
            val i = Intent(ctx, PlaybackService::class.java)
            try { if (st.playing) ctx.startForegroundService(i) else ctx.startService(i) } catch (_: Exception) {}
        }

        fun quit(ctx: Context) {
            PlaybackBridge.state = null
            try { ctx.startService(Intent(ctx, PlaybackService::class.java).setAction(ACT_QUIT)) } catch (_: Exception) {}
        }
    }
}
