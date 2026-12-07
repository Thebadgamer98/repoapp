package com.railhistory.app

import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import java.io.File
import java.net.InetAddress
import java.net.ServerSocket
import java.net.Socket
import java.nio.file.Files
import java.util.Random

class KokoroDownloaderTest {
    private lateinit var dir: File
    private val data = ByteArray(3_000_000).also { Random(7).nextBytes(it) }
    private val sha = KokoroDownloader.sha256(data.inputStream())
    @Volatile private var hits = 0
    @Volatile private var rangeSeen: String? = null
    @Volatile private var corrupt = false

    private fun pack(url: String = url("/f.bin")) = listOf(PackFile("f.bin", url, sha, data.size.toLong()))

    // A tiny HTTP server on a plain ServerSocket (Android's unit-test classpath has no com.sun.net.httpserver).
    private lateinit var ss: ServerSocket
    private val port get() = ss.localPort
    private fun url(path: String) = "http://127.0.0.1:$port$path"

    @Before fun up() {
        dir = Files.createTempDirectory("kokoro").toFile()
        ss = ServerSocket(0, 50, InetAddress.getByName("127.0.0.1"))
        Thread {
            while (!ss.isClosed) {
                val c = try { ss.accept() } catch (e: Exception) { break }
                Thread { try { serve(c) } catch (_: Exception) {} finally { c.close() } }.start()
            }
        }.start()
    }

    private fun serve(c: Socket) {
        val rd = c.getInputStream().bufferedReader(Charsets.ISO_8859_1)
        val line = rd.readLine() ?: return
        var range: String? = null
        while (true) { val h = rd.readLine() ?: break; if (h.isEmpty()) break; if (h.startsWith("Range:", true)) range = h.substringAfter(":").trim() }
        val out = c.getOutputStream()
        if (line.contains("/redir")) { out.write("HTTP/1.1 302 Found\r\nLocation: /f.bin\r\nContent-Length: 0\r\nConnection: close\r\n\r\n".toByteArray()); out.flush(); return }
        hits++; rangeSeen = range
        val body = if (corrupt) data.copyOf().also { it[10] = (it[10] + 1).toByte() } else data
        val from = range?.removePrefix("bytes=")?.removeSuffix("-")?.toInt() ?: 0
        val status = if (range != null) "206 Partial Content" else "200 OK"
        out.write("HTTP/1.1 $status\r\nContent-Length: ${body.size - from}\r\nConnection: close\r\n\r\n".toByteArray())
        out.write(body, from, body.size - from); out.flush()
    }

    @After fun down() { ss.close(); dir.deleteRecursively() }

    @Test fun downloadsVerifiesAndSkipsWhenPresent() {
        val d = KokoroDownloader(dir, pack())
        assertFalse(d.isReady())
        assertEquals(DownloadResult.Ready, d.download { _, _ -> })
        assertTrue(File(dir, "f.bin").isFile); assertFalse(File(dir, "f.bin.part").exists())
        assertTrue(d.isReady())
        val before = hits
        assertEquals(DownloadResult.Ready, KokoroDownloader(dir, pack()).download { _, _ -> })
        assertEquals("second run must not touch the network", before, hits)
    }

    @Test fun checksumMismatchDeletesAndReports() {
        corrupt = true
        val r = KokoroDownloader(dir, pack()).download { _, _ -> }
        assertTrue(r is DownloadResult.Failed && r.message.contains("Checksum mismatch"))
        assertFalse(File(dir, "f.bin").exists()); assertFalse(File(dir, "f.bin.part").exists())
    }

    @Test fun corruptedExistingFileIsReplaced() {
        File(dir, "f.bin").writeBytes(data.copyOf().also { it[5] = 0 })
        val d = KokoroDownloader(dir, pack())
        assertFalse(d.isReady())
        assertEquals(DownloadResult.Ready, d.download { _, _ -> })
        assertTrue(d.isReady())
    }

    @Test fun resumesAPartialDownload() {
        File(dir, "f.bin.part").writeBytes(data.copyOf(1_000_000))
        assertEquals(DownloadResult.Ready, KokoroDownloader(dir, pack()).download { _, _ -> })
        assertEquals("bytes=1000000-", rangeSeen)
        assertEquals(sha, KokoroDownloader.sha256(File(dir, "f.bin").inputStream()))
    }

    @Test fun followsRedirectsAndReportsProgress() {
        var last = 0L
        assertEquals(DownloadResult.Ready, KokoroDownloader(dir, pack(url("/redir"))).download { done, total -> last = done; assertEquals(data.size.toLong(), total) })
        assertEquals(data.size.toLong(), last)
    }

    @Test fun cancelKeepsPartialForResume() {
        val d = KokoroDownloader(dir, pack())
        val r = d.download { done, _ -> if (done > 200_000) d.cancel() }
        assertEquals(DownloadResult.Cancelled, r)
        assertFalse(File(dir, "f.bin").exists())
        assertEquals(DownloadResult.Ready, KokoroDownloader(dir, pack()).download { _, _ -> })
    }
}
