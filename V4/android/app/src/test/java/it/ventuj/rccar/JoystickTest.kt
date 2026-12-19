package it.ventuj.rccar

import org.junit.Assert.assertEquals
import org.junit.Test

class JoystickTest {
    @Test fun centre() = assertEquals(0 to 0, joystick(0f, 0f, 100f))

    @Test fun extremes() {
        assertEquals(100 to 0, joystick(0f, -100f, 100f))
        assertEquals(-100 to 0, joystick(0f, 100f, 100f))
        assertEquals(0 to 100, joystick(100f, 0f, 100f))
        assertEquals(0 to -100, joystick(-100f, 0f, 100f))
    }

    @Test fun beyondTheEdgeIsClamped() = assertEquals(100 to 0, joystick(0f, -300f, 100f))

    @Test fun smallSidewaysDriftKeepsStraight() = assertEquals(100 to 0, joystick(5f, -100f, 100f))

    @Test fun steeringIsSofterThanGas() {
        assertEquals(-46 to 0, joystick(0f, 50f, 100f))
        assertEquals(0 to 28, joystick(50f, 0f, 100f))
    }

    @Test fun zeroRadiusIsSafe() = assertEquals(0 to 0, joystick(10f, 10f, 0f))
}
