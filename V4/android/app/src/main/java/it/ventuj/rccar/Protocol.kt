package it.ventuj.rccar

/** Stato completo dei comandi, inviato ogni 100 ms. */
data class CarCommand(
    val gas: Int = 0,
    val steer: Int = 0,
    val limit: Int = 50,
    val headlights: Boolean = false,
    val left: Boolean = false,
    val right: Boolean = false,
    val horn: Boolean = false,
    val obstacleStop: Boolean = true,
) {
    fun encode(): String {
        val flags = (if (headlights) 1 else 0) or (if (left) 2 else 0) or (if (right) 4 else 0) or
            (if (horn) 8 else 0) or (if (obstacleStop) 16 else 0)
        return "C,${gas.coerceIn(-100, 100)},${steer.coerceIn(-100, 100)},${limit.coerceIn(0, 100)},$flags\n"
    }
}

data class CarStatus(val leftCm: Int, val rightCm: Int, val blocked: Boolean)

fun parseStatus(line: String): CarStatus? {
    val parts = line.trim().split(',')
    if (parts.size != 4 || parts[0] != "S") return null
    val left = parts[1].toIntOrNull() ?: return null
    val right = parts[2].toIntOrNull() ?: return null
    return CarStatus(left, right, parts[3] == "1")
}
