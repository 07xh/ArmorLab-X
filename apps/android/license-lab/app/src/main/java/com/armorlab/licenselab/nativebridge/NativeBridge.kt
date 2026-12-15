package com.armorlab.licenselab.nativebridge

/**
 * Optional JNI boundary reserved for the next ArmorLab Native lab stage.
 *
 * The v0.1 APK intentionally does not package a native library yet.
 */
object NativeBridge {
    private const val LIBRARY_NAME = "armorlab_native"

    val isAvailable: Boolean by lazy(LazyThreadSafetyMode.SYNCHRONIZED) {
        try {
            System.loadLibrary(LIBRARY_NAME)
            true
        } catch (_: UnsatisfiedLinkError) {
            false
        }
    }

    external fun nativeBuildInfo(): String
}
