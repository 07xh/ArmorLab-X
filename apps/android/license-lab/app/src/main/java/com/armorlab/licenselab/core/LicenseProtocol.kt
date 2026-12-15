package com.armorlab.licenselab.core

import java.nio.charset.StandardCharsets
import java.security.MessageDigest

object LicenseProtocol {
    fun publicKeyHash(publicKey: ByteArray): String =
        sha256Hex(publicKey)

    fun deviceIdForPublicKey(publicKey: ByteArray): String =
        "dev_" + publicKeyHash(publicKey).take(32)

    fun proofMessage(
        purpose: String,
        challengeId: String,
        nonceB64: String,
        devicePublicKeyHash: String,
        deviceId: String,
    ): ByteArray {
        require(purpose in setOf("enroll", "renew", "deactivate")) {
            "不支持的挑战用途"
        }
        val fields = listOf(
            "ARMORLAB-LICENSELAB-DEVICE-PROOF-V1",
            purpose,
            challengeId,
            nonceB64,
            devicePublicKeyHash,
            deviceId,
        )
        return fields.joinToString("\n").toByteArray(StandardCharsets.UTF_8)
    }

    fun sha256Hex(value: ByteArray): String =
        MessageDigest.getInstance("SHA-256")
            .digest(value)
            .joinToString("") { byte -> "%02x".format(byte) }
}
