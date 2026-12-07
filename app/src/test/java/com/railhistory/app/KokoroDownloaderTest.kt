package com.railhistory.app

import com.sun.net.httpserver.HttpServer
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import java.io.File
import java.net.InetSocketAddress
import java.nio.file.Files
import java.util.Random

class KokoroDownloaderTest {
    private lateinit var server: HttpServer
    private lateinit var dir: File
    private val data = ByteArray(3_000_000).also { Random(7).nextBytes(it) }
    private val sha = KokoroDownloader.sha256(data.inputStream())
    private var hits = 0
    private var rangeSeen: String? = null
    private var corrupt = false

    private fun url(path: String) = "http://127.0.0.1:${server.address.port}$path"
    private fun pack(url: String = url("/f.bin")) = listOf(PackFile("f.bin", url, sha, data.size.toLong()))

    @Before fun up() {
        dir = Files.createTempDirectory("kokoro").toFile()
        server = HttpServer.create(InetSocketAddress("127.0.0.1", 0), 0)
        server.createContext("/f.bin") { ex ->
            hits++
            val range = ex.requestHeaders.getFirst("Range"); rangeSeen = range
            val body = if (corrupt) data.copyOf().also { it[10] = (it[10] + 1).toByte() } else data
            if (range != null) {
                val from = range.removePrefix("bytes=").removeSuffix("-").toInt()
                ex.sendResponseHeaders(206, (body.size - from).toLong())
                ex.responseBody.use { it.write(body, from, body.size - from) }
            } else {
                ex.sendResponseHeaders(200, body.size.toLong())
                ex.responseBody.use { it.write(body) }
            }
        }
        server.createContext("/redir") { ex -> ex.responseHeaders.add("Location", "/f.bin"); ex.sendResponseHeaders(302, -1); ex.close() }
        server.start()
    }

    @After fun down() { server.stop(0); dir.deleteRecursively() }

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
