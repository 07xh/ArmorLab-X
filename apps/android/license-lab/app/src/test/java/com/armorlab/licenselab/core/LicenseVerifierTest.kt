package com.armorlab.licenselab.core

import org.bouncycastle.crypto.params.Ed25519PrivateKeyParameters
import org.bouncycastle.crypto.signers.Ed25519Signer
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test
import java.security.SecureRandom

class LicenseVerifierTest {
    private val now = 1_700_000_100L
    private val privateKey = Ed25519PrivateKeyParameters(SecureRandom())
    private val publicKeyBytes = privateKey.generatePublicKey().encoded
    private val publicKeyB64 = Base64Url.encode(publicKeyBytes)
    private val deviceHash = "d".repeat(64)

    @Test
    fun verifiesAValidPinnedEdDsaLease() {
        val verified = LicenseVerifier.verify(
            token = makeToken(),
            pinnedServerPublicKeyB64 = publicKeyB64,
            expectedIssuer = ISSUER,
            expectedAudience = AUDIENCE,
            expectedDeviceKeyHash = deviceHash,
            maxLeaseSeconds = 3600,
            nowSeconds = now,
        )

        assertEquals("license-123", verified.licenseId)
        assertEquals(2L, verified.leaseVersion)
        assertEquals(now + 2600L, verified.expiresAt)
    }

    @Test
    fun rejectsAnAlteredSignature() {
        val token = makeToken()
        val parts = token.split('.').toMutableList()
        val first = parts[2].first()
        parts[2] = (if (first == 'A') "B" else "A") + parts[2].drop(1)

        assertThrows(SecurityException::class.java) {
            verify(parts.joinToString("."))
        }
    }

    @Test
    fun rejectsDifferentDeviceBinding() {
        assertThrows(SecurityException::class.java) {
            verify(makeToken(deviceHash = "e".repeat(64)))
        }
    }

    @Test
    fun rejectsWrongAudience() {
        assertThrows(SecurityException::class.java) {
            verify(makeToken(audience = "another-app"))
        }
    }

    @Test
    fun rejectsExpiredLease() {
        assertThrows(SecurityException::class.java) {
            verify(makeToken(expiresAt = now - 1))
        }
    }

    @Test
    fun rejectsLeaseLongerThanConfiguredMaximum() {
        assertThrows(SecurityException::class.java) {
            verify(makeToken(expiresAt = now + 7200))
        }
    }

    @Test
    fun rejectsOverflowingLeaseLifetime() {
        assertThrows(SecurityException::class.java) {
            verify(makeToken(issuedAt = Long.MIN_VALUE + 100, notBefore = Long.MIN_VALUE + 100))
        }
    }

    @Test
    fun rejectsAnUnpinnedKey() {
        val other = Ed25519PrivateKeyParameters(SecureRandom())
        assertThrows(SecurityException::class.java) {
            LicenseVerifier.verify(
                token = makeToken(),
                pinnedServerPublicKeyB64 = Base64Url.encode(other.generatePublicKey().encoded),
                expectedIssuer = ISSUER,
                expectedAudience = AUDIENCE,
                expectedDeviceKeyHash = deviceHash,
                maxLeaseSeconds = 3600,
                nowSeconds = now,
            )
        }
    }

    private fun verify(token: String) {
        LicenseVerifier.verify(
            token = token,
            pinnedServerPublicKeyB64 = publicKeyB64,
            expectedIssuer = ISSUER,
            expectedAudience = AUDIENCE,
            expectedDeviceKeyHash = deviceHash,
            maxLeaseSeconds = 3600,
            nowSeconds = now,
        )
    }

    private fun makeToken(
        deviceHash: String = "d".repeat(64),
        audience: String = AUDIENCE,
        expiresAt: Long = now + 2600,
        issuedAt: Long = now - 100,
        notBefore: Long = issuedAt,
    ): String {
        val header = JSONObject()
            .put("alg", "EdDSA")
            .put("kid", LicenseProtocol.sha256Hex(publicKeyBytes).take(16))
            .put("typ", "JWT")
        val payload = JSONObject()
            .put("iss", ISSUER)
            .put("aud", audience)
            .put("sub", "demo-account")
            .put("iat", issuedAt)
            .put("nbf", notBefore)
            .put("exp", expiresAt)
            .put("jti", "lease-jti-123")
            .put("license_id", "license-123")
            .put("device_key_sha256", deviceHash)
            .put("lease_version", 2)
            .put("license_type", "offline_lease")
        val signingInput = Base64Url.encode(header.toString().toByteArray(Charsets.UTF_8)) +
            "." +
            Base64Url.encode(payload.toString().toByteArray(Charsets.UTF_8))
        val signer = Ed25519Signer()
        signer.init(true, privateKey)
        val bytes = signingInput.toByteArray(Charsets.US_ASCII)
        signer.update(bytes, 0, bytes.size)
        return signingInput + "." + Base64Url.encode(signer.generateSignature())
    }

    private companion object {
        const val ISSUER = "https://armorlab.local/licenselab"
        const val AUDIENCE = "armorlab-licenselab-client"
    }
}
