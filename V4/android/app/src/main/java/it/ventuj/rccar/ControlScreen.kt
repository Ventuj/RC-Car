package it.ventuj.rccar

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
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.unit.dp
import kotlin.math.abs
import kotlin.math.roundToInt

private const val DEAD_ZONE = 5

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
    Row(Modifier.fillMaxSize().padding(16.dp), horizontalArrangement = Arrangement.spacedBy(16.dp)) {
        Pad("GAS ${command.gas}", vertical = true, Modifier.weight(1f).fillMaxHeight()) { value ->
            onChange { it.copy(gas = value) }
        }

        Column(
            Modifier.weight(2f).fillMaxHeight(),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.SpaceBetween,
        ) {
            OutlinedButton(onClick = onPickDevice) { Text(message) }
            Text(
                status?.let {
                    "Sinistra ${cm(it.leftCm)}   Destra ${cm(it.rightCm)}" + if (it.blocked) "   OSTACOLO" else ""
                } ?: "Sensori: nessun dato"
            )
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Text("Velocità massima ${command.limit}%")
                Slider(
                    value = command.limit.toFloat(),
                    onValueChange = { v -> onChange { it.copy(limit = v.roundToInt()) } },
                    valueRange = 0f..100f,
                )
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Toggle("◀", command.left && !command.right) {
                    onChange { it.copy(left = !(it.left && !it.right), right = false) }
                }
                val hazard = command.left && command.right
                Toggle("▲", hazard) {
                    onChange {
                        val on = !(it.left && it.right)
                        it.copy(left = on, right = on)
                    }
                }
                Toggle("▶", command.right && !command.left) {
                    onChange { it.copy(right = !(it.right && !it.left), left = false) }
                }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Toggle("Fari", command.headlights) { onChange { it.copy(headlights = !it.headlights) } }
                Toggle("Stop ostacoli", command.obstacleStop) {
                    onChange { it.copy(obstacleStop = !it.obstacleStop) }
                }
            }
            Horn(command.horn) { on -> onChange { it.copy(horn = on) } }
        }

        Pad("STERZO ${command.steer}", vertical = false, Modifier.weight(1.5f).fillMaxHeight()) { value ->
            onChange { it.copy(steer = value) }
        }
    }
}

private fun cm(distance: Int) = if (distance == 0) "libero" else "$distance cm"

/** Area a molla: il valore segue il dito (-100..100) e torna a 0 al rilascio. */
@Composable
private fun Pad(label: String, vertical: Boolean, modifier: Modifier, onValue: (Int) -> Unit) {
    val currentOnValue by rememberUpdatedState(onValue)
    Box(
        modifier
            .background(MaterialTheme.colorScheme.surfaceVariant, RoundedCornerShape(24.dp))
            .pointerInput(vertical) {
                awaitEachGesture {
                    var finger = awaitFirstDown()
                    val id = finger.id
                    while (finger.pressed) {
                        val half = (if (vertical) size.height else size.width) / 2f
                        val offset = if (vertical) half - finger.position.y else finger.position.x - half
                        val value = (offset / half * 100).roundToInt().coerceIn(-100, 100)
                        currentOnValue(if (abs(value) < DEAD_ZONE) 0 else value)
                        finger.consume()
                        finger = awaitPointerEvent().changes.firstOrNull { it.id == id } ?: break
                    }
                    currentOnValue(0)
                }
            },
        contentAlignment = Alignment.Center,
    ) {
        Text(label)
    }
}

@Composable
private fun Toggle(label: String, on: Boolean, onClick: () -> Unit) {
    if (on) Button(onClick) { Text(label) } else OutlinedButton(onClick) { Text(label) }
}

/** Suona finché è premuto. */
@Composable
private fun Horn(on: Boolean, onPress: (Boolean) -> Unit) {
    val currentOnPress by rememberUpdatedState(onPress)
    Box(
        Modifier
            .fillMaxWidth()
            .height(48.dp)
            .background(
                if (on) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.secondaryContainer,
                RoundedCornerShape(24.dp),
            )
            .pointerInput(Unit) {
                detectTapGestures(onPress = {
                    currentOnPress(true)
                    tryAwaitRelease()
                    currentOnPress(false)
                })
            },
        contentAlignment = Alignment.Center,
    ) {
        Text("CLACSON")
    }
}
