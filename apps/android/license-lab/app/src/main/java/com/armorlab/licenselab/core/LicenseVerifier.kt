package com.armorlab.licenselab.core

import org.bouncycastle.crypto.params.Ed25519PublicKeyParameters
import org.bouncycastle.crypto.signers.Ed25519Signer
import org.json.JSONArray
import org.json.JSONObject
import java.nio.charset.StandardCharsets
import java.security.MessageDigest

data class VerifiedLease(
    val issuer: String,
    val subject: String,
    val licenseId: String,
    val deviceKeyHash: String,
    val leaseVersion: Long,
    val issuedAt: Long,
    val notBefore: Long,
    val expiresAt: Long,
    val tokenId: String,
)

object LicenseVerifier {
    fun verify(
        token: String,
        pinnedServerPublicKeyB64: String,
        expectedIssuer: String,
        expectedAudience: String,
        expectedDeviceKeyHash: String,
        maxLeaseSeconds: Long,
        nowSeconds: Long = System.currentTimeMillis() / 1000L,
    ): VerifiedLease {
        require(maxLeaseSeconds in 60L..259200L) { "最大租约时长配置无效" }
        val parts = token.split('.')
        if (parts.size != 3) throw SecurityException("JWT 必须包含三个部分")

        val publicKeyBytes = Base64Url.decode(pinnedServerPublicKeyB64)
        if (publicKeyBytes.size != 32) throw SecurityException("固定服务端公钥长度无效")
        val header = JSONObject(
            Base64Url.decode(parts[0]).toString(StandardCharsets.UTF_8),
        )
        if (header.optString("alg") != "EdDSA") {
            throw SecurityException("许可证签名算法不是 EdDSA")
        }
        if (header.optString("typ") != "JWT") {
            throw SecurityException("许可证 Token 类型无效")
        }

        val expectedKeyId = LicenseProtocol.sha256Hex(publicKeyBytes).take(16)
        if (header.optString("kid") != expectedKeyId) {
            throw SecurityException("许可证签名密钥 ID 与固定公钥不匹配")
        }

        val signature = Base64Url.decode(parts[2])
        val signingInput = (parts[0] + "." + parts[1])
            .toByteArray(StandardCharsets.US_ASCII)
        val verifier = Ed25519Signer()
        verifier.init(false, Ed25519PublicKeyParameters(publicKeyBytes, 0))
        verifier.update(signingInput, 0, signingInput.size)
        if (!verifier.verifySignature(signature)) {
            throw SecurityException("许可证 Ed25519 签名无效")
        }

        val claims = JSONObject(
            Base64Url.decode(parts[1]).toString(StandardCharsets.UTF_8),
        )
        val required = listOf(
            "iss", "aud", "sub", "iat", "nbf", "exp", "jti",
            "license_id", "device_key_sha256", "lease_version", "license_type",
        )
        required.forEach { name ->
            if (!claims.has(name) || claims.isNull(name)) {
                throw SecurityException("许可证缺少必要字段：" + name)
            }
        }

        val issuer = claims.getString("iss")
        if (issuer != expectedIssuer) throw SecurityException("许可证签发者不匹配")
        if (!audienceMatches(claims.opt("aud"), expectedAudience)) {
            throw SecurityException("许可证 audience 不匹配")
        }
        if (claims.getString("license_type") != "offline_lease") {
            throw SecurityException("许可证类型不匹配")
        }

        val deviceKeyHash = claims.getString("device_key_sha256")
        if (!MessageDigest.isEqual(
                deviceKeyHash.toByteArray(StandardCharsets.US_ASCII),
                expectedDeviceKeyHash.toByteArray(StandardCharsets.US_ASCII),
            )
        ) {
            throw SecurityException("许可证绑定了其他设备公钥")
        }

        val issuedAt = requiredLong(claims, "iat")
        val notBefore = requiredLong(claims, "nbf")
        val expiresAt = requiredLong(claims, "exp")
        val leaseVersion = requiredLong(claims, "lease_version")
        if (issuedAt > nowSeconds) throw SecurityException("许可证签发时间位于未来")
        if (notBefore > nowSeconds) throw SecurityException("许可证尚未生效")
        if (expiresAt <= nowSeconds) throw SecurityException("离线许可证已过期")
        val leaseLifetime = try {
            Math.subtractExact(expiresAt, issuedAt)
        } catch (_: ArithmeticException) {
            throw SecurityException("许可证有效期超出允许范围")
        }
        if (leaseLifetime <= 0L || leaseLifetime > maxLeaseSeconds) {
            throw SecurityException("许可证有效期超出允许范围")
        }
        val earliestNotBefore = try {
            Math.subtractExact(issuedAt, 60L)
        } catch (_: ArithmeticException) {
            Long.MIN_VALUE
        }
        if (notBefore < earliestNotBefore || notBefore >= expiresAt) {
            throw SecurityException("许可证时间字段关系无效")
        }
        if (leaseVersion < 1L) throw SecurityException("许可证版本号无效")

        val subject = claims.getString("sub")
        val licenseId = claims.getString("license_id")
        val tokenId = claims.getString("jti")
        if (subject.isBlank() || licenseId.isBlank() || tokenId.isBlank()) {
            throw SecurityException("许可证身份字段不能为空")
        }

        return VerifiedLease(
            issuer = issuer,
            subject = subject,
            licenseId = licenseId,
            deviceKeyHash = deviceKeyHash,
            leaseVersion = leaseVersion,
            issuedAt = issuedAt,
            notBefore = notBefore,
            expiresAt = expiresAt,
            tokenId = tokenId,
        )
    }

    private fun audienceMatches(value: Any?, expected: String): Boolean =
        when (value) {
            is String -> value == expected
            is JSONArray -> (0 until value.length()).any {
                value.optString(it) == expected
            }
            else -> false
        }

    private fun requiredLong(json: JSONObject, name: String): Long {
        val value = json.opt(name) as? Number
            ?: throw SecurityException("许可证字段不是数字：" + name)
        val longValue = value.toLong()
        if (value.toDouble() != longValue.toDouble()) {
            throw SecurityException("许可证字段不是整数：" + name)
        }
        return longValue
    }
}
