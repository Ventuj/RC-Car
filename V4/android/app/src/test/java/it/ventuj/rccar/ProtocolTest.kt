package it.ventuj.rccar

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ProtocolTest {
    @Test fun encodesFlags() = assertEquals(
        "C,50,-20,80,19\n",
        CarCommand(50, -20, 80, headlights = true, left = true).encode()
    )

    @Test fun clampsRange() = assertEquals("C,100,-100,100,16\n", CarCommand(150, -150, 120).encode())

    @Test fun parsesStatus() = assertEquals(CarStatus(12, 0, true), parseStatus("S,12,0,1"))

    @Test fun rejectsGarbage() {
        assertNull(parseStatus("S,12"))
        assertNull(parseStatus("x"))
    }
}
