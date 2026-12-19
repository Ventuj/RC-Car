package it.ventuj.rccar

import android.annotation.SuppressLint
import android.bluetooth.BluetoothDevice
import android.os.SystemClock
import java.util.UUID
import java.util.concurrent.atomic.AtomicLong
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private val SPP: UUID = UUID.fromString("00001101-0000-1000-8000-00805F9B34FB")
private const val SEND_EVERY_MS = 100L
private const val SILENCE_TIMEOUT_MS = 2000L  // l'auto trasmette ogni 200 ms

@SuppressLint("MissingPermission")  // il permesso si chiede in MainActivity prima di creare BtLink
class BtLink(device: BluetoothDevice) {
    private val socket = device.createRfcommSocketToServiceRecord(SPP)

    /** Ritorna o lancia IOException quando il collegamento si perde. */
    suspend fun run(command: () -> CarCommand, onStatus: (CarStatus) -> Unit) = withContext(Dispatchers.IO) {
        try {
            socket.connect()
            val lastReceived = AtomicLong(SystemClock.elapsedRealtime())
            val sender = launch {
                try {
                    while (isActive && SystemClock.elapsedRealtime() - lastReceived.get() < SILENCE_TIMEOUT_MS) {
                        socket.outputStream.write(command().encode().toByteArray())
                        delay(SEND_EVERY_MS)
                    }
                } finally {
                    close()  // sblocca la lettura
                }
            }
            try {
                socket.inputStream.bufferedReader().forEachLine { line ->
                    parseStatus(line)?.let {
                        lastReceived.set(SystemClock.elapsedRealtime())
                        onStatus(it)
                    }
                }
            } finally {
                sender.cancel()
            }
        } finally {
            close()
        }
    }

    fun close() = socket.close()
}
