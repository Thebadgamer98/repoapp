package com.railhistory.app

import org.apache.commons.compress.archivers.tar.TarArchiveEntry
import org.apache.commons.compress.archivers.tar.TarArchiveOutputStream
import org.apache.commons.compress.compressors.bzip2.BZip2CompressorOutputStream
import org.junit.Assert.*
import org.junit.Test
import java.io.File
import java.nio.file.Files

class PiperStoreTest {
    private fun archive(f: File, names: List<String>) {
        TarArchiveOutputStream(BZip2CompressorOutputStream(f.outputStream())).use { t ->
            for (n in names) { val b = n.toByteArray(); t.putArchiveEntry(TarArchiveEntry(n).also { it.size = b.size.toLong() }); t.write(b); t.closeArchiveEntry() }
        }
    }

    private fun serve(f: File): Pair<java.net.ServerSocket, String> {
        val ss = java.net.ServerSocket(0, 5, java.net.InetAddress.getByName("127.0.0.1"))
        Thread {
            while (!ss.isClosed) {
                val c = try { ss.accept() } catch (e: Exception) { break }
                try { c.getInputStream().bufferedReader().readLine() } catch (_: Exception) {}
                val body = f.readBytes()
                c.getOutputStream().apply { write("HTTP/1.1 200 OK\r\nContent-Length: ${body.size}\r\nConnection: close\r\n\r\n".toByteArray()); write(body); flush() }
                c.close()
            }
        }.start()
        return ss to "http://127.0.0.1:${ss.localPort}/v.tar.bz2"
    }

    @Test fun unpacksModelTokensAndSharedEspeakData() {
        val root = Files.createTempDirectory("piper").toFile()
        val a = File(root, "src.tar.bz2")
        archive(a, listOf("vits-x/MODEL_CARD", "vits-x/x.onnx", "vits-x/tokens.txt", "vits-x/espeak-ng-data/phontab", "vits-x/espeak-ng-data/voices/en"))
        val (ss, url) = serve(a)
        try {
            val v = PiperVoice("x", "X", PackFile("v.tar.bz2", url, KokoroDownloader.sha256(a.inputStream()), a.length()), "test")
            val store = PiperStore(File(root, "piper"))
            assertFalse(store.isInstalled(v))
            assertEquals(DownloadResult.Ready, store.install(v, { d, f -> KokoroDownloader(d, listOf(f)) }) { _, _ -> })
            assertTrue(store.isInstalled(v))
            assertTrue(store.modelFile(v).isFile); assertTrue(store.tokensFile(v).isFile)
            assertTrue(File(store.espeakDir(), "voices/en").isFile)
            assertFalse("archive should be deleted", File(root, "piper/dl-x").exists())
            store.remove(v); assertFalse(store.isInstalled(v))
        } finally { ss.close() }
    }
}
