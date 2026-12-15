package com.armorlab.licenselab.core

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Test

class LicenseProtocolTest {
    @Test
    fun proofMessageMatchesTheServerCanonicalFormat() {
        val message = LicenseProtocol.proofMessage(
            purpose = "enroll",
            challengeId = "challenge-123",
            nonceB64 = "nonce_value-123",
            devicePublicKeyHash = "a".repeat(64),
            deviceId = "dev_" + "a".repeat(32),
        )
        val expected = (
            "ARMORLAB-LICENSELAB-DEVICE-PROOF-V1\n" +
                "enroll\n" +
                "challenge-123\n" +
                "nonce_value-123\n" +
                "a".repeat(64) + "\n" +
                "dev_" + "a".repeat(32)
            ).toByteArray(Charsets.UTF_8)

        assertArrayEquals(expected, message)
    }

    @Test
    fun deviceIdUsesTheFirstThirtyTwoSha256HexCharacters() {
        val publicKey = ByteArray(32) { it.toByte() }
        val hash = LicenseProtocol.publicKeyHash(publicKey)

        assertEquals("dev_" + hash.take(32), LicenseProtocol.deviceIdForPublicKey(publicKey))
    }
}
