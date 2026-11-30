package com.youssef.the_golden_beast

import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.Settings
import androidx.core.content.FileProvider
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

class MainActivity : FlutterActivity() {
    companion object {
        private const val CHANNEL = "com.youssef.the_golden_beast/install"
        private const val AUTHORITY = "com.youssef.the_golden_beast.fileprovider"
        private const val MAINTENANCE_FILE = "maintenance.json"
        private const val MAINTENANCE_MAX_BYTES = 65536L
        private val MAINTENANCE_KEYS = listOf(
            "maintenance", "full", "message", "started_at", "estimate_minutes",
            "tasks", "updated_at", "eta_seconds"
        )
    }

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, CHANNEL)
            .setMethodCallHandler { call, result ->
                when (call.method) {
                    "canInstallUnknownApps" -> result.success(canInstallUnknownApps())
                    "requestUnknownSources" -> result.success(requestUnknownSources())
                    "getDownloadPath" -> result.success(downloadDirectory().absolutePath)
                    "installApk" -> {
                        val path = call.argument<String>("path")
                        result.success(installApk(path))
                    }
                    "getMaintenanceState" -> result.success(maintenanceState())
                    else -> result.notImplemented()
                }
            }
    }

    private fun canInstallUnknownApps(): Boolean {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return true
        return try {
            packageManager.canRequestPackageInstalls()
        } catch (e: Exception) {
            false
        }
    }

    private fun requestUnknownSources(): Boolean {
        if (canInstallUnknownApps()) return true
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            return try {
                val intent = Intent(
                    Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                    Uri.parse("package:$packageName")
                )
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                startActivity(intent)
                false
            } catch (e: Exception) {
                false
            }
        }
        return true
    }

    private fun downloadDirectory(): File {
        return getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS)
            ?: File(cacheDir, "downloads").apply { mkdirs() }
    }

    /** Etat de maintenance local uniquement : ni reseau, ni URL, ni secret. Defaut : inactif. */
    private fun maintenanceState(): Map<String, Any?> {
        val file = File(filesDir, MAINTENANCE_FILE)
        val state = linkedMapOf<String, Any?>(
            "maintenance" to false, "full" to false, "message" to ""
        )
        var cached = false
        try {
            if (file.isFile && file.length() <= MAINTENANCE_MAX_BYTES) {
                val source = JSONObject(file.readText(Charsets.UTF_8))
                MAINTENANCE_KEYS.forEach { key ->
                    if (source.has(key)) state[key] = jsonValue(source.get(key))
                }
                cached = true
            }
        } catch (e: Exception) {
            cached = false
        }
        return mapOf(
            "ok" to true, "cached" to cached, "state" to state, "path" to file.absolutePath
        )
    }

    /** JSONObject/JSONArray -> types acceptes par StandardMessageCodec. */
    private fun jsonValue(value: Any?): Any? = when (value) {
        JSONObject.NULL -> null
        is JSONObject -> value.keys().asSequence().associate { it to jsonValue(value.opt(it)) }
        is JSONArray -> (0 until value.length()).map { jsonValue(value.opt(it)) }
        else -> value
    }

    private fun installApk(path: String?): Boolean {
        if (path.isNullOrBlank()) return false
        val file = File(path)
        if (!file.exists() || !file.isFile) return false
        return try {
            val uri = FileProvider.getUriForFile(this, AUTHORITY, file)
            val intent = Intent(Intent.ACTION_VIEW)
            intent.setDataAndType(uri, "application/vnd.android.package-archive")
            intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            if (intent.resolveActivity(packageManager) == null) return false
            startActivity(intent)
            true
        } catch (e: Exception) {
            false
        }
    }
}
