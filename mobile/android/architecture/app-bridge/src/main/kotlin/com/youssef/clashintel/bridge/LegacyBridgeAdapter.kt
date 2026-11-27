// Modèle d'adaptateur de compatibilité — NON COMPILÉ (hors source set Gradle).
// Pendant la migration, les écrans non natifs peuvent encore appeler AndroidBridge.call().
// Le bridge ne doit jamais exposer de token ni charger une URL arbitraire.
package com.youssef.clashintel.bridge

/*
class LegacyBridgeAdapter(private val repository: CommunityRepository) {
    fun call(method: String, payload: String): String = when (method) {
        "getConfig" -> """{"serverUrl":"https://the-black-beast.onrender.com","offline":false}"""
        "isOnline" -> """{"online":true}"""
        "notify" -> { notifyNative(payload); "{}" }
        else -> """{"error":"unsupported"}"""
    }
}
*/
