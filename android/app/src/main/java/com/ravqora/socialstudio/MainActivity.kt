package com.ravqora.socialstudio

import android.content.Context
import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.ravqora.socialstudio.databinding.ActivityMainBinding
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.util.concurrent.TimeUnit

class MainActivity : AppCompatActivity() {
    private lateinit var b: ActivityMainBinding
    private val client = OkHttpClient.Builder().connectTimeout(3, TimeUnit.SECONDS).readTimeout(5, TimeUnit.SECONDS).build()
    private val prefs by lazy { getSharedPreferences("ss", Context.MODE_PRIVATE) }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        b = ActivityMainBinding.inflate(layoutInflater)
        setContentView(b.root)
        b.serverUrl.setText(prefs.getString("url", "http://192.168.1.10:8189"))
        b.checkBtn.setOnClickListener { check() }
        b.refreshBtn.setOnClickListener { check() }
    }

    private fun baseUrl(): String = b.serverUrl.text.toString().trim().removeSuffix("/")

    private fun check() {
        val url = baseUrl()
        prefs.edit().putString("url", url).apply()
        b.statusText.text = "Connecting to $url ..."
        lifecycleScope.launch {
            val status = withContext(Dispatchers.IO) { getJson("$url/api/status") }
            val videos = withContext(Dispatchers.IO) { getJson("$url/api/videos") }
            b.statusText.text = status.fold(
                onSuccess = { "Connected\n$it" },
                onFailure = { "Connection failed: ${it.message}\nCheck server URL, Wi-Fi, and that Social Studio is running." }
            )
            b.videosText.text = videos.fold(
                onSuccess = { formatVideos(it) },
                onFailure = { "Could not load videos: ${it.message}" }
            )
        }
    }

    private fun getJson(url: String): Result<JSONObject> = runCatching {
        val req = Request.Builder().url(url).get().build()
        client.newCall(req).execute().use { resp ->
            val body = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) error("HTTP ${resp.code}: $body")
            JSONObject(body)
        }
    }

    private fun formatVideos(o: JSONObject): String = buildString {
        appendLine("Videos / Jobs")
        for (key in listOf("Drafts", "Final", "Failed")) {
            val arr = o.optJSONArray(key) ?: continue
            appendLine("$key: ${arr.length()}")
            for (i in 0 until minOf(arr.length(), 5)) {
                val item = arr.optJSONObject(i) ?: continue
                appendLine(" - ${item.optString("name")} (${item.optLong("size_bytes")} bytes)")
            }
        }
    }
}
