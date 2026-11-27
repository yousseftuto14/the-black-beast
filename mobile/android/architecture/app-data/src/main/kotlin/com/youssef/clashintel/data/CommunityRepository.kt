// Modèle de repository offline-first — NON COMPILÉ (hors source set Gradle).
// Le cache local est lu en premier ; le réseau ne fait que l'enrichir.
package com.youssef.clashintel.data

/*
class CommunityRepository(
    private val dao: CommunityDao,
    private val remote: RemoteDataSource,
    private val tokenStore: TokenStore
) {
    fun observeMessages(channel: String): Flow<List<Message>> = dao.messages(channel)

    suspend fun refresh() {
        val token = tokenStore.read()
        val snapshot = remote.fetchState(token) // /api/online/state
        dao.upsert(snapshot.members, snapshot.messages)
    }

    suspend fun send(text: String) {
        remote.postMessage(text, tokenStore.read())
        refresh()
    }
}
*/
