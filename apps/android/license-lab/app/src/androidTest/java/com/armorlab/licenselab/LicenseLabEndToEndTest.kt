package com.armorlab.licenselab

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.armorlab.licenselab.core.DeviceIdentityStore
import com.armorlab.licenselab.data.LabSettings
import com.armorlab.licenselab.data.LabSettingsStore
import com.armorlab.licenselab.data.LicenseLabRepository
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.net.HttpURLConnection
import java.net.URL

@RunWith(AndroidJUnit4::class)
class LicenseLabEndToEndTest {
    @Test
    fun deviceEnrollmentRenewalOfflineVerificationAndDeactivationWork() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        context.deleteSharedPreferences("armorlab_device_identity")
        context.deleteSharedPreferences("armorlab_lab_settings")

        val serverKey = fetchServerKey()
        LabSettingsStore(context).save(
            LabSettings(
                baseUrl = SERVER_URL,
                pinnedServerPublicKeyB64 = serverKey.getString("public_key_b64"),
                issuer = serverKey.getString("issuer"),
                audience = serverKey.getString("audience"),
                maxLeaseSeconds = 3600L,
            ),
        )

        val repository = LicenseLabRepository(context)

        val enrollment = repository.enroll(ACTIVATION_CODE)
        assertTrue(enrollment.contains("设备激活成功"))
        assertTrue(enrollment.contains("租约版本：1"))

        val offlineLease = repository.verifyOffline()
        assertTrue(offlineLease.contains("离线许可证验签通过"))
        assertTrue(offlineLease.contains("租约版本：1"))

        val originalIdentity = repository.identitySummary()
        assertNotNull(originalIdentity)
        assertEquals(64, originalIdentity!!.publicKeyHash.length)

        // A fresh store instance must be able to decrypt and validate the persisted identity.
        val restoredIdentity = DeviceIdentityStore(context).summaryOrNull()
        assertNotNull(restoredIdentity)
        assertEquals(originalIdentity.deviceId, restoredIdentity!!.deviceId)
        assertEquals(originalIdentity.publicKeyHash, restoredIdentity.publicKeyHash)

        val renewal = repository.renew()
        assertTrue(renewal.contains("许可证续期成功"))
        assertTrue(renewal.contains("租约版本：2"))
        assertTrue(repository.verifyOffline().contains("租约版本：2"))

        val deactivation = repository.deactivate()
        assertTrue(deactivation.contains("已由服务端停用"))
        assertNull(DeviceIdentityStore(context).loadLeaseToken())
        assertThrows(IllegalStateException::class.java) {
            repository.verifyOffline()
        }
    }

    private fun fetchServerKey(): JSONObject {
        val connection = URL("$SERVER_URL/v1/keys/current")
            .openConnection() as HttpURLConnection
        try {
            connection.requestMethod = "GET"
            connection.connectTimeout = 5000
            connection.readTimeout = 5000
            connection.setRequestProperty("Accept", "application/json")
            check(connection.responseCode == HttpURLConnection.HTTP_OK) {
                "本地 LicenseLab 公钥接口返回 HTTP " + connection.responseCode
            }
            val body = connection.inputStream.bufferedReader(Charsets.UTF_8)
                .use { it.readText() }
            return JSONObject(body)
        } finally {
            connection.disconnect()
        }
    }

    private companion object {
        const val SERVER_URL = "http://10.0.2.2:8765"
        const val ACTIVATION_CODE = "armorlab-ci-activation-code-2026"
    }
}
