package com.armorlab.licenselab.core

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import org.bouncycastle.crypto.params.Ed25519PrivateKeyParameters
import org.bouncycastle.crypto.signers.Ed25519Signer
import java.security.KeyStore
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.Arrays
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

data class DeviceIdentitySummary(
    val deviceId: String,
    val publicKeyB64: String,
    val publicKeyHash: String,
    val fingerprint: String,
)

class DeviceIdentityStore(context: Context) {
    private val preferences = context.applicationContext.getSharedPreferences(
        "armorlab_device_identity",
        Context.MODE_PRIVATE,
    )

    @Synchronized
    fun getOrCreate(): DeviceIdentitySummary {
        summaryOrNull()?.let { return it }

        val privateKey = Ed25519PrivateKeyParameters(SecureRandom())
        val privateBytes = privateKey.encoded
        val publicBytes = privateKey.generatePublicKey().encoded
        try {
            val encrypted = encrypt(privateBytes, PRIVATE_KEY_AAD)
            val saved = preferences.edit()
                .putString(PUBLIC_KEY, Base64Url.encode(publicBytes))
                .putString(PRIVATE_IV, Base64Url.encode(encrypted.iv))
                .putString(PRIVATE_CIPHERTEXT, Base64Url.encode(encrypted.ciphertext))
                .commit()
            check(saved) { "无法保存设备密钥材料" }
        } finally {
            Arrays.fill(privateBytes, 0)
        }
        return requireNotNull(summaryOrNull())
    }

    @Synchronized
    fun summaryOrNull(): DeviceIdentitySummary? {
        val publicKeyB64 = preferences.getString(PUBLIC_KEY, null)
        val iv = preferences.getString(PRIVATE_IV, null)
        val ciphertext = preferences.getString(PRIVATE_CIPHERTEXT, null)

        if (publicKeyB64 == null && iv == null && ciphertext == null) {
            return null
        }
        check(publicKeyB64 != null && iv != null && ciphertext != null) {
            "设备密钥存储不完整；请保留数据并检查 Android Keystore 状态"
        }

        val publicBytes = Base64Url.decode(publicKeyB64)
        check(publicBytes.size == 32) { "设备公钥长度无效" }
        val privateBytes = decrypt(
            EncryptedBlob(Base64Url.decode(iv), Base64Url.decode(ciphertext)),
            PRIVATE_KEY_AAD,
        )
        try {
            check(privateBytes.size == 32) { "设备私钥长度无效" }
            val derivedPublic = Ed25519PrivateKeyParameters(privateBytes, 0)
                .generatePublicKey()
                .encoded
            check(MessageDigest.isEqual(publicBytes, derivedPublic)) {
                "设备公钥与受保护的私钥不匹配"
            }
        } finally {
            Arrays.fill(privateBytes, 0)
        }

        val hash = LicenseProtocol.publicKeyHash(publicBytes)
        return DeviceIdentitySummary(
            deviceId = LicenseProtocol.deviceIdForPublicKey(publicBytes),
            publicKeyB64 = publicKeyB64,
            publicKeyHash = hash,
            fingerprint = hash.take(32),
        )
    }

    @Synchronized
    fun sign(message: ByteArray): ByteArray {
        val iv = preferences.getString(PRIVATE_IV, null)
            ?: error("设备身份尚未生成")
        val ciphertext = preferences.getString(PRIVATE_CIPHERTEXT, null)
            ?: error("设备私钥密文不存在")
        val privateBytes = decrypt(
            EncryptedBlob(Base64Url.decode(iv), Base64Url.decode(ciphertext)),
            PRIVATE_KEY_AAD,
        )
        try {
            val signer = Ed25519Signer()
            signer.init(true, Ed25519PrivateKeyParameters(privateBytes, 0))
            signer.update(message, 0, message.size)
            return signer.generateSignature()
        } finally {
            Arrays.fill(privateBytes, 0)
        }
    }

    @Synchronized
    fun saveLeaseToken(token: String) {
        require(token.isNotBlank()) { "许可证 Token 不能为空" }
        val encrypted = encrypt(token.toByteArray(Charsets.UTF_8), LEASE_TOKEN_AAD)
        val saved = preferences.edit()
            .putString(LEASE_IV, Base64Url.encode(encrypted.iv))
            .putString(LEASE_CIPHERTEXT, Base64Url.encode(encrypted.ciphertext))
            .commit()
        check(saved) { "无法保存离线许可证" }
    }

    @Synchronized
    fun loadLeaseToken(): String? {
        val iv = preferences.getString(LEASE_IV, null) ?: return null
        val ciphertext = preferences.getString(LEASE_CIPHERTEXT, null)
            ?: error("离线许可证存储不完整")
        val raw = decrypt(
            EncryptedBlob(Base64Url.decode(iv), Base64Url.decode(ciphertext)),
            LEASE_TOKEN_AAD,
        )
        return try {
            raw.toString(Charsets.UTF_8)
        } finally {
            Arrays.fill(raw, 0)
        }
    }

    @Synchronized
    fun clearLeaseToken() {
        val saved = preferences.edit()
            .remove(LEASE_IV)
            .remove(LEASE_CIPHERTEXT)
            .commit()
        check(saved) { "无法清除本地离线许可证" }
    }

    private fun encrypt(plaintext: ByteArray, aad: ByteArray): EncryptedBlob {
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE, getWrappingKey(createIfMissing = true))
        cipher.updateAAD(aad)
        return EncryptedBlob(cipher.iv, cipher.doFinal(plaintext))
    }

    private fun decrypt(blob: EncryptedBlob, aad: ByteArray): ByteArray {
        require(blob.iv.size == 12) { "AES-GCM IV 长度无效" }
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(
            Cipher.DECRYPT_MODE,
            getWrappingKey(createIfMissing = false),
            GCMParameterSpec(128, blob.iv),
        )
        cipher.updateAAD(aad)
        return cipher.doFinal(blob.ciphertext)
    }

    private fun getWrappingKey(createIfMissing: Boolean): SecretKey {
        val keyStore = KeyStore.getInstance(ANDROID_KEYSTORE)
        keyStore.load(null)
        val existing = keyStore.getKey(KEY_ALIAS, null) as? SecretKey
        if (existing != null) return existing
        check(createIfMissing) {
            "Android Keystore 中的设备包装密钥不存在，拒绝静默重建"
        }

        val generator = KeyGenerator.getInstance(
            KeyProperties.KEY_ALGORITHM_AES,
            ANDROID_KEYSTORE,
        )
        generator.init(
            KeyGenParameterSpec.Builder(
                KEY_ALIAS,
                KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT,
            )
                .setKeySize(256)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setRandomizedEncryptionRequired(true)
                .build(),
        )
        return generator.generateKey()
    }

    private data class EncryptedBlob(
        val iv: ByteArray,
        val ciphertext: ByteArray,
    )

    private companion object {
        const val ANDROID_KEYSTORE = "AndroidKeyStore"
        const val KEY_ALIAS = "armorlab-device-wrap-v1"
        const val PUBLIC_KEY = "public_key_b64"
        const val PRIVATE_IV = "private_key_iv"
        const val PRIVATE_CIPHERTEXT = "private_key_ciphertext"
        const val LEASE_IV = "lease_token_iv"
        const val LEASE_CIPHERTEXT = "lease_token_ciphertext"
        val PRIVATE_KEY_AAD = "ArmorLab-Device-Ed25519-v1".toByteArray(Charsets.UTF_8)
        val LEASE_TOKEN_AAD = "ArmorLab-Offline-Lease-v1".toByteArray(Charsets.UTF_8)
    }
}
