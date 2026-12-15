package com.armorlab.licenselab.data

import android.content.Context
import com.armorlab.licenselab.core.Base64Url
import java.net.URI

data class LabSettings(
    val baseUrl: String = "http://10.0.2.2:8765",
    val pinnedServerPublicKeyB64: String = "",
    val issuer: String = "https://armorlab.local/licenselab",
    val audience: String = "armorlab-licenselab-client",
    val maxLeaseSeconds: Long = 3600L,
) {
    fun validated(): LabSettings {
        val uri = URI(baseUrl.trim().trimEnd('/'))
        require(uri.scheme == "http") { "实验服务地址必须使用本地 HTTP" }
        require(uri.userInfo == null && uri.query == null && uri.fragment == null) {
            "服务地址不能包含账号、查询参数或片段"
        }
        require(uri.path.isNullOrEmpty() || uri.path == "/") {
            "服务地址只允许填写主机和端口"
        }
        val host = uri.host?.lowercase() ?: throw IllegalArgumentException("服务地址缺少有效主机名")
        require(host in ALLOWED_HOSTS) {
            "仅允许本机回环地址或 Android 模拟器宿主地址"
        }
        require(uri.port == -1 || uri.port in 1..65535) { "服务端口无效" }
        require(issuer.isNotBlank()) { "issuer 不能为空" }
        require(audience.isNotBlank()) { "audience 不能为空" }
        require(maxLeaseSeconds in 60L..259200L) {
            "最大租约时长必须在 60 秒至 72 小时之间"
        }
        val key = Base64Url.decode(pinnedServerPublicKeyB64.trim())
        require(key.size == 32) { "服务端 Ed25519 公钥必须是 32 字节 Base64URL" }
        return copy(
            baseUrl = uri.toString().trimEnd('/'),
            pinnedServerPublicKeyB64 = Base64Url.encode(key),
            issuer = issuer.trim(),
            audience = audience.trim(),
        )
    }

    companion object {
        private val ALLOWED_HOSTS = setOf(
            "127.0.0.1",
            "localhost",
            "::1",
            "10.0.2.2",
        )
    }
}

class LabSettingsStore(context: Context) {
    private val preferences = context.applicationContext.getSharedPreferences(
        "armorlab_lab_settings",
        Context.MODE_PRIVATE,
    )

    fun load(): LabSettings = LabSettings(
        baseUrl = preferences.getString("base_url", null) ?: LabSettings().baseUrl,
        pinnedServerPublicKeyB64 = preferences.getString("server_public_key", null) ?: "",
        issuer = preferences.getString("issuer", null) ?: LabSettings().issuer,
        audience = preferences.getString("audience", null) ?: LabSettings().audience,
        maxLeaseSeconds = preferences.getLong("max_lease_seconds", 3600L),
    )

    fun save(settings: LabSettings) {
        val valid = settings.validated()
        val saved = preferences.edit()
            .putString("base_url", valid.baseUrl)
            .putString("server_public_key", valid.pinnedServerPublicKeyB64)
            .putString("issuer", valid.issuer)
            .putString("audience", valid.audience)
            .putLong("max_lease_seconds", valid.maxLeaseSeconds)
            .commit()
        check(saved) { "无法保存 LicenseLab 设置" }
    }
}
