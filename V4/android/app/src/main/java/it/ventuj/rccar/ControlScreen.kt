package it.ventuj.rccar

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.hypot
import kotlin.math.roundToInt

private val Background = Color(0xFF0D1117)
private val Panel = Color(0xFF171E27)
private val Accent = Color(0xFF22D3EE)
private val Amber = Color(0xFFFFB020)
private val Danger = Color(0xFFFF4D4F)
private val Safe = Color(0xFF34D399)
private val Dim = Color(0xFF8B98A9)

private const val SENSOR_RANGE_CM = 100

/** onChange riceve una trasformazione: due dita insieme non si sovrascrivono. */
typealias Change = ((CarCommand) -> CarCommand) -> Unit

@Composable
fun ControlScreen(
    command: CarCommand,
    onChange: Change,
    status: CarStatus?,
    message: String,
    onPickDevice: () -> Unit,
) {
    Row(
        Modifier.fillMaxSize().background(Background).padding(16.dp),
        horizontalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        Joystick(command, Modifier.weight(1f).fillMaxHeight()) { gas, steer ->
            onChange { it.copy(gas = gas, steer = steer) }
        }

        Column(
            Modifier.weight(1.2f).fillMaxHeight(),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.SpaceBetween,
        ) {
            Chip(
                (if (status != null) "● " else "○ ") + message,
                on = status != null,
                color = Safe,
                onClick = onPickDevice,
            )

            Row(verticalAlignment = Alignment.CenterVertically) {
                Distance("SX", status?.leftCm)
                Text(
                    if (status?.blocked == true) "OSTACOLO" else "",
                    Modifier.width(110.dp).padding(horizontal = 12.dp),
                    color = Danger,
                    fontSize = 16.sp,
                )
                Distance("DX", status?.rightCm)
            }

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Chip("◀", command.left && !command.right, Amber) {
                    onChange { it.copy(left = !(it.left && !it.right), right = false) }
                }
                Chip("▲", command.left && command.right, Danger) {
                    onChange {
                        val on = !(it.left && it.right)
                        it.copy(left = on, right = on)
                    }
                }
                Chip("▶", command.right && !command.left, Amber) {
                    onChange { it.copy(right = !(it.right && !it.left), left = false) }
                }
                Chip("Fari", command.headlights, Accent) { onChange { it.copy(headlights = !it.headlights) } }
                Chip("Stop ostacoli", command.obstacleStop, Accent) {
                    onChange { it.copy(obstacleStop = !it.obstacleStop) }
                }
            }

            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("MAX ${command.limit}%", Modifier.width(90.dp), color = Dim)
                Slider(
                    value = command.limit.toFloat(),
                    onValueChange = { v -> onChange { it.copy(limit = v.roundToInt()) } },
                    valueRange = 0f..100f,
                )
            }

            Horn(command.horn) { on -> onChange { it.copy(horn = on) } }
        }
    }
}

/** Joystick a molla: il centro e' dove si appoggia il dito, al rilascio torna a zero. */
@Composable
private fun Joystick(command: CarCommand, modifier: Modifier, onDrive: (Int, Int) -> Unit) {
    val currentOnDrive by rememberUpdatedState(onDrive)
    var origin by remember { mutableStateOf<Offset?>(null) }
    var knob by remember { mutableStateOf(Offset.Zero) }

    Box(
        modifier
            .clip(RoundedCornerShape(24.dp))
            .background(Panel)
            .pointerInput(Unit) {
                awaitEachGesture {
                    var finger = awaitFirstDown()
                    val id = finger.id
                    val start = finger.position
                    val radius = size.height * 0.32f
                    origin = start
                    try {
                        while (finger.pressed) {
                            val delta = finger.position - start
                            val length = hypot(delta.x, delta.y)
                            knob = if (length > radius) delta * (radius / length) else delta
                            val (gas, steer) = joystick(delta.x, delta.y, radius)
                            currentOnDrive(gas, steer)
                            finger.consume()
                            finger = awaitPointerEvent().changes.firstOrNull { it.id == id } ?: break
                        }
                    } finally {
                        origin = null
                        knob = Offset.Zero
                        currentOnDrive(0, 0)
                    }
                }
            },
    ) {
        Canvas(Modifier.fillMaxSize()) {
            val radius = size.height * 0.32f
            val centre = origin ?: center
            drawCircle(Dim.copy(alpha = 0.35f), radius, centre, style = Stroke(3.dp.toPx()))
            drawCircle(if (origin == null) Dim else Accent, radius * 0.38f, centre + knob)
        }
        Text(
            "GAS ${command.gas}   STERZO ${command.steer}",
            Modifier.align(Alignment.BottomCenter).padding(12.dp),
            color = Dim,
        )
    }
}

/** Barra che si riempie avvicinandosi all'ostacolo. 0 cm = nessun eco. */
@Composable
private fun Distance(label: String, cm: Int?) {
    val near = if (cm == null || cm == 0) 0f else (1f - cm.toFloat() / SENSOR_RANGE_CM).coerceIn(0.05f, 1f)
    val color = when {
        cm == null || cm == 0 -> Safe
        cm < 20 -> Danger
        cm < 50 -> Amber
        else -> Safe
    }
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Canvas(Modifier.width(36.dp).height(70.dp)) {
            val corner = CornerRadius(8.dp.toPx())
            drawRoundRect(Panel, cornerRadius = corner)
            val height = size.height * near
            drawRoundRect(color, Offset(0f, size.height - height), Size(size.width, height), corner)
        }
        Text(
            "$label " + when (cm) {
                null -> "--"
                0 -> "libero"
                else -> "$cm cm"
            },
            color = Dim,
        )
    }
}

@Composable
private fun Chip(label: String, on: Boolean, color: Color, onClick: () -> Unit) {
    val currentOnClick by rememberUpdatedState(onClick)
    Box(
        Modifier
            .height(48.dp)
            .clip(CircleShape)
            .background(if (on) color else Panel)
            .pointerInput(Unit) { detectTapGestures(onTap = { currentOnClick() }) }
            .padding(horizontal = 18.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(label, color = if (on) Background else Color.White)
    }
}

/** Suona finché è premuto. */
@Composable
private fun Horn(on: Boolean, onPress: (Boolean) -> Unit) {
    val currentOnPress by rememberUpdatedState(onPress)
    Box(
        Modifier
            .fillMaxWidth()
            .height(72.dp)
            .clip(RoundedCornerShape(36.dp))
            .background(if (on) Amber else Panel)
            .pointerInput(Unit) {
                detectTapGestures(onPress = {
                    currentOnPress(true)
                    tryAwaitRelease()
                    currentOnPress(false)
                })
            },
        contentAlignment = Alignment.Center,
    ) {
        Text("CLACSON", color = if (on) Background else Color.White, fontSize = 18.sp)
    }
}
