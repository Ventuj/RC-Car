package it.ventuj.rccar

import kotlin.math.abs
import kotlin.math.hypot
import kotlin.math.roundToInt
import kotlin.math.sign

private const val DEAD_ZONE = 0.08f

/** Spostamento del dito dal centro (y verso il basso) -> (gas, sterzo), -100..100. */
fun joystick(dx: Float, dy: Float, radius: Float): Pair<Int, Int> {
    if (radius <= 0f) return 0 to 0
    val scale = 1f / maxOf(radius, hypot(dx, dy))
    val gas = deadZone(-dy * scale)
    val steer = deadZone(dx * scale)
    // Sterzo morbido al centro, pieno agli estremi.
    val soft = 0.5f * steer + 0.5f * steer * steer * steer
    return (gas * 100).roundToInt() to (soft * 100).roundToInt()
}

private fun deadZone(v: Float) =
    if (abs(v) < DEAD_ZONE) 0f else sign(v) * (abs(v) - DEAD_ZONE) / (1f - DEAD_ZONE)
