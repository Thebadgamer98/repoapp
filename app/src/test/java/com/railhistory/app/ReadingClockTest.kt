package com.railhistory.app

import org.junit.Assert.assertEquals
import org.junit.Test

class ReadingClockTest {
    private var t = 0L
    private val clock = ReadingClock { t }

    @Test fun countsForegroundTime() {
        clock.resume(); t += 90_000; clock.touch(); t += 30_000; clock.pause()
        assertEquals(120_000L, clock.totalMs)
    }

    @Test fun stopsCountingWhenIdle() {
        clock.resume(); t += 60_000; clock.touch()
        t += 30 * 60_000L  // phone left open for half an hour
        clock.pause()
        assertEquals(60_000L + ReadingClock.IDLE_MS, clock.totalMs)
    }

    @Test fun resumesAfterIdleGap() {
        clock.resume(); t += 10 * 60_000L; clock.touch()  // idle gap: only IDLE_MS counted
        t += 60_000; clock.pause()
        assertEquals(ReadingClock.IDLE_MS + 60_000L, clock.totalMs)
    }

    @Test fun ignoresTimeWhilePaused() {
        clock.resume(); t += 5_000; clock.pause()
        t += 600_000; clock.touch()
        clock.resume(); t += 5_000; clock.pause()
        assertEquals(10_000L, clock.totalMs)
    }
}
