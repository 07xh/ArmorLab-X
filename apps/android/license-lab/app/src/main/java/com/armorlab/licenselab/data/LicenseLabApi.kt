package com.armorlab.licenselab.data

import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

class LicenseLabApi(baseUrl: String) {
    private val root = baseUrl.trimEnd('/')

    fun post(path: String, payload: JSONObject): JSONObject {
        val connection = URL(root + path).openConnection() as HttpURLConnection
        try {
            connection.requestMethod = "POST"
            connection.connectTimeout = 5000
            connection.readTimeout = 10000
            connection.instanceFollowRedirects = false
            connection.doOutput = true
            connection.setRequestProperty("Accept", "application/json")
            connection.setRequestProperty("Content-Type", "application/json; charset=utf-8")

            connection.outputStream.use { output ->
                output.write(payload.toString().toByteArray(Charsets.UTF_8))
            }

            val status = connection.responseCode
            val stream = if (status in 200..299) {
                connection.inputStream
            } else {
                connection.errorStream
            }
            val body = stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() }.orEmpty()
            if (status !in 200..299) {
                val detail = try {
                    val error = JSONObject(body)
                    error.optString("detail").ifBlank {
                        error.optString("error").ifBlank { body.take(400) }
                    }
                } catch (_: Exception) {
                    body.take(400).ifBlank { "服务端未返回错误详情" }
                }
                throw LicenseLabApiException("HTTP " + status + "：" + detail)
            }
            return JSONObject(body)
        } finally {
            connection.disconnect()
        }
    }
}

class LicenseLabApiException(message: String) : IllegalStateException(message)
