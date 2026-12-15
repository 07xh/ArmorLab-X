package com.armorlab.licenselab.data

import android.content.Context
import com.armorlab.licenselab.core.DeviceIdentityStore
import com.armorlab.licenselab.core.LicenseProtocol
import com.armorlab.licenselab.core.LicenseVerifier
import com.armorlab.licenselab.core.VerifiedLease
import org.json.JSONObject
import java.security.MessageDigest
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter

class LicenseLabRepository(context: Context) {
    private val settingsStore = LabSettingsStore(context)
    private val identityStore = DeviceIdentityStore(context)

    fun loadSettings(): LabSettings = settingsStore.load()

    fun saveSettings(settings: LabSettings) = settingsStore.save(settings)

    fun identitySummary() = identityStore.summaryOrNull()

    fun enroll(activationCode: String): String {
        require(activationCode.length in 16..256) {
            "实验激活码长度必须在 16 至 256 个字符之间"
        }
        val settings = trustedSettings()
        val identity = identityStore.getOrCreate()
        val api = LicenseLabApi(settings.baseUrl)
        val challenge = api.post(
            "/v1/challenges",
            JSONObject().put("purpose", "enroll"),
        )
        val proof = signChallenge(
            purpose = "enroll",
            challenge = challenge,
            identity = identity,
        )
        val result = api.post(
            "/v1/devices/enroll",
            JSONObject()
                .put("activation_code", activationCode)
                .put("public_key_b64", identity.publicKeyB64)
                .put("challenge_id", challenge.getString("challenge_id"))
                .put("proof_b64", proof)
                .put("label", "ArmorLab Android lab device"),
        )
        verifyServerKeyEcho(result, settings)
        check(result.getString("device_id") == identity.deviceId) {
            "服务端返回的设备 ID 与本机公钥不匹配"
        }
        val token = result.getString("token")
        val lease = verifyLease(token, settings, identity.publicKeyHash)
        identityStore.saveLeaseToken(token)
        return "设备激活成功\n" + renderLease(identity.deviceId, lease)
    }

    fun renew(): String {
        val settings = trustedSettings()
        val identity = identityStore.summaryOrNull()
            ?: error("尚未生成设备身份，请先执行设备激活")
        val api = LicenseLabApi(settings.baseUrl)
        val challenge = api.post(
            "/v1/challenges",
            JSONObject()
                .put("purpose", "renew")
                .put("device_id", identity.deviceId),
        )
        val proof = signChallenge("renew", challenge, identity)
        val result = api.post(
            "/v1/licenses/renew",
            JSONObject()
                .put("device_id", identity.deviceId)
                .put("challenge_id", challenge.getString("challenge_id"))
                .put("proof_b64", proof),
        )
        verifyServerKeyEcho(result, settings)
        val token = result.getString("token")
        val lease = verifyLease(token, settings, identity.publicKeyHash)
        identityStore.saveLeaseToken(token)
        return "许可证续期成功\n" + renderLease(identity.deviceId, lease)
    }

    fun deactivate(): String {
        val settings = trustedSettings()
        val identity = identityStore.summaryOrNull()
            ?: error("本机没有已登记的设备身份")
        val api = LicenseLabApi(settings.baseUrl)
        val challenge = api.post(
            "/v1/challenges",
            JSONObject()
                .put("purpose", "deactivate")
                .put("device_id", identity.deviceId),
        )
        val proof = signChallenge("deactivate", challenge, identity)
        val result = api.post(
            "/v1/devices/deactivate",
            JSONObject()
                .put("device_id", identity.deviceId)
                .put("challenge_id", challenge.getString("challenge_id"))
                .put("proof_b64", proof),
        )
        check(result.getString("status") == "deactivated") {
            "服务端没有确认设备停用"
        }
        identityStore.clearLeaseToken()
        return "设备已由服务端停用；本地离线许可证已清除。\n设备 ID：" + identity.deviceId
    }

    fun verifyOffline(): String {
        val settings = trustedSettings()
        val identity = identityStore.summaryOrNull()
            ?: error("本机没有设备身份")
        val token = identityStore.loadLeaseToken()
            ?: error("本机没有保存离线许可证")
        val lease = verifyLease(token, settings, identity.publicKeyHash)
        return "离线许可证验签通过（未访问网络）\n" +
            renderLease(identity.deviceId, lease)
    }

    private fun trustedSettings(): LabSettings =
        settingsStore.load().validated()

    private fun signChallenge(
        purpose: String,
        challenge: JSONObject,
        identity: com.armorlab.licenselab.core.DeviceIdentitySummary,
    ): String {
        val message = LicenseProtocol.proofMessage(
            purpose = purpose,
            challengeId = challenge.getString("challenge_id"),
            nonceB64 = challenge.getString("nonce_b64"),
            devicePublicKeyHash = identity.publicKeyHash,
            deviceId = identity.deviceId,
        )
        return com.armorlab.licenselab.core.Base64Url.encode(identityStore.sign(message))
    }

    private fun verifyServerKeyEcho(result: JSONObject, settings: LabSettings) {
        val serverKey = result.optJSONObject("server_key")
            ?: error("服务端响应缺少 server_key")
        check(serverKey.optString("algorithm") == "Ed25519") {
            "服务端许可证签名算法不匹配"
        }
        val echoed = com.armorlab.licenselab.core.Base64Url.decode(
            serverKey.getString("public_key_b64"),
        )
        val pinned = com.armorlab.licenselab.core.Base64Url.decode(
            settings.pinnedServerPublicKeyB64,
        )
        check(MessageDigest.isEqual(echoed, pinned)) {
            "服务端返回公钥与本地固定公钥不同，拒绝信任本次许可证"
        }
        val expectedKeyId = LicenseProtocol.sha256Hex(pinned).take(16)
        check(serverKey.optString("key_id") == expectedKeyId) {
            "服务端 key_id 与固定公钥不匹配"
        }
    }

    private fun verifyLease(
        token: String,
        settings: LabSettings,
        deviceKeyHash: String,
    ): VerifiedLease = LicenseVerifier.verify(
        token = token,
        pinnedServerPublicKeyB64 = settings.pinnedServerPublicKeyB64,
        expectedIssuer = settings.issuer,
        expectedAudience = settings.audience,
        expectedDeviceKeyHash = deviceKeyHash,
        maxLeaseSeconds = settings.maxLeaseSeconds,
    )

    private fun renderLease(deviceId: String, lease: VerifiedLease): String {
        val formatter = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")
            .withZone(ZoneId.systemDefault())
        return listOf(
            "设备 ID：" + deviceId,
            "许可证 ID：" + lease.licenseId,
            "租约版本：" + lease.leaseVersion,
            "签发时间：" + formatter.format(Instant.ofEpochSecond(lease.issuedAt)),
            "到期时间：" + formatter.format(Instant.ofEpochSecond(lease.expiresAt)),
            "设备绑定：" + lease.deviceKeyHash.take(32),
            "签名验证：Ed25519 / EdDSA 通过",
        ).joinToString("\n")
    }
}
