package com.armorlab.licenselab.core

import java.util.Base64

object Base64Url {
    private val allowed = Regex("^[A-Za-z0-9_-]+$")

    fun encode(value: ByteArray): String =
        Base64.getUrlEncoder().withoutPadding().encodeToString(value)

    fun decode(value: String): ByteArray {
        require(value.isNotEmpty() && allowed.matches(value)) {
            "Base64URL 格式无效"
        }
        return Base64.getUrlDecoder().decode(value)
    }
}
