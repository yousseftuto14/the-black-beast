// Modèle de synchronisation natif — NON COMPILÉ (hors source set Gradle).
// Remplace les polling JS à terme ; FCM/WebSocket viendra réveiller ce worker.
package com.youssef.clashintel.sync

/*
class SyncWorker(context: Context, params: WorkerParameters) : CoroutineWorker(context, params) {
    override suspend fun doWork(): Result = try {
        AppContainer.repository.refresh()
        Result.success()
    } catch (e: IOException) {
        Result.retry()
    }

    companion object {
        fun schedule(context: Context) {
            val request = PeriodicWorkRequestBuilder<SyncWorker>(15, TimeUnit.MINUTES)
                .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
                .build()
            WorkManager.getInstance(context).enqueueUniquePeriodicWork(
                "community-sync", ExistingPeriodicWorkPolicy.KEEP, request
            )
        }
    }
}
*/
