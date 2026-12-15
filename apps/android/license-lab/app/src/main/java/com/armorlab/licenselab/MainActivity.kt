package com.armorlab.licenselab

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.platform.LocalContext
import com.armorlab.licenselab.data.LabSettings
import com.armorlab.licenselab.data.LicenseLabRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                Surface(modifier = Modifier.fillMaxSize()) {
                    LicenseLabScreen()
                }
            }
        }
    }
}

@Composable
private fun LicenseLabScreen() {
    val context = LocalContext.current
    val repository = remember { LicenseLabRepository(context.applicationContext) }
    val scope = rememberCoroutineScope()
    var baseUrl by remember { mutableStateOf(repository.loadSettings().baseUrl) }
    var serverPublicKey by remember {
        mutableStateOf(repository.loadSettings().pinnedServerPublicKeyB64)
    }
    var issuer by remember { mutableStateOf(repository.loadSettings().issuer) }
    var audience by remember { mutableStateOf(repository.loadSettings().audience) }
    var maxLeaseSeconds by remember {
        mutableStateOf(repository.loadSettings().maxLeaseSeconds.toString())
    }
    var activationCode by remember { mutableStateOf("") }
    var identityText by remember { mutableStateOf("尚未生成设备身份") }
    var message by remember { mutableStateOf("请先配置本地服务地址和固定的服务端公钥。") }
    var busy by remember { mutableStateOf(false) }
    var configSaved by remember { mutableStateOf(serverPublicKey.isNotBlank()) }
    var showDeactivateDialog by remember { mutableStateOf(false) }

    LaunchedEffect(Unit) {
        val summary = withContext(Dispatchers.IO) {
            runCatching { repository.identitySummary() }.getOrNull()
        }
        identityText = if (summary == null) {
            "尚未生成设备身份"
        } else {
            "设备 ID：" + summary.deviceId + "\n公钥指纹：" + summary.fingerprint
        }
    }

    fun runAction(action: () -> String) {
        if (busy) return
        scope.launch {
            busy = true
            message = "正在执行本地靶场操作……"
            try {
                val result = withContext(Dispatchers.IO) { action() }
                message = result
                val summary = withContext(Dispatchers.IO) {
                    repository.identitySummary()
                }
                identityText = if (summary == null) {
                    "尚未生成设备身份"
                } else {
                    "设备 ID：" + summary.deviceId + "\n公钥指纹：" + summary.fingerprint
                }
            } catch (error: Exception) {
                message = "操作失败：" + (error.message ?: error.javaClass.simpleName)
            } finally {
                busy = false
            }
        }
    }

    fun saveSettings() {
        try {
            val seconds = maxLeaseSeconds.toLong()
            repository.saveSettings(
                LabSettings(
                    baseUrl = baseUrl,
                    pinnedServerPublicKeyB64 = serverPublicKey,
                    issuer = issuer,
                    audience = audience,
                    maxLeaseSeconds = seconds,
                ),
            )
            val saved = repository.loadSettings()
            baseUrl = saved.baseUrl
            serverPublicKey = saved.pinnedServerPublicKeyB64
            issuer = saved.issuer
            audience = saved.audience
            maxLeaseSeconds = saved.maxLeaseSeconds.toString()
            configSaved = true
            message = "设置已保存。服务端公钥将作为固定信任锚，不会自动信任接口返回的新公钥。"
        } catch (error: Exception) {
            message = "设置保存失败：" + (error.message ?: error.javaClass.simpleName)
        }
    }

    val configured = configSaved

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Text("ArmorLab LicenseLab", style = MaterialTheme.typography.headlineSmall)
        Text(
            "Android 本地授权实验客户端 · v0.1.0",
            style = MaterialTheme.typography.bodyMedium,
        )

        Card(modifier = Modifier.fillMaxWidth()) {
            Column(
                modifier = Modifier.padding(14.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Text("一、服务端连接与信任配置", style = MaterialTheme.typography.titleMedium)
                OutlinedTextField(
                    value = baseUrl,
                    onValueChange = { baseUrl = it; configSaved = false },
                    label = { Text("本地服务地址") },
                    supportingText = { Text("模拟器默认 http://10.0.2.2:8765；真机可用 adb reverse。") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                OutlinedTextField(
                    value = serverPublicKey,
                    onValueChange = { serverPublicKey = it.trim(); configSaved = false },
                    label = { Text("固定服务端 Ed25519 公钥（Base64URL）") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                OutlinedTextField(
                    value = issuer,
                    onValueChange = { issuer = it; configSaved = false },
                    label = { Text("许可证 issuer") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                OutlinedTextField(
                    value = audience,
                    onValueChange = { audience = it; configSaved = false },
                    label = { Text("许可证 audience") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                OutlinedTextField(
                    value = maxLeaseSeconds,
                    onValueChange = { maxLeaseSeconds = it.filter(Char::isDigit); configSaved = false },
                    label = { Text("允许的最大租约秒数") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                Button(
                    onClick = { saveSettings() },
                    enabled = !busy,
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Text("校验并保存配置")
                }
            }
        }

        Card(modifier = Modifier.fillMaxWidth()) {
            Column(
                modifier = Modifier.padding(14.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Text("二、设备身份", style = MaterialTheme.typography.titleMedium)
                Text(identityText, style = MaterialTheme.typography.bodySmall)
                Text(
                    "Ed25519 设备私钥由应用生成，并使用 Android Keystore 中的 AES-GCM 密钥加密保存。该实现不是 Android Keystore 原生 Ed25519 私钥；签名时明文会短暂进入应用进程内存，硬件隔离能力取决于设备。",
                    style = MaterialTheme.typography.bodySmall,
                )
            }
        }

        Card(modifier = Modifier.fillMaxWidth()) {
            Column(
                modifier = Modifier.padding(14.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Text("三、授权实验", style = MaterialTheme.typography.titleMedium)
                OutlinedTextField(
                    value = activationCode,
                    onValueChange = { activationCode = it },
                    label = { Text("本地合成激活码") },
                    visualTransformation = PasswordVisualTransformation(),
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(
                        onClick = { runAction { repository.enroll(activationCode) } },
                        enabled = !busy && configured && activationCode.length >= 16,
                        modifier = Modifier.weight(1f),
                    ) {
                        Text("设备激活")
                    }
                    OutlinedButton(
                        onClick = { runAction { repository.renew() } },
                        enabled = !busy && configured,
                        modifier = Modifier.weight(1f),
                    ) {
                        Text("续期")
                    }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(
                        onClick = { runAction { repository.verifyOffline() } },
                        enabled = !busy && configured,
                        modifier = Modifier.weight(1f),
                    ) {
                        Text("离线验签")
                    }
                    OutlinedButton(
                        onClick = { showDeactivateDialog = true },
                        enabled = !busy && configured,
                        modifier = Modifier.weight(1f),
                    ) {
                        Text("停用设备")
                    }
                }
            }
        }

        Card(modifier = Modifier.fillMaxWidth()) {
            Column(
                modifier = Modifier.padding(14.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Text("实验结果", style = MaterialTheme.typography.titleMedium)
                if (busy) {
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        CircularProgressIndicator()
                        Text("正在与本地服务端交互")
                    }
                }
                Text(message, style = MaterialTheme.typography.bodySmall)
            }
        }

        Text(
            "仅用于 ArmorLab-X 自建靶场。请勿填写第三方软件激活码、真实许可证或生产密钥。",
            style = MaterialTheme.typography.labelSmall,
        )
        Spacer(modifier = Modifier.height(8.dp))
    }

    if (showDeactivateDialog) {
        AlertDialog(
            onDismissRequest = { showDeactivateDialog = false },
            title = { Text("确认停用此设备？") },
            text = { Text("此操作会调用服务端停用设备并清除本地离线许可证。之后需要重新激活才能获得新租约。") },
            confirmButton = {
                TextButton(
                    onClick = {
                        showDeactivateDialog = false
                        runAction { repository.deactivate() }
                    },
                ) {
                    Text("确认停用")
                }
            },
            dismissButton = {
                TextButton(onClick = { showDeactivateDialog = false }) {
                    Text("取消")
                }
            },
        )
    }
}
