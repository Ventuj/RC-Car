package it.ventuj.rccar

import android.Manifest
import android.annotation.SuppressLint
import android.app.AlertDialog
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothManager
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.lifecycleScope
import java.io.IOException
import kotlinx.coroutines.launch

private const val CONNECT = "Collega l'auto"

class MainActivity : ComponentActivity() {
    private var command by mutableStateOf(CarCommand())
    private var status by mutableStateOf<CarStatus?>(null)
    private var message by mutableStateOf(CONNECT)
    private var link: BtLink? = null

    private val askPermission = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) pickDevice() else message = "Permesso Bluetooth negato"
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        setContent {
            MaterialTheme(colorScheme = darkColorScheme()) {
                Surface {
                    ControlScreen(command, { change -> command = change(command) }, status, message, ::pickDevice)
                }
            }
        }
    }

    // In secondo piano si smette di trasmettere: il firmware ferma l'auto.
    override fun onStop() {
        disconnect()
        super.onStop()
    }

    @SuppressLint("MissingPermission")
    private fun pickDevice() {
        if (Build.VERSION.SDK_INT >= 31 &&
            checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED
        ) {
            askPermission.launch(Manifest.permission.BLUETOOTH_CONNECT)
            return
        }
        val devices = getSystemService(BluetoothManager::class.java).adapter?.bondedDevices.orEmpty().toList()
        if (devices.isEmpty()) {
            message = "Accendi il Bluetooth e accoppia l'HC-05"
            return
        }
        AlertDialog.Builder(this)
            .setTitle("Dispositivi accoppiati")
            .setItems(devices.map { it.name ?: it.address }.toTypedArray()) { _, i -> connect(devices[i]) }
            .show()
    }

    private fun connect(device: BluetoothDevice) {
        disconnect()
        message = "Collegamento..."
        lifecycleScope.launch {
            var current: BtLink? = null
            try {
                val created = BtLink(device)
                current = created
                link = created
                created.run({ command }) {
                    if (link === created) {
                        status = it
                        message = "Collegata"
                    }
                }
            } catch (e: IOException) {
                // gestito sotto
            } finally {
                if (link === current) {
                    disconnect()
                    message = "Disconnessa - tocca per ricollegare"
                }
            }
        }
    }

    private fun disconnect() {
        link?.close()
        link = null
        status = null
        message = CONNECT
        command = command.copy(gas = 0, steer = 0, horn = false)
    }
}
